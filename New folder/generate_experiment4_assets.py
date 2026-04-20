from __future__ import annotations

import json
from pathlib import Path
from textwrap import dedent

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.hrv_analysis import (
    approximate_entropy,
    clean_rr_intervals,
    nonlinear_metrics,
    sample_entropy,
    time_domain_metrics,
)


ROOT = Path(__file__).resolve().parent
ASSET_DIR = ROOT / "report_assets" / "experiment4"
METRICS_PATH = ASSET_DIR / "metrics.json"
CSV_PATH = ASSET_DIR / "rr_intervals_sample.csv"
HTML_PATH = ROOT / "Experiment4_General_Nonlinear_HRV_Interactive_Report.html"


def build_rr_series(beat_count: int = 320, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    idx = np.arange(beat_count)
    baseline = 820.0
    lf_component = 34.0 * np.sin(2 * np.pi * idx / 28.0)
    hf_component = 18.0 * np.sin(2 * np.pi * idx / 7.0)
    slow_drift = np.linspace(-10.0, 14.0, beat_count)
    noise = rng.normal(0.0, 8.0, size=beat_count)
    rr = baseline + lf_component + hf_component + slow_drift + noise
    rr = np.clip(rr, 620.0, 1050.0)
    return clean_rr_intervals(rr)


def save_png(fig: plt.Figure, filename: str) -> Path:
    path = ASSET_DIR / filename
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return path


def create_workflow_figure() -> Path:
    fig, ax = plt.subplots(figsize=(12, 3.8), facecolor="#fffaf7")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    steps = [
        ("Clean RR\nIntervals", "#17324d"),
        ("Poincare\nGeometry", "#c4522f"),
        ("Distribution\nStatistics", "#0d6b63"),
        ("Entropy\nMeasures", "#8a4b35"),
        ("Clinical\nInterpretation", "#4f5d75"),
    ]
    xs = np.linspace(0.1, 0.9, len(steps))
    for i, ((label, color), x) in enumerate(zip(steps, xs)):
        box = FancyBboxPatch(
            (x - 0.08, 0.34),
            0.16,
            0.28,
            boxstyle="round,pad=0.02,rounding_size=0.03",
            linewidth=1.4,
            edgecolor=color,
            facecolor="white",
        )
        ax.add_patch(box)
        ax.text(x, 0.48, label, ha="center", va="center", fontsize=11.5, color=color, fontweight="bold")
        if i < len(steps) - 1:
            ax.annotate(
                "",
                xy=(xs[i + 1] - 0.1, 0.48),
                xytext=(x + 0.1, 0.48),
                arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#62748a"),
            )

    ax.text(
        0.5,
        0.83,
        "Experiment 4 Workflow: Non-linear and Statistical Analysis of HRV",
        ha="center",
        va="center",
        fontsize=16,
        color="#152438",
        fontweight="bold",
    )
    ax.text(
        0.5,
        0.17,
        "A representative cleaned RR interval series is analysed through geometric, statistical, and complexity-based HRV descriptors.",
        ha="center",
        va="center",
        fontsize=11,
        color="#4f5d75",
    )
    return save_png(fig, "workflow_overview.png")


def create_poincare_figure(rr: np.ndarray, metrics: dict) -> Path:
    x = rr[:-1]
    y = rr[1:]
    center = float(np.mean(rr))
    margin = 35

    fig, ax = plt.subplots(figsize=(7.5, 6.2), facecolor="#fffaf7")
    ax.set_facecolor("white")
    ax.scatter(x, y, s=34, c="#1f4e79", alpha=0.75, edgecolors="white", linewidths=0.5)
    low = min(np.min(x), np.min(y)) - margin
    high = max(np.max(x), np.max(y)) + margin
    ax.plot([low, high], [low, high], linestyle="--", color="#c4522f", linewidth=1.5, label="Line of identity")

    ellipse = Ellipse(
        (center, center),
        width=max(metrics["sd2_ms"] * 2.0, 1.0),
        height=max(metrics["sd1_ms"] * 2.0, 1.0),
        angle=45,
        facecolor="#0d6b63",
        edgecolor="#0d6b63",
        alpha=0.13,
        linewidth=2.0,
    )
    ax.add_patch(ellipse)

    ax.set_title("Poincare Plot of Successive RR Intervals", fontsize=15, color="#152438", fontweight="bold")
    ax.set_xlabel("RR(n) in ms")
    ax.set_ylabel("RR(n+1) in ms")
    ax.set_xlim(low, high)
    ax.set_ylim(low, high)
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, loc="upper left")
    ax.text(
        0.98,
        0.03,
        f"SD1 = {metrics['sd1_ms']:.2f} ms\nSD2 = {metrics['sd2_ms']:.2f} ms",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=10.5,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#fff4ec", edgecolor="#d8b8a8"),
    )
    return save_png(fig, "poincare_plot.png")


