# Laboratory Report
## ECG and HRV Analysis Dashboard Using a Pan-Tompkins-Inspired Detection Pipeline

Student Name: ____________________

Registration Number: ____________________

Course: Biomedical Signal Processing Laboratory

Instructor: ____________________

Institution: ____________________

Submission Date: 19 April 2026

## Abstract
This laboratory project presents the design and implementation of an interactive ECG and heart rate variability (HRV) analysis dashboard developed in Python. The system accepts either real ECG records from PhysioNet or user-uploaded CSV signals, performs preprocessing, detects R-peaks using a Pan-Tompkins-inspired workflow, extracts RR intervals, and computes a broad set of HRV indicators. The analytical scope includes time-domain, frequency-domain, non-linear, and entropy-based measures, thereby extending the work beyond a single experiment into a complete exploratory platform for biomedical signal analysis. The implementation combines Streamlit for the interface, Plotly for visualization, and NumPy, SciPy, Pandas, and WFDB for numerical processing and data access. The resulting dashboard demonstrates how classical signal-processing methods can be transformed into a practical, presentation-ready analytical system. The project is academically valuable because it connects physiological interpretation with algorithmic processing, uses realistic ECG data, and integrates multiple laboratory concepts into one coherent workflow.

## Introduction
Electrocardiography is among the most important non-invasive tools for observing the electrical activity of the heart. A raw ECG signal contains diagnostically significant structures, especially the QRS complex, from which the occurrence of ventricular depolarization can be identified. Reliable detection of the R-peak enables the estimation of RR intervals, which in turn form the basis of heart rate variability analysis.

HRV is widely used to study beat-to-beat variation and to infer aspects of autonomic regulation. Classical HRV analysis includes time-domain and frequency-domain measures, while modern analytical practice also benefits from non-linear descriptors and entropy-based indices that capture hidden structure and complexity in cardiovascular dynamics. For this reason, a robust laboratory project should not stop at simple peak detection; rather, it should demonstrate the full pathway from signal acquisition to interpretive physiological metrics.

The present project addresses that need by implementing an ECG and HRV dashboard as a complete analytical environment. Instead of isolating preprocessing, peak detection, and HRV computation into separate tasks, the system unifies them in a single interface that supports both algorithmic explanation and visual demonstration. This gives the project a stronger academic character and makes it particularly suitable for an open-ended laboratory submission.

## Objectives
- To build an interactive Python dashboard for ECG inspection and HRV analysis.
- To load realistic ECG data from PhysioNet and support custom CSV-based ECG input.
- To preprocess ECG signals and enhance the QRS complex using a Pan-Tompkins-inspired pipeline.
- To detect and refine R-peaks accurately enough for downstream HRV computation.
- To generate RR intervals and clean them before analysis.
- To compute representative time-domain HRV metrics such as mean RR, mean heart rate, SDNN, RMSSD, NN50, and pNN50.
- To compute frequency-domain HRV measures including VLF, LF, HF, and LF/HF ratio using Welch power spectral density estimation.
- To extend the analysis with non-linear and complexity measures including Poincare indices, triangular index, skewness, kurtosis, Approximate Entropy, and Sample Entropy.
- To present all outputs in a clear dashboard suitable for demonstration, viva presentation, and laboratory evaluation.

## Software and Tools
The project is implemented in Python and organised into a lightweight modular architecture.

- `app.py` provides the Streamlit-based interface and the main orchestration logic.
- `src/data_loader.py` handles data access for PhysioNet records and uploaded CSV files.
- `src/ecg_processing.py` contains filtering, signal normalization, R-peak detection, peak refinement, and signal quality summary functions.
- `src/hrv_analysis.py` implements RR cleaning, time-domain metrics, frequency-domain metrics, non-linear metrics, and entropy calculations.

The major software libraries used are as follows.

- Streamlit for the interactive dashboard.
- Plotly for visualisation of ECG, RR trends, spectral content, and Poincare plots.
- NumPy for vectorised numerical computation.
- Pandas for tabular organisation of data and metric summaries.
- SciPy for signal filtering, peak detection, interpolation, detrending, statistics, and spectral estimation.
- WFDB for loading real ECG records from PhysioNet databases.

