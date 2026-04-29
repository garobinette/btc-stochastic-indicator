"""
Data loading and validation for Excel price files.
"""

import sys
import pandas as pd
from pathlib import Path

REQUIRED_COLUMNS = {"Date", "Open", "High", "Low", "Close"}


def load_price_data(filepath):
    """
    Load and validate OHLC price data from an Excel file.

    Parameters
    ----------
    filepath : str or Path
        Path to an .xlsx file with columns: Date, Open, High, Low, Close.

    Returns
    -------
    pd.DataFrame
        Sorted by Date with proper datetime types.

    Raises
    ------
    SystemExit
        If the file is missing or columns are invalid.
    """
    path = Path(filepath)
    if not path.exists():
        print(f"Error: File '{filepath}' not found.")
        sys.exit(1)

    df = pd.read_excel(filepath)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        print(f"Error: Missing columns: {missing}")
        print(f"Found columns: {list(df.columns)}")
        sys.exit(1)

    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date").reset_index(drop=True)
    return df
