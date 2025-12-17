"""Stockage raw JSON + Parquet."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq

import pandas as pd

from .config import RAW_DIR, PROCESSED_DIR

def save_raw_json(data: list[dict], name: str) -> Path:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = RAW_DIR / f"{name}_{ts}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return path


def save_parquet(df: pd.DataFrame, name: str, partition_cols: list[str] | None = None) -> Path:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = PROCESSED_DIR / name / f"run_{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)

    table = pa.Table.from_pandas(df, preserve_index=False)

    if partition_cols:
        pq.write_to_dataset(
            table,
            root_path=str(out_dir),
            partition_cols=partition_cols,
            compression="snappy",
        )
        return out_dir

    path = out_dir / f"{name}.parquet"
    pq.write_table(table, str(path), compression="snappy")
    return path

def load_parquet(filepath: str | Path) -> pd.DataFrame:
    return pd.read_parquet(filepath)