## Data Source
The dashboard is designed to work with real ECG records from PhysioNet, notably the MIT-BIH Arrhythmia Database and the Normal Sinus Rhythm Database. These datasets are widely used in biomedical engineering because they provide realistic cardiac signals containing clinically meaningful patterns, rhythm variability, and practical recording imperfections.

Support for user-uploaded CSV files is also included. This design decision increases the flexibility of the project by allowing the same analytical pipeline to be applied to custom or instructor-provided ECG recordings. Accordingly, the dashboard is both research-oriented and presentation-friendly.

## Methodology
The overall processing pipeline follows the standard logic of ECG-to-HRV transformation.

1. Acquire the ECG signal from PhysioNet or a CSV file.
2. Convert the signal into a time-indexed data structure.
3. Normalise the signal to stabilise the amplitude scale.
4. Apply a bandpass filter to emphasise the QRS complex.
5. Differentiate the filtered waveform to highlight rapid transitions.
6. Square the differentiated signal to accentuate large slopes and suppress sign changes.
7. Apply moving-window integration to smooth the energy envelope.
8. Detect candidate peaks using thresholding and distance constraints.
9. Refine candidate locations to obtain the final R-peak positions.
10. Compute RR intervals from consecutive R-peaks.
11. Remove physiologically implausible or statistically extreme RR intervals.
12. Compute time-domain, frequency-domain, non-linear, and entropy-based HRV measures.
13. Present the results through plots, tables, and metric cards.

## ECG Preprocessing and R-Peak Detection
The ECG preprocessing stage is implemented in `src/ecg_processing.py`. A Butterworth bandpass filter with a passband of 5 Hz to 15 Hz and order 2 is applied using zero-phase filtering. This frequency range enhances the QRS complex while suppressing low-frequency drift and high-frequency noise.

After filtering, the signal undergoes a sequence inspired by the Pan-Tompkins algorithm.

- Differentiation emphasises steep slopes associated with the QRS complex.
- Squaring makes all values positive and increases the influence of high-amplitude transitions.
- Moving-window integration, using a 150 ms window, forms an energy envelope that helps isolate likely beat locations.

Candidate peaks are then identified with `scipy.signal.find_peaks`. The implementation imposes a minimum inter-peak distance of 0.25 s and uses an adaptive threshold based on the mean and standard deviation of the integrated waveform. Peak prominence is also constrained to suppress weak false positives.

Detected peak candidates are subsequently refined by searching for the local maximum within an 80 ms neighbourhood in the filtered ECG. This refinement improves the temporal accuracy of R-peak placement and makes the RR interval series more reliable.

It is important to note that the implementation is Pan-Tompkins-inspired rather than a verbatim reproduction of the original 1985 real-time algorithm. Nevertheless, it preserves the essential conceptual sequence of QRS enhancement, peak selection, and beat localisation.

## RR Interval Generation and Cleaning
RR intervals are computed as the difference between successive refined R-peak indices and are converted from samples to milliseconds using the sampling frequency. Because raw RR series can contain implausible values or outliers caused by noise, misdetections, or ectopic behaviour, a cleaning stage is applied before HRV analysis.

The cleaning logic retains only finite RR intervals between 300 ms and 2000 ms. When sufficient data are present, a median-based robust outlier rejection step is also used. The algorithm computes the median absolute deviation and removes values with a robust z-score greater than 3.5. This approach is appropriate for laboratory work because it is simple, stable, and less sensitive to extreme points than mean-based filtering.

## Time-Domain HRV Analysis
Time-domain HRV metrics are computed from the cleaned RR series. The dashboard includes:

- Mean RR, representing the average beat-to-beat interval.
- Mean heart rate, derived from the reciprocal of the mean RR interval.
- SDNN, representing the standard deviation of the RR intervals and reflecting overall variability.
- RMSSD, representing the root mean square of successive differences and reflecting short-term vagal activity.
- NN50, the count of adjacent RR differences greater than 50 ms.
- pNN50, the percentage of adjacent RR differences greater than 50 ms.
- Minimum and maximum RR intervals, which provide additional descriptive bounds.

These measures are standard in HRV analysis and offer an immediately interpretable summary of the temporal variation in cardiac rhythm.

