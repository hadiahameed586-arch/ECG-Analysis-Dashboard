from __future__ import annotations

import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from src.data_loader import (
    PHYSIONET_DATABASES,
    get_database_description,
    infer_csv_columns,
    list_records,
    load_csv_file,
    load_physionet_record,
    signal_to_dataframe,
)
from src.ecg_processing import build_quality_summary, compute_heart_rate, normalize_signal, pan_tompkins_detector
from src.hrv_analysis import (
    approximate_entropy,
    clean_rr_intervals,
    frequency_domain_metrics,
    nonlinear_metrics,
    sample_entropy,
    time_domain_metrics,
)


st.set_page_config(
    page_title="ECG and HRV Intelligence Dashboard",
    page_icon="❤",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(233, 94, 62, 0.18), transparent 30%),
                radial-gradient(circle at top right, rgba(23, 105, 170, 0.18), transparent 32%),
                linear-gradient(180deg, #fffaf7 0%, #f4f7fb 52%, #eef2f7 100%);
        }
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 2rem;
        }
        .hero {
            background: linear-gradient(135deg, rgba(18, 42, 66, 0.96), rgba(196, 76, 49, 0.92));
            border: 1px solid rgba(255,255,255,0.12);
            border-radius: 24px;
            padding: 1.6rem 1.8rem;
            color: white;
            box-shadow: 0 20px 40px rgba(16, 24, 40, 0.18);
            margin-bottom: 1.2rem;
        }
        .hero h1 {
            margin: 0;
            font-size: 2.2rem;
        }
        .hero p {
            margin: 0.55rem 0 0 0;
            opacity: 0.93;
            line-height: 1.55;
        }
        .metric-card {
            background: rgba(255,255,255,0.72);
            border: 1px solid rgba(15, 23, 42, 0.08);
            border-radius: 18px;
            padding: 1rem 1rem 0.9rem 1rem;
            box-shadow: 0 10px 26px rgba(15, 23, 42, 0.08);
        }
        .section-label {
            font-size: 0.86rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #8a4b35;
            font-weight: 700;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, caption: str = "") -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="section-label">{label}</div>
            <div style="font-size:1.8rem;font-weight:800;color:#162033;">{value}</div>
            <div style="color:#526071;">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def format_metric(value: float, unit: str = "", decimals: int = 2) -> str:
    if value is None or (isinstance(value, float) and (math.isnan(value) or math.isinf(value))):
        return "N/A"
    return f"{value:.{decimals}f}{unit}"


def create_ecg_figure(df: pd.DataFrame, filtered: np.ndarray, r_peaks: np.ndarray) -> go.Figure:
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08, subplot_titles=("Raw ECG", "Filtered ECG with R-Peaks"))
    fig.add_trace(
        go.Scatter(x=df["time_s"], y=df["ecg"], name="Raw ECG", line=dict(color="#1f4e79", width=1.1)),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Scatter(x=df["time_s"], y=filtered, name="Filtered ECG", line=dict(color="#d1492e", width=1.15)),
        row=2,
        col=1,
    )
    if len(r_peaks):
        fig.add_trace(
            go.Scatter(
                x=df["time_s"].iloc[r_peaks],
                y=filtered[r_peaks],
                mode="markers",
                name="R-Peaks",
                marker=dict(size=8, color="#0a7c66", line=dict(width=1, color="white")),
            ),
            row=2,
            col=1,
        )
    fig.update_layout(
        height=640,
        paper_bgcolor="rgba(255,255,255,0.6)",
        plot_bgcolor="rgba(255,255,255,0.92)",
        margin=dict(l=20, r=20, t=60, b=20),
    )
    fig.update_xaxes(title_text="Time (s)", showgrid=True, gridcolor="rgba(0,0,0,0.06)", row=2, col=1)
    fig.update_yaxes(title_text="Amplitude", showgrid=True, gridcolor="rgba(0,0,0,0.06)")
    return fig


def create_rr_figure(rr_ms: np.ndarray, heart_rate: np.ndarray) -> go.Figure:
    idx = np.arange(1, len(rr_ms) + 1)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Scatter(x=idx, y=rr_ms, mode="lines+markers", name="RR (ms)", line=dict(color="#c65330")), secondary_y=False)
    fig.add_trace(go.Scatter(x=idx, y=heart_rate, mode="lines", name="Heart Rate (bpm)", line=dict(color="#144c73")), secondary_y=True)
    fig.update_layout(height=420, paper_bgcolor="rgba(255,255,255,0.6)", plot_bgcolor="rgba(255,255,255,0.92)", margin=dict(l=20, r=20, t=30, b=20))
    fig.update_xaxes(title_text="Beat Index")
    fig.update_yaxes(title_text="RR Interval (ms)", secondary_y=False)
    fig.update_yaxes(title_text="Heart Rate (bpm)", secondary_y=True)
    return fig


