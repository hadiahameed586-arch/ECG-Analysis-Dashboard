<<<<<<< HEAD
# ECG and HRV Intelligence Dashboard

This project is a complete Python dashboard for an open-ended biomedical signal processing lab. It analyzes real ECG data, detects R-peaks using a Pan-Tompkins style workflow, and computes HRV metrics across time, frequency, and non-linear domains.

## What the dashboard includes

- Real ECG loading from PhysioNet databases
- Pan-Tompkins style R-peak detection pipeline
- RR interval extraction and heart-rate trend analysis
- Time-domain HRV: Mean RR, Mean HR, SDNN, RMSSD, NN50, pNN50
- Frequency-domain HRV: VLF, LF, HF, LF/HF using Welch PSD
- Non-linear and statistical HRV: Poincare SD1/SD2, triangular index, skewness, kurtosis
- Complexity measures: Approximate Entropy and Sample Entropy
- Upload option for custom CSV ECG signals

## Recommended dataset

The app is preconfigured for real ECG records from PhysioNet:

- MIT-BIH Arrhythmia Database
- Normal Sinus Rhythm Database

These are realistic datasets commonly used in ECG and HRV research.

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

## How to present it

You can explain your project in this sequence:

1. Load a real ECG record from PhysioNet.
2. Show how bandpass filtering and Pan-Tompkins stages isolate the QRS complex.
3. Explain R-peak detection and RR interval generation.
4. Demonstrate time-domain HRV metrics such as SDNN and RMSSD.
5. Demonstrate frequency-domain HRV with LF and HF bands.
6. Explain non-linear HRV and entropy as advanced signal complexity features.

## Project structure

```text
app.py
requirements.txt
README.md
src/
  data_loader.py
  ecg_processing.py
  hrv_analysis.py
```

## Notes

- PhysioNet loading needs internet the first time a record is fetched.
- If you already have your own ECG CSV, upload it from the sidebar.
- The implementation is educational and presentation-friendly, while still using realistic signal-processing steps.
=======
# ECG-Analysis-Dashboard
>>>>>>> 650102db77d32ce342ef9a3f1860ce382b9acff2
