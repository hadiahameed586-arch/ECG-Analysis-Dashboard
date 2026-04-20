from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

try:
    import wfdb
except ImportError:  # pragma: no cover - handled in UI
    wfdb = None


PHYSIONET_DATABASES = {
    "MIT-BIH Arrhythmia": {
        "slug": "mitdb",
        "records": ["100", "101", "102", "103", "104", "105", "106", "107", "108", "109"],
        "description": "Clinical ECG records with diverse rhythms and realistic noise.",
    },
    "Normal Sinus Rhythm": {
        "slug": "nsrdb",
        "records": ["16265", "16272", "16273", "16420", "16483", "16539"],
        "description": "Useful when you want clean sinus ECG for HRV demonstration.",
    },
}


@dataclass
class ECGRecord:
    source_name: str
    record_name: str
    signal: np.ndarray
    fs: float
    samples: np.ndarray
    metadata: dict


def list_records(database_name: str) -> list[str]:
    return PHYSIONET_DATABASES[database_name]["records"]


def get_database_description(database_name: str) -> str:
    return PHYSIONET_DATABASES[database_name]["description"]


def load_physionet_record(database_name: str, record_name: str, channel: int = 0) -> ECGRecord:
    if wfdb is None:
        raise ImportError("wfdb is not installed. Please run: pip install -r requirements.txt")

    db = PHYSIONET_DATABASES[database_name]["slug"]
    record = wfdb.rdrecord(record_name, pn_dir=db)
    signal = record.p_signal[:, channel]
    fs = float(record.fs)
    samples = np.arange(signal.size)
    metadata = {
        "units": record.units[channel] if record.units else "mV",
        "sig_name": record.sig_name[channel] if record.sig_name else f"channel_{channel}",
        "comments": list(record.comments or []),
    }
    return ECGRecord(
        source_name=database_name,
        record_name=record_name,
        signal=signal.astype(float),
        fs=fs,
        samples=samples,
        metadata=metadata,
    )


def load_csv_file(file_obj, signal_column: str, fs: float) -> ECGRecord:
    df = pd.read_csv(file_obj)
    if signal_column not in df.columns:
        raise ValueError(f"Column '{signal_column}' not found in uploaded file.")

    signal = df[signal_column].to_numpy(dtype=float)
    samples = np.arange(signal.size)
    metadata = {
        "units": "a.u.",
        "sig_name": signal_column,
        "columns": list(df.columns),
    }
    return ECGRecord(
        source_name="Uploaded CSV",
        record_name=Path(file_obj.name).stem,
        signal=signal,
        fs=float(fs),
        samples=samples,
        metadata=metadata,
    )


def signal_to_dataframe(record: ECGRecord) -> pd.DataFrame:
    time_axis = record.samples / record.fs
    return pd.DataFrame(
        {
            "sample": record.samples,
            "time_s": time_axis,
            "ecg": record.signal,
        }
    )


def infer_csv_columns(file_obj) -> Iterable[str]:
    df = pd.read_csv(file_obj, nrows=3)
    return df.columns.tolist()