## Frequency-Domain HRV Analysis
Frequency-domain analysis is implemented using the cleaned RR intervals. Since RR intervals are unevenly spaced by nature, the series is first converted into cumulative time, interpolated to a uniform 4 Hz grid, and detrended. Welch power spectral density estimation is then performed using a segment length adapted to the available data.

The dashboard estimates spectral power in the following bands.

- Very low frequency, 0.0033 to 0.04 Hz.
- Low frequency, 0.04 to 0.15 Hz.
- High frequency, 0.15 to 0.40 Hz.

From these band powers, the LF/HF ratio is also computed. In physiological interpretation, LF and HF components are often discussed in relation to autonomic modulation, while the LF/HF ratio is frequently used as a coarse balance indicator. In an academic report, however, these quantities should be interpreted carefully rather than as direct one-to-one measures of sympathetic or parasympathetic drive.

## Non-Linear and Entropy-Based Analysis
To strengthen the analytical depth of the project, the dashboard includes non-linear and complexity measures. The Poincare plot is constructed from successive RR pairs, RR(n) versus RR(n+1), and the following descriptors are calculated.

- SD1, representing short-axis dispersion and short-term variability.
- SD2, representing long-axis dispersion and longer-term variability.
- SD1/SD2 ratio, representing the relative balance between short- and long-range variation.
- Triangular index, derived from the RR histogram.
- Skewness and kurtosis, which describe the shape of the RR distribution.

In addition, Approximate Entropy and Sample Entropy are computed with embedding dimension `m = 2` and tolerance `r = 0.2 x standard deviation`. These measures quantify regularity and complexity. Lower entropy suggests more predictable dynamics, whereas higher entropy reflects richer or less regular beat-to-beat organisation.

## Dashboard Design and User Interface
The interface is built in Streamlit and arranged for presentation clarity. A sidebar allows the user to choose the signal source, select a PhysioNet database and record, or upload a custom CSV file. Additional controls define the visible duration and starting time of the waveform segment.

The main page displays:

- Summary metric cards for record identity, detected beats, mean heart rate, RMSSD, SDNN, LF/HF ratio, Approximate Entropy, and Sample Entropy.
- An ECG exploration view showing raw ECG, filtered ECG, and detected R-peaks.
- A processing-stage view showing differentiated, squared, and integrated signals with the detection threshold.
- A time-domain tab with RR trends, heart-rate trends, and metric tables.
- A frequency-domain tab with the power spectral density and band summaries.
- A non-linear tab with the Poincare plot and advanced descriptors.
- A presentation summary tab that synthesises the project contribution.

The visual design is intentionally modern and demonstration-oriented, which strengthens the project’s suitability for oral presentation and evaluation.

## Results and Observations
The implemented system successfully realises the full analytical path from ECG acquisition to HRV interpretation. When a valid ECG record is loaded, the dashboard presents the raw signal and its filtered counterpart, allowing the effect of preprocessing to be inspected directly. The differentiated, squared, and integrated stages visibly show how the QRS complex becomes progressively more prominent, thereby making the peak-detection logic easy to explain in a viva setting.

The R-peak detection stage produces a sequence of refined beat locations that can be overlaid on the filtered ECG. This is especially useful for validating that the algorithm is selecting physiologically meaningful peaks rather than arbitrary local maxima. From these detections, the system generates RR intervals and converts them into descriptive and analytical HRV outputs.

The time-domain analysis provides interpretable measures of rhythm variability, while the frequency-domain view reveals how power is distributed across the VLF, LF, and HF bands when sufficient RR coverage is available. The Poincare plot and entropy measures further enrich the interpretation by moving beyond averages and variance into structural and complexity-based characteristics of the rhythm.

The most important result of this project is therefore not merely a single number or graph, but the successful integration of multiple analytical layers into one coherent platform. The dashboard demonstrates that ECG processing, HRV analytics, and visual communication can be combined into a unified biomedical signal-analysis system.

## Discussion
This project is academically strong for several reasons. First, it uses realistic ECG input rather than relying solely on synthetic examples. Second, it adopts a recognised QRS detection philosophy derived from the Pan-Tompkins framework, which gives the processing pipeline both historical relevance and technical credibility. Third, it does not treat HRV as a single metric but instead approaches it as a multidimensional concept encompassing temporal, spectral, geometric, statistical, and entropy-based descriptions.

