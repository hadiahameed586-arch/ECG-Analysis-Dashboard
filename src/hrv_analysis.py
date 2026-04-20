from __future__ import annotations

import math

import numpy as np
from scipy import interpolate, signal, stats


def clean_rr_intervals(rr_intervals_ms: np.ndarray) -> np.ndarray:
    rr = np.asarray(rr_intervals_ms, dtype=float)
    rr = rr[np.isfinite(rr)]
    rr = rr[(rr >= 300) & (rr <= 2000)]
    if rr.size < 3:
        return rr

    median_rr = np.median(rr)
    deviation = np.abs(rr - median_rr)
    mad = np.median(deviation)
    if mad == 0:
        return rr

    robust_z = 0.6745 * deviation / mad
    return rr[robust_z < 3.5]


def time_domain_metrics(rr_intervals_ms: np.ndarray) -> dict:
    rr = clean_rr_intervals(rr_intervals_ms)
    diff_rr = np.diff(rr)

    return {
        "mean_rr_ms": float(np.mean(rr)) if rr.size else math.nan,
        "mean_hr_bpm": float(60000.0 / np.mean(rr)) if rr.size else math.nan,
        "sdnn_ms": float(np.std(rr, ddof=1)) if rr.size > 1 else math.nan,
        "rmssd_ms": float(np.sqrt(np.mean(diff_rr ** 2))) if diff_rr.size else math.nan,
        "nn50": int(np.sum(np.abs(diff_rr) > 50)) if diff_rr.size else 0,
        "pnn50_percent": float(np.mean(np.abs(diff_rr) > 50) * 100.0) if diff_rr.size else math.nan,
        "min_rr_ms": float(np.min(rr)) if rr.size else math.nan,
        "max_rr_ms": float(np.max(rr)) if rr.size else math.nan,
        "rr_count": int(rr.size),
    }


def frequency_domain_metrics(rr_intervals_ms: np.ndarray, interp_fs: float = 4.0) -> dict:
    rr = clean_rr_intervals(rr_intervals_ms)
    if rr.size < 4:
        return {
            "frequencies_hz": np.array([]),
            "psd": np.array([]),
            "vlf_power": math.nan,
            "lf_power": math.nan,
            "hf_power": math.nan,
            "lf_hf_ratio": math.nan,
            "interp_time_s": np.array([]),
            "interp_rr_ms": np.array([]),
        }

    rr_s = rr / 1000.0
    t = np.cumsum(rr_s)
    t = t - t[0]

    uniform_t = np.arange(0, t[-1], 1.0 / interp_fs)
    interpolator = interpolate.interp1d(t, rr, kind="cubic", fill_value="extrapolate")
    interp_rr = interpolator(uniform_t)
    interp_rr = signal.detrend(interp_rr)

    nperseg = min(256, interp_rr.size)
    if nperseg < 8:
        return {
            "frequencies_hz": np.array([]),
            "psd": np.array([]),
            "vlf_power": math.nan,
            "lf_power": math.nan,
            "hf_power": math.nan,
            "lf_hf_ratio": math.nan,
            "interp_time_s": uniform_t,
            "interp_rr_ms": interp_rr,
        }

    frequencies, psd = signal.welch(interp_rr, fs=interp_fs, nperseg=nperseg)
    vlf_power = band_power(frequencies, psd, 0.0033, 0.04)
    lf_power = band_power(frequencies, psd, 0.04, 0.15)
    hf_power = band_power(frequencies, psd, 0.15, 0.4)

    return {
        "frequencies_hz": frequencies,
        "psd": psd,
        "vlf_power": vlf_power,
        "lf_power": lf_power,
        "hf_power": hf_power,
        "lf_hf_ratio": float(lf_power / hf_power) if hf_power and not math.isnan(hf_power) else math.nan,
        "interp_time_s": uniform_t,
        "interp_rr_ms": interp_rr,
    }


def band_power(freqs: np.ndarray, psd: np.ndarray, low: float, high: float) -> float:
    mask = (freqs >= low) & (freqs < high)
    if not np.any(mask):
        return math.nan
    return float(np.trapezoid(psd[mask], freqs[mask]))


def nonlinear_metrics(rr_intervals_ms: np.ndarray) -> dict:
    rr = clean_rr_intervals(rr_intervals_ms)
    if rr.size < 3:
        return {
            "sd1_ms": math.nan,
            "sd2_ms": math.nan,
            "sd1_sd2_ratio": math.nan,
            "triangular_index": math.nan,
            "skewness": math.nan,
            "kurtosis": math.nan,
        }

    x1 = rr[:-1]
    x2 = rr[1:]
    diff_rr = x2 - x1

    sd1 = np.sqrt(np.var(diff_rr, ddof=1) / 2.0) if diff_rr.size > 1 else math.nan
    sd2 = np.sqrt(2.0 * np.var(rr, ddof=1) - (sd1 ** 2)) if rr.size > 1 and not math.isnan(sd1) else math.nan

    hist, _ = np.histogram(rr, bins="auto")
    triangular_index = float(rr.size / np.max(hist)) if hist.size and np.max(hist) > 0 else math.nan

    return {
        "sd1_ms": float(sd1),
        "sd2_ms": float(sd2),
        "sd1_sd2_ratio": float(sd1 / sd2) if sd2 and not math.isnan(sd2) else math.nan,
        "triangular_index": triangular_index,
        "skewness": float(stats.skew(rr, bias=False)),
        "kurtosis": float(stats.kurtosis(rr, bias=False)),
    }


def approximate_entropy(signal_values: np.ndarray, m: int = 2, r_scale: float = 0.2) -> float:
    x = np.asarray(signal_values, dtype=float)
    if x.size <= m + 1:
        return math.nan
    r = r_scale * np.std(x)
    if r == 0:
        return 0.0

    def _phi(order: int) -> float:
        embedded = np.array([x[i : i + order] for i in range(len(x) - order + 1)])
        counts = []
        for pattern in embedded:
            distances = np.max(np.abs(embedded - pattern), axis=1)
            counts.append(np.mean(distances <= r))
        counts = np.clip(np.asarray(counts, dtype=float), 1e-12, None)
        return float(np.mean(np.log(counts)))

    return _phi(m) - _phi(m + 1)


def sample_entropy(signal_values: np.ndarray, m: int = 2, r_scale: float = 0.2) -> float:
    x = np.asarray(signal_values, dtype=float)
    n = x.size
    if n <= m + 1:
        return math.nan

    r = r_scale * np.std(x)
    if r == 0:
        return 0.0

    def _count(order: int) -> float:
        templates = np.array([x[i : i + order] for i in range(n - order + 1)])
        total = 0
        for i in range(len(templates)):
            distances = np.max(np.abs(templates[i + 1 :] - templates[i]), axis=1)
            total += np.sum(distances <= r)
        return float(total)

    b = _count(m)
    a = _count(m + 1)
    if a == 0 or b == 0:
        return math.nan
    return float(-np.log(a / b))