def create_psd_figure(freq_metrics: dict) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=freq_metrics["frequencies_hz"],
            y=freq_metrics["psd"],
            mode="lines",
            line=dict(color="#0b7a75", width=2),
            fill="tozeroy",
            name="PSD",
        )
    )
    for low, high, color, label in [
        (0.0033, 0.04, "rgba(88, 104, 204, 0.22)", "VLF"),
        (0.04, 0.15, "rgba(214, 97, 53, 0.22)", "LF"),
        (0.15, 0.4, "rgba(21, 140, 104, 0.22)", "HF"),
    ]:
        fig.add_vrect(x0=low, x1=high, fillcolor=color, line_width=0, annotation_text=label, annotation_position="top left")
    fig.update_layout(
        height=380,
        paper_bgcolor="rgba(255,255,255,0.6)",
        plot_bgcolor="rgba(255,255,255,0.92)",
        margin=dict(l=20, r=20, t=30, b=20),
        xaxis_title="Frequency (Hz)",
        yaxis_title="Power Spectral Density",
    )
    return fig


def create_poincare_figure(rr_ms: np.ndarray) -> go.Figure:
    rr = clean_rr_intervals(rr_ms)
    fig = go.Figure()
    if rr.size > 2:
        fig.add_trace(
            go.Scatter(
                x=rr[:-1],
                y=rr[1:],
                mode="markers",
                marker=dict(size=9, color="rgba(20, 76, 115, 0.75)", line=dict(width=1, color="white")),
                name="RRn vs RRn+1",
            )
        )
    fig.update_layout(
        height=420,
        paper_bgcolor="rgba(255,255,255,0.6)",
        plot_bgcolor="rgba(255,255,255,0.92)",
        margin=dict(l=20, r=20, t=30, b=20),
        xaxis_title="RR(n) ms",
        yaxis_title="RR(n+1) ms",
    )
    return fig


inject_styles()

