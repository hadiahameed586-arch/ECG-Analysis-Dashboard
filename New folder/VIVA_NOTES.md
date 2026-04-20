# ECG and HRV Analysis Dashboard Viva Notes

## How to open the dashboard

Double-click `run_dashboard.bat`

or run:

```powershell
cd "C:\Users\hp\Desktop\AI OEL Python"
python -m streamlit run app.py
```

Then open:

```text
http://localhost:8501
```

## Short introduction

This project is a Python-based ECG and HRV analysis dashboard that works on real ECG datasets. It applies a Pan-Tompkins inspired pipeline for R-peak detection and then performs time-domain, frequency-domain, non-linear, and entropy-based HRV analysis in one integrated interface.

## What makes this project strong

- It uses real ECG data instead of only synthetic signals.
- It combines multiple lab concepts into one complete system.
- It connects signal processing with physiological interpretation.
- It presents both visual analysis and numerical biomarkers in a dashboard format.

## Demo flow

1. Open the dashboard and select a PhysioNet record.
2. Show the raw ECG and filtered ECG plots.
3. Explain that the filtered signal improves QRS visibility.
4. Show the detected R-peaks on the ECG.
5. Explain that RR intervals are calculated from consecutive R-peaks.
6. Open the time-domain section and discuss Mean HR, SDNN, and RMSSD.
7. Open the frequency-domain section and discuss VLF, LF, HF, and LF/HF ratio.
8. Open the non-linear section and discuss Poincare plot, Approximate Entropy, and Sample Entropy.
9. End with the project overview tab.

## Simple explanation of each part

### R-peak detection

The ECG signal is first filtered to emphasize the QRS complex. After that, derivative, squaring, and moving-window integration stages are used to highlight candidate beats. Peaks are then detected and refined as R-peaks.

### Time-domain HRV

Time-domain HRV shows how much beat-to-beat timing changes over time. Metrics like SDNN and RMSSD indicate overall and short-term variability.

### Frequency-domain HRV

Frequency-domain analysis studies how RR interval power is distributed across different frequency bands. LF and HF components help describe autonomic nervous system activity.

### Non-linear HRV

Non-linear analysis captures complex beat dynamics that are not fully described by average-based metrics. Poincare plot features, entropy, and statistical descriptors make the analysis more advanced and realistic.

## If teacher asks: why is this unique?

This project is unique because it is not limited to a single algorithm or a single HRV metric. It combines ECG preprocessing, Pan-Tompkins style detection, classical HRV analysis, and advanced non-linear complexity analysis into one realistic dashboard using real clinical data.

## If teacher asks: why did you choose real data?

Real ECG data makes the project more practical and meaningful because it includes realistic rhythm patterns and signal variations. That makes the dashboard more suitable for demonstrating actual biomedical signal analysis.

## If teacher asks: what is the final outcome?

The final outcome is a complete dashboard that transforms raw ECG data into interpretable HRV information through visualization, numerical analysis, and physiological insight.