From a systems perspective, the modular structure of the code improves readability and maintainability. Separating data loading, ECG processing, and HRV computation into different modules reflects good engineering practice and makes the project easier to extend. The Streamlit interface further improves the educational value of the project because the algorithm can be explained through live plots rather than only through static text.

The project also illustrates an important engineering principle: biomedical signals should be interpreted cautiously and with awareness of processing assumptions. For example, spectral HRV analysis requires enough RR data to produce a stable estimate, and entropy measures can become unreliable on very short or heavily corrupted sequences. This awareness of methodological limitation improves the scientific quality of the work.

## Limitations
Although the project is strong as an educational and analytical system, several limitations should be acknowledged.

- The dashboard is not a clinical device and is not intended for diagnostic use.
- R-peak accuracy depends on ECG quality, noise level, and rhythm morphology.
- The implemented detector is inspired by Pan-Tompkins but is not a certified or fully benchmarked clinical implementation.
- Frequency-domain HRV requires adequate signal duration and a sufficiently stable RR series.
- Entropy and non-linear measures may be unstable when the number of valid RR intervals is small.
- PhysioNet access may require internet connectivity during first-time record retrieval.

These limitations do not reduce the educational value of the project; rather, they show appropriate scientific caution.

## Conclusion
In conclusion, this laboratory project successfully delivers a complete ECG and HRV analysis dashboard in Python. The system loads realistic ECG signals, enhances the QRS complex through a Pan-Tompkins-inspired processing chain, detects R-peaks, generates and cleans RR intervals, and computes a broad collection of HRV metrics. By integrating time-domain, frequency-domain, non-linear, and entropy-based methods into one interface, the project moves beyond a routine lab exercise and becomes a comprehensive analytical tool.

The work demonstrates both technical implementation skill and sound biomedical reasoning. It is especially suitable for an open-ended laboratory because it combines algorithm design, data analysis, physiological interpretation, and effective presentation in a single deliverable. Overall, the project meets its objectives and provides a strong foundation for further work in cardiac signal analysis, wearable health monitoring, and advanced biomedical informatics.

## Future Enhancements
- Add benchmark evaluation against annotated R-peak databases.
- Include signal-quality indices beyond the current SNR proxy.
- Support export of plots and metrics directly from the dashboard.
- Add comparative analysis between multiple records or subjects.
- Extend the platform with arrhythmia-specific interpretation modules.
- Provide optional machine learning components for classification tasks while preserving the current signal-processing core.

## References
1. Pan, J., and Tompkins, W. J. 1985. A real-time QRS detection algorithm. IEEE Transactions on Biomedical Engineering, 32(3), 230-236.
2. Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology. 1996. Heart rate variability: Standards of measurement, physiological interpretation, and clinical use. Circulation, 93(5), 1043-1065.
3. Goldberger, A. L., Amaral, L. A. N., Glass, L., Hausdorff, J. M., Ivanov, P. C., Mark, R. G., Mietus, J. E., Moody, G. B., Peng, C. K., and Stanley, H. E. 2000. PhysioBank, PhysioToolkit, and PhysioNet: Components of a new research resource for complex physiologic signals. Circulation, 101(23), e215-e220.
4. Welch, P. D. 1967. The use of fast Fourier transform for the estimation of power spectra: A method based on time averaging over short, modified periodograms. IEEE Transactions on Audio and Electroacoustics, 15(2), 70-73.

## Appendix: Implementation Notes
The current codebase implements the following parameter choices.

- Bandpass filter: 5 to 15 Hz, Butterworth order 2.
- Moving-window integration width: 150 ms.
- Minimum peak spacing: 0.25 s.
- Detection threshold: mean of integrated signal plus 0.45 times its standard deviation.
- Peak prominence requirement: 0.35 times the standard deviation of the integrated signal.
- Peak refinement window: plus or minus 80 ms around each candidate.
- RR acceptance range: 300 ms to 2000 ms.
- Robust RR cleaning: median absolute deviation based filtering with a robust z-score threshold of 3.5.
- Frequency interpolation rate: 4 Hz.
- Entropy parameters: `m = 2`, `r = 0.2 x standard deviation`.

These parameter choices are appropriate for an educational dashboard and are explicitly reflected in the project implementation.