st.markdown(
    """
    <div class="hero">
        <h1>ECG and HRV Intelligence Dashboard</h1>
        <p>
            A full open-ended lab dashboard for ECG inspection, Pan-Tompkins style R-peak detection,
            HRV analytics, frequency analysis, and complexity measures using realistic clinical signals.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Dataset and Controls")
    source = st.radio("Signal source", ["PhysioNet record", "Upload CSV"], index=0)

    record = None

    if source == "PhysioNet record":
        database_name = st.selectbox("Database", list(PHYSIONET_DATABASES.keys()))
        st.caption(get_database_description(database_name))
        record_name = st.selectbox("Record", list_records(database_name))
        record = load_physionet_record(database_name, record_name)
    else:
        uploaded = st.file_uploader("Upload ECG CSV", type=["csv"])
        if uploaded is not None:
            preview_columns = infer_csv_columns(uploaded)
            signal_column = st.selectbox("ECG column", preview_columns)
            uploaded.seek(0)
            fs = st.number_input("Sampling frequency (Hz)", min_value=50.0, max_value=2000.0, value=360.0, step=10.0)
            record = load_csv_file(uploaded, signal_column, fs)
        else:
            st.info("Upload a CSV to start your custom analysis.")

    analysis_window_s = st.slider("Visible signal duration (s)", min_value=5, max_value=60, value=12, step=1)
    start_time_s = st.number_input("Start time (s)", min_value=0.0, value=0.0, step=1.0)

if record is None:
    st.stop()

df = signal_to_dataframe(record)
max_end_time = df["time_s"].iloc[-1]
end_time_s = min(start_time_s + analysis_window_s, max_end_time)
window_df = df[(df["time_s"] >= start_time_s) & (df["time_s"] <= end_time_s)].copy()

normalized_signal = normalize_signal(record.signal)
processing = pan_tompkins_detector(normalized_signal, record.fs)
quality = build_quality_summary(record.signal, processing["filtered"], processing["r_peaks"], record.fs)
rr_clean = clean_rr_intervals(processing["rr_intervals_ms"])
heart_rate = compute_heart_rate(rr_clean)
time_metrics = time_domain_metrics(processing["rr_intervals_ms"])
freq_metrics = frequency_domain_metrics(processing["rr_intervals_ms"])
nonlinear = nonlinear_metrics(processing["rr_intervals_ms"])
apen = approximate_entropy(rr_clean)
sampen = sample_entropy(rr_clean)

window_idx = window_df["sample"].to_numpy(dtype=int)
window_filtered = processing["filtered"][window_idx]
window_peaks = processing["r_peaks"]
window_peaks = window_peaks[(window_peaks >= window_idx.min()) & (window_peaks <= window_idx.max())]
window_relative_peaks = window_peaks - window_idx.min()

row1 = st.columns(4)
with row1[0]:
    metric_card("Record", record.record_name, record.source_name)
with row1[1]:
    metric_card("Detected Beats", str(quality["detected_beats"]), "Pan-Tompkins style R-peaks")
with row1[2]:
    metric_card("Mean HR", format_metric(time_metrics["mean_hr_bpm"], " bpm"), "Derived from clean RR intervals")
with row1[3]:
    metric_card("RMSSD", format_metric(time_metrics["rmssd_ms"], " ms"), "Short-term HRV marker")

row2 = st.columns(4)
with row2[0]:
    metric_card("SDNN", format_metric(time_metrics["sdnn_ms"], " ms"), "Overall HRV spread")
with row2[1]:
    metric_card("LF/HF", format_metric(freq_metrics["lf_hf_ratio"]), "Autonomic balance indicator")
with row2[2]:
    metric_card("ApEn", format_metric(apen, decimals=3), "Approximate entropy")
with row2[3]:
    metric_card("SampEn", format_metric(sampen, decimals=3), "Sample entropy")

tab_signal, tab_time, tab_freq, tab_nonlinear, tab_summary = st.tabs(
    ["ECG Explorer", "Time Domain", "Frequency Domain", "Non-Linear", "Presentation Summary"]
)

with tab_signal:
    st.subheader("Signal Inspection and R-Peak Detection")
    st.plotly_chart(create_ecg_figure(window_df.reset_index(drop=True), window_filtered, window_relative_peaks), use_container_width=True)

    stage_df = pd.DataFrame(
        {
            "sample": df["sample"],
            "time_s": df["time_s"],
            "differentiated": processing["differentiated"],
            "squared": processing["squared"],
            "integrated": processing["integrated"],
        }
    )
    preview_stage = stage_df[(stage_df["time_s"] >= start_time_s) & (stage_df["time_s"] <= end_time_s)]
    stage_fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06, subplot_titles=("Differentiated", "Squared", "Moving Window Integrated"))
    stage_fig.add_trace(go.Scatter(x=preview_stage["time_s"], y=preview_stage["differentiated"], line=dict(color="#2f4858"), name="Differentiated"), row=1, col=1)
    stage_fig.add_trace(go.Scatter(x=preview_stage["time_s"], y=preview_stage["squared"], line=dict(color="#d17c20"), name="Squared"), row=2, col=1)
    stage_fig.add_trace(go.Scatter(x=preview_stage["time_s"], y=preview_stage["integrated"], line=dict(color="#0b7a75"), name="Integrated"), row=3, col=1)
    stage_fig.add_hline(y=processing["threshold"], line_dash="dash", line_color="#a63c2b", row=3, col=1)
    stage_fig.update_layout(height=700, paper_bgcolor="rgba(255,255,255,0.6)", plot_bgcolor="rgba(255,255,255,0.92)", margin=dict(l=20, r=20, t=50, b=20))
    stage_fig.update_xaxes(title_text="Time (s)", row=3, col=1)
    st.plotly_chart(stage_fig, use_container_width=True)

with tab_time:
    st.subheader("RR Trend and Time-Domain HRV")
    if rr_clean.size:
        st.plotly_chart(create_rr_figure(rr_clean, heart_rate), use_container_width=True)
    else:
        st.warning("Not enough valid RR intervals for time-domain analysis.")

    time_table = pd.DataFrame(
        {
            "Metric": ["Mean RR", "Mean HR", "SDNN", "RMSSD", "NN50", "pNN50", "Min RR", "Max RR"],
            "Value": [
                format_metric(time_metrics["mean_rr_ms"], " ms"),
                format_metric(time_metrics["mean_hr_bpm"], " bpm"),
                format_metric(time_metrics["sdnn_ms"], " ms"),
                format_metric(time_metrics["rmssd_ms"], " ms"),
                str(time_metrics["nn50"]),
                format_metric(time_metrics["pnn50_percent"], " %"),
                format_metric(time_metrics["min_rr_ms"], " ms"),
                format_metric(time_metrics["max_rr_ms"], " ms"),
            ],
            "Interpretation": [
                "Average beat-to-beat interval",
                "Average heart rate",
                "Overall variability across the segment",
                "Short-term vagal modulation",
                "Count of adjacent RR changes > 50 ms",
                "Percentage of adjacent RR changes > 50 ms",
                "Shortest cleaned RR interval",
                "Longest cleaned RR interval",
            ],
        }
    )
    st.dataframe(time_table, use_container_width=True, hide_index=True)

with tab_freq:
    st.subheader("Frequency-Domain HRV")
    if freq_metrics["frequencies_hz"].size:
        st.plotly_chart(create_psd_figure(freq_metrics), use_container_width=True)
        band_df = pd.DataFrame(
            {
                "Band": ["VLF (0.0033-0.04 Hz)", "LF (0.04-0.15 Hz)", "HF (0.15-0.40 Hz)", "LF/HF Ratio"],
                "Power": [
                    format_metric(freq_metrics["vlf_power"]),
                    format_metric(freq_metrics["lf_power"]),
                    format_metric(freq_metrics["hf_power"]),
                    format_metric(freq_metrics["lf_hf_ratio"]),
                ],
                "Meaning": [
                    "Very low frequency trend",
                    "Mixed sympathetic and parasympathetic activity",
                    "Respiratory-linked parasympathetic activity",
                    "Balance estimate between LF and HF components",
                ],
            }
        )
        st.dataframe(band_df, use_container_width=True, hide_index=True)
    else:
        st.warning("Not enough RR coverage for a stable Welch PSD estimate.")

with tab_nonlinear:
    st.subheader("Non-Linear and Statistical HRV")
    st.plotly_chart(create_poincare_figure(processing["rr_intervals_ms"]), use_container_width=True)

    nonlinear_df = pd.DataFrame(
        {
            "Metric": ["SD1", "SD2", "SD1/SD2", "Triangular Index", "Skewness", "Kurtosis", "Approximate Entropy", "Sample Entropy"],
            "Value": [
                format_metric(nonlinear["sd1_ms"], " ms"),
                format_metric(nonlinear["sd2_ms"], " ms"),
                format_metric(nonlinear["sd1_sd2_ratio"]),
                format_metric(nonlinear["triangular_index"]),
                format_metric(nonlinear["skewness"]),
                format_metric(nonlinear["kurtosis"]),
                format_metric(apen, decimals=3),
                format_metric(sampen, decimals=3),
            ],
            "Interpretation": [
                "Short-axis Poincare dispersion",
                "Long-axis Poincare dispersion",
                "Relative short vs long variability",
                "Histogram-based global HRV index",
                "Distribution asymmetry of RR intervals",
                "Tail heaviness of RR distribution",
                "Signal regularity estimate",
                "Complexity estimate with self-match removed",
            ],
        }
    )
    st.dataframe(nonlinear_df, use_container_width=True, hide_index=True)

with tab_summary:
    st.subheader("Presentation Summary for Your Open-Ended Lab")
    st.markdown(
        f"""
        ### Why this dashboard is strong for viva and demo
        - It uses a **real ECG dataset** from **{record.source_name}**, record **{record.record_name}**.
        - It reproduces the exact academic flow of your previous labs: **ECG preprocessing -> Pan-Tompkins R-peak detection -> RR interval extraction -> HRV analysis**.
        - It combines **time-domain, frequency-domain, non-linear, and entropy-based** biomarkers in one interface.
        - It is not just a detector: it behaves like a **mini clinical signal analytics workstation**.

        ### Suggested explanation in front of your teacher
        This dashboard starts from a realistic ECG signal, filters it with a QRS-focused bandpass stage, and then applies a Pan-Tompkins inspired detection pipeline.
        After extracting R-peaks, the beat-to-beat RR intervals are used for classical HRV analysis. I included time-domain metrics like SDNN and RMSSD,
        spectral analysis for LF and HF content, and non-linear markers such as Poincare descriptors, approximate entropy, and sample entropy.
        The goal is to show both physiological interpretation and practical signal-processing implementation in Python.
        """
    )

    summary_df = pd.DataFrame(
        {
            "Feature": ["Signal duration", "Detected beats", "SNR proxy", "RR intervals retained", "Primary insight"],
            "Value": [
                format_metric(quality["duration_s"], " s"),
                str(quality["detected_beats"]),
                format_metric(quality["snr_proxy"]),
                str(time_metrics["rr_count"]),
                "Complete ECG-to-HRV workflow for open-ended lab",
            ],
        }
    )
    st.table(summary_df)

st.caption(
    "Tip: If PhysioNet loading fails, install dependencies with `pip install -r requirements.txt` and ensure internet access for first-time record download."
)
