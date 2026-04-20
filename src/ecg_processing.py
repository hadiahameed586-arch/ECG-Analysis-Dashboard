from __future__ import annotations

import numpy as np
from scipy import signal


def bandpass_filter(ecg: np.ndarray, fs: float, lowcut: float = 5.0, highcut: float = 15.0, order: int = 2) -> np.ndarray:
    nyquist = 0.5 * fs
    low = lowcut / nyquist
    high = highcut / nyquist
    b, a = signal.butter(order, [low, high], btype="bandpass")
    return signal.filtfilt(b, a, ecg)


def normalize_signal(ecg: np.ndarray) -> np.ndarray:
    ecg = np.asarray(ecg, dtype=float)
    std = np.std(ecg)
    if std == 0:
        return np.zeros_like(ecg)
    return (ecg - np.mean(ecg)) / std


def pan_tompkins_detector(ecg: np.ndarray, fs: float) -> dict:
    filtered = bandpass_filter(ecg, fs)
    differentiated = np.ediff1d(filtered, to_begin=0)
    squared = differentiated ** 2

    window_size = max(int(0.150 * fs), 1)
    mwa_kernel = np.ones(window_size) / window_size
    integrated = np.convolve(squared, mwa_kernel, mode="same")

    min_distance = max(int(0.25 * fs), 1)
    threshold = np.mean(integrated) + 0.45 * np.std(integrated)
    peaks, properties = signal.find_peaks(
        integrated,
        distance=min_distance,
        height=threshold,
        prominence=np.std(integrated) * 0.35,
    )

    refined_peaks = refine_r_peaks(filtered, peaks, fs)
    rr_intervals_ms = np.diff(refined_peaks) / fs * 1000.0

    return {
        "filtered": filtered,
        "differentiated": differentiated,
        "squared": squared,
        "integrated": integrated,
        "peak_candidates": peaks,
        "r_peaks": refined_peaks,
        "rr_intervals_ms": rr_intervals_ms,
        "threshold": threshold,
        "peak_heights": properties.get("peak_heights", np.array([])),
    }


def refine_r_peaks(filtered_ecg: np.ndarray, coarse_peaks: np.ndarray, fs: float, search_ms: float = 0.08) -> np.ndarray:
    search_radius = max(int(search_ms * fs), 1)
    refined = []
    signal_length = filtered_ecg.size

    for peak in coarse_peaks:
        start = max(peak - search_radius, 0)
        end = min(peak + search_radius + 1, signal_length)
        local_segment = filtered_ecg[start:end]
        if local_segment.size == 0:
            continue
        local_idx = np.argmax(local_segment)
        refined.append(start + int(local_idx))

    if not refined:
        return np.array([], dtype=int)

    refined = np.unique(np.array(refined, dtype=int))
    return refined


def compute_heart_rate(rr_intervals_ms: np.ndarray) -> np.ndarray:
    rr_intervals_ms = np.asarray(rr_intervals_ms, dtype=float)
    valid = rr_intervals_ms > 0
    hr = np.zeros_like(rr_intervals_ms)
    hr[valid] = 60000.0 / rr_intervals_ms[valid]
    return hr


def build_quality_summary(ecg: np.ndarray, filtered: np.ndarray, r_peaks: np.ndarray, fs: float) -> dict:
    duration_s = ecg.size / fs
    peak_density = len(r_peaks) / max(duration_s / 60.0, 1e-9)
    snr_proxy = np.var(filtered) / max(np.var(ecg - filtered), 1e-9)

    return {
        "duration_s": duration_s,
        "detected_beats": int(len(r_peaks)),
        "beats_per_min_proxy": float(peak_density),
        "snr_proxy": float(snr_proxy),
    }