def create_histogram_figure(rr: np.ndarray) -> Path:
    fig, ax = plt.subplots(figsize=(7.5, 5.5), facecolor="#fffaf7")
    ax.set_facecolor("white")
    counts, bins, _ = ax.hist(rr, bins="auto", color="#1f4e79", alpha=0.86, edgecolor="white")
    mean_rr = float(np.mean(rr))
    median_rr = float(np.median(rr))
    ax.axvline(mean_rr, color="#c4522f", linestyle="--", linewidth=2, label=f"Mean = {mean_rr:.1f} ms")
    ax.axvline(median_rr, color="#0d6b63", linestyle="-.", linewidth=2, label=f"Median = {median_rr:.1f} ms")
    ax.set_title("Distribution of Cleaned RR Intervals", fontsize=15, color="#152438", fontweight="bold")
    ax.set_xlabel("RR interval in ms")
    ax.set_ylabel("Frequency")
    ax.grid(axis="y", alpha=0.2)
    ax.legend(frameon=False)
    if counts.size:
        ax.text(
            0.98,
            0.93,
            f"Max bin count = {int(np.max(counts))}",
            transform=ax.transAxes,
            ha="right",
            va="top",
            fontsize=10,
            color="#4f5d75",
        )
    return save_png(fig, "rr_histogram.png")


def create_trend_figure(rr: np.ndarray) -> Path:
    diff_rr = np.diff(rr)
    fig, axes = plt.subplots(2, 1, figsize=(8.2, 6.6), sharex=False, facecolor="#fffaf7")
    for ax in axes:
        ax.set_facecolor("white")

    axes[0].plot(np.arange(1, len(rr) + 1), rr, color="#1f4e79", linewidth=1.7)
    axes[0].set_title("RR Interval Trend", fontsize=15, color="#152438", fontweight="bold")
    axes[0].set_ylabel("RR in ms")
    axes[0].grid(alpha=0.2)

    axes[1].plot(np.arange(2, len(rr) + 1), diff_rr, color="#c4522f", linewidth=1.5)
    axes[1].axhline(0, color="#62748a", linestyle="--", linewidth=1.0)
    axes[1].set_title("Successive RR Differences", fontsize=14, color="#152438", fontweight="bold")
    axes[1].set_xlabel("Beat index")
    axes[1].set_ylabel("Delta RR in ms")
    axes[1].grid(alpha=0.2)

    fig.tight_layout()
    return save_png(fig, "rr_trend.png")


def create_boxplot_figure(rr: np.ndarray) -> Path:
    fig, ax = plt.subplots(figsize=(6.3, 5.0), facecolor="#fffaf7")
    ax.set_facecolor("white")
    ax.boxplot(
        rr,
        vert=True,
        patch_artist=True,
        boxprops=dict(facecolor="#dbe7f2", color="#1f4e79", linewidth=1.5),
        medianprops=dict(color="#c4522f", linewidth=2.0),
        whiskerprops=dict(color="#1f4e79"),
        capprops=dict(color="#1f4e79"),
        flierprops=dict(marker="o", markerfacecolor="#0d6b63", markersize=5, markeredgecolor="white"),
    )
    jitter = np.random.default_rng(12).normal(1, 0.03, size=len(rr))
    ax.scatter(jitter, rr, alpha=0.25, s=14, color="#0d6b63")
    ax.set_title("Boxplot of RR Intervals", fontsize=15, color="#152438", fontweight="bold")
    ax.set_ylabel("RR in ms")
    ax.set_xticks([1])
    ax.set_xticklabels(["Cleaned RR series"])
    ax.grid(axis="y", alpha=0.2)
    return save_png(fig, "rr_boxplot.png")


