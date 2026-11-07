"""Reading the raw CSV files."""

from pathlib import Path

import pandas as pd


class DataFileError(Exception):
    """A required input file is missing or unreadable."""


def read_csv_as_text(path: str | Path) -> pd.DataFrame:
    """Read a CSV with every column as text, so nothing is silently converted.

    Empty cells become "" (not NaN). Raises DataFileError if the file is missing.
    """
    path = Path(path)
    if not path.is_file():
        raise DataFileError(f"File not found: {path}")
    return pd.read_csv(path, dtype=str, keep_default_na=False)