def format_metric(value: float, suffix: str = "", decimals: int = 2) -> str:
    return f"{value:.{decimals}f}{suffix}"


def create_interactive_html(rr: np.ndarray, metrics: dict, time_metrics: dict) -> None:
    x = rr[:-1]
    y = rr[1:]
    beat_index = np.arange(1, len(rr) + 1)
    diff_rr = np.diff(rr)

    fig_poincare = go.Figure()
    fig_poincare.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="markers",
            marker=dict(size=8, color="#1f4e79", opacity=0.72, line=dict(width=0.7, color="white")),
            name="RR pairs",
        )
    )
    axis_min = float(min(np.min(x), np.min(y)) - 30)
    axis_max = float(max(np.max(x), np.max(y)) + 30)
    fig_poincare.add_trace(
        go.Scatter(
            x=[axis_min, axis_max],
            y=[axis_min, axis_max],
            mode="lines",
            line=dict(color="#c4522f", dash="dash"),
            name="Identity line",
        )
    )
    fig_poincare.update_layout(
        title="Interactive Poincare Plot",
        paper_bgcolor="rgba(255,255,255,0.88)",
        plot_bgcolor="rgba(255,255,255,0.96)",
        margin=dict(l=20, r=20, t=45, b=20),
        xaxis_title="RR(n) in ms",
        yaxis_title="RR(n+1) in ms",
        height=420,
    )

    fig_hist = go.Figure()
    fig_hist.add_trace(
        go.Histogram(
            x=rr,
            nbinsx=max(len(np.histogram_bin_edges(rr, bins="auto")) - 1, 10),
            marker_color="#0d6b63",
            opacity=0.82,
            name="RR histogram",
        )
    )
    fig_hist.add_vline(x=float(np.mean(rr)), line_dash="dash", line_color="#c4522f")
    fig_hist.update_layout(
        title="Interactive RR Distribution",
        paper_bgcolor="rgba(255,255,255,0.88)",
        plot_bgcolor="rgba(255,255,255,0.96)",
        margin=dict(l=20, r=20, t=45, b=20),
        xaxis_title="RR interval in ms",
        yaxis_title="Count",
        height=420,
    )

    fig_trend = make_subplots(rows=2, cols=1, shared_xaxes=False, vertical_spacing=0.11, subplot_titles=("RR Interval Trend", "Successive RR Differences"))
    fig_trend.add_trace(go.Scatter(x=beat_index, y=rr, mode="lines", line=dict(color="#1f4e79", width=2), name="RR interval"), row=1, col=1)
    fig_trend.add_trace(go.Scatter(x=np.arange(2, len(rr) + 1), y=diff_rr, mode="lines", line=dict(color="#c4522f", width=1.8), name="Delta RR"), row=2, col=1)
    fig_trend.update_layout(
        height=540,
        paper_bgcolor="rgba(255,255,255,0.88)",
        plot_bgcolor="rgba(255,255,255,0.96)",
        margin=dict(l=20, r=20, t=55, b=20),
        showlegend=False,
    )
    fig_trend.update_xaxes(title_text="Beat index", row=2, col=1)
    fig_trend.update_yaxes(title_text="RR in ms", row=1, col=1)
    fig_trend.update_yaxes(title_text="Delta RR in ms", row=2, col=1)

    fig_box = go.Figure()
    fig_box.add_trace(
        go.Box(
            y=rr,
            boxpoints="all",
            jitter=0.28,
            pointpos=0,
            fillcolor="#dbe7f2",
            line=dict(color="#1f4e79"),
            marker=dict(color="#0d6b63", size=5, opacity=0.35),
            name="RR series",
        )
    )
    fig_box.update_layout(
        title="Interactive Boxplot",
        paper_bgcolor="rgba(255,255,255,0.88)",
        plot_bgcolor="rgba(255,255,255,0.96)",
        margin=dict(l=20, r=20, t=45, b=20),
        yaxis_title="RR interval in ms",
        height=420,
        showlegend=False,
    )

    table_rows = [
        ["Mean RR", format_metric(time_metrics["mean_rr_ms"], " ms")],
        ["SDNN", format_metric(time_metrics["sdnn_ms"], " ms")],
        ["RMSSD", format_metric(time_metrics["rmssd_ms"], " ms")],
        ["SD1", format_metric(metrics["sd1_ms"], " ms")],
        ["SD2", format_metric(metrics["sd2_ms"], " ms")],
        ["SD1/SD2", format_metric(metrics["sd1_sd2_ratio"])],
        ["Triangular Index", format_metric(metrics["triangular_index"])],
        ["Skewness", format_metric(metrics["skewness"])],
        ["Kurtosis", format_metric(metrics["kurtosis"])],
        ["Approximate Entropy", format_metric(metrics["approximate_entropy"], decimals=3)],
        ["Sample Entropy", format_metric(metrics["sample_entropy"], decimals=3)],
    ]
    fig_table = go.Figure(
        data=[
            go.Table(
                header=dict(values=["Metric", "Value"], fill_color="#17324d", font=dict(color="white", size=13), align="left"),
                cells=dict(values=list(zip(*table_rows)), fill_color="#f8fbff", font=dict(color="#1a2333", size=12), align="left", height=28),
            )
        ]
    )
    fig_table.update_layout(height=420, margin=dict(l=10, r=10, t=20, b=10), paper_bgcolor="rgba(0,0,0,0)")

    cards = [
        ("SD1", format_metric(metrics["sd1_ms"], " ms"), "Short-term dispersion"),
        ("SD2", format_metric(metrics["sd2_ms"], " ms"), "Long-term dispersion"),
        ("ApEn", format_metric(metrics["approximate_entropy"], decimals=3), "Regularity estimate"),
        ("SampEn", format_metric(metrics["sample_entropy"], decimals=3), "Complexity estimate"),
    ]

    def card_html(title: str, value: str, note: str) -> str:
        return f"""
        <div class="card">
          <div class="card-title">{title}</div>
          <div class="card-value">{value}</div>
          <div class="card-note">{note}</div>
        </div>
        """

    html = dedent(
        f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1">
          <title>Experiment 4 - General Non-linear and Statistical Analysis of HRV</title>
          <style>
            body {{
              margin: 0;
              font-family: Georgia, "Times New Roman", serif;
              background:
                radial-gradient(circle at top left, rgba(233, 94, 62, 0.13), transparent 28%),
                radial-gradient(circle at top right, rgba(23, 105, 170, 0.14), transparent 32%),
                linear-gradient(180deg, #fffaf7 0%, #f4f7fb 52%, #edf2f7 100%);
              color: #182434;
            }}
            .container {{
              max-width: 1180px;
              margin: 0 auto;
              padding: 28px 20px 48px;
            }}
            .hero {{
              background: linear-gradient(135deg, rgba(18, 42, 66, 0.97), rgba(196, 76, 49, 0.93));
              color: white;
              border-radius: 26px;
              padding: 28px 30px;
              box-shadow: 0 18px 42px rgba(15, 23, 42, 0.18);
            }}
            .hero h1 {{
              margin: 0 0 10px;
              font-size: 2.2rem;
            }}
            .hero p {{
              margin: 0;
              line-height: 1.65;
              opacity: 0.95;
            }}
            .cards {{
              display: grid;
              grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
              gap: 16px;
              margin: 22px 0 26px;
            }}
            .card {{
              background: rgba(255,255,255,0.82);
              border: 1px solid rgba(15, 23, 42, 0.08);
              border-radius: 18px;
              padding: 16px 18px;
              box-shadow: 0 10px 24px rgba(15, 23, 42, 0.07);
            }}
            .card-title {{
              font-size: 0.88rem;
              text-transform: uppercase;
              letter-spacing: 0.08em;
              font-weight: 700;
              color: #8a4b35;
            }}
            .card-value {{
              font-size: 1.95rem;
              font-weight: 700;
              color: #152438;
              margin: 6px 0;
            }}
            .card-note {{
              color: #506173;
            }}
            .section {{
              background: rgba(255,255,255,0.72);
              border-radius: 22px;
              padding: 18px 18px 10px;
              margin-top: 18px;
              box-shadow: 0 10px 24px rgba(15, 23, 42, 0.06);
            }}
            .section h2 {{
              margin: 4px 4px 6px;
              font-size: 1.35rem;
            }}
            .section p {{
              margin: 0 4px 10px;
              line-height: 1.7;
              color: #314255;
            }}
            .grid-two {{
              display: grid;
              grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
              gap: 16px;
            }}
          </style>
        </head>
        <body>
          <div class="container">
            <section class="hero">
              <h1>Experiment 4: Non-linear and Statistical Analysis of HRV</h1>
              <p>
                This interactive companion presents a general laboratory-style study of geometric, statistical,
                and entropy-based analysis of a representative cleaned RR interval sequence.
                The aim is to support a polished academic presentation with clear visuals, concise metrics, and standalone interpretation.
              </p>
            </section>

            <section class="cards">
              {''.join(card_html(title, value, note) for title, value, note in cards)}
            </section>

            <section class="section">
              <h2>Interpretive Focus</h2>
              <p>
                Non-linear HRV analysis explores structure that is not fully captured by mean values alone.
                The Poincare plot reveals beat-to-beat geometry, histogram and boxplot views summarise distributional shape,
                and entropy measures quantify regularity and complexity.
              </p>
            </section>

            <section class="section grid-two">
              <div>{fig_poincare.to_html(full_html=False, include_plotlyjs='inline')}</div>
              <div>{fig_hist.to_html(full_html=False, include_plotlyjs=False)}</div>
            </section>

            <section class="section grid-two">
              <div>{fig_trend.to_html(full_html=False, include_plotlyjs=False)}</div>
              <div>{fig_box.to_html(full_html=False, include_plotlyjs=False)}</div>
            </section>

            <section class="section">
              <h2>Metric Table</h2>
              <p>
                The table below summarises the principal statistical and non-linear descriptors used in the report.
                Together they describe dispersion, asymmetry, peakedness, geometric spread, and signal irregularity.
              </p>
              {fig_table.to_html(full_html=False, include_plotlyjs=False)}
            </section>
          </div>
        </body>
        </html>
        """
    )
    HTML_PATH.write_text(html, encoding="utf-8")


def main() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    rr = build_rr_series()
    time_metrics = time_domain_metrics(rr)
    metrics = nonlinear_metrics(rr)
    metrics["approximate_entropy"] = float(approximate_entropy(rr))
    metrics["sample_entropy"] = float(sample_entropy(rr))
    metrics["rr_count"] = int(rr.size)
    metrics["mean_rr_ms"] = float(np.mean(rr))
    metrics["std_rr_ms"] = float(np.std(rr, ddof=1))

    df = pd.DataFrame(
        {
            "beat_index": np.arange(1, len(rr) + 1),
            "rr_ms": rr,
        }
    )
    df["delta_rr_ms"] = df["rr_ms"].diff()
    df.to_csv(CSV_PATH, index=False)

    paths = {
        "workflow_figure": str(create_workflow_figure()),
        "poincare_figure": str(create_poincare_figure(rr, metrics)),
        "histogram_figure": str(create_histogram_figure(rr)),
        "trend_figure": str(create_trend_figure(rr)),
        "boxplot_figure": str(create_boxplot_figure(rr)),
        "csv_path": str(CSV_PATH),
        "html_path": str(HTML_PATH),
    }

    payload = {
        "metrics": metrics,
        "time_metrics": time_metrics,
        "paths": paths,
        "report_note": "Figures are generated from a representative cleaned RR interval sequence for educational demonstration of non-linear and statistical HRV analysis.",
    }
    METRICS_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    create_interactive_html(rr, metrics, time_metrics)
    print(f"Created assets in {ASSET_DIR}")
    print(f"Created interactive HTML report at {HTML_PATH}")


if __name__ == "__main__":
    main()
