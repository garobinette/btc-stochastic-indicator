"""Tests for MACD calculations."""

import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.macd import calc_macd, detect_macd_signals


def _make_df(n=60):
    np.random.seed(0)
    closes = np.cumsum(np.random.randn(n)) + 100
    return pd.DataFrame({
        "Date": pd.date_range("2025-01-01", periods=n),
        "Open": closes,
        "High": closes + 1,
        "Low": closes - 1,
        "Close": closes,
    })


def test_macd_columns_exist():
    df = calc_macd(_make_df())
    assert "MACD" in df.columns
    assert "MACD_Signal" in df.columns
    assert "MACD_Hist" in df.columns


def test_histogram_equals_diff():
    df = calc_macd(_make_df())
    valid = df.dropna(subset=["MACD", "MACD_Signal", "MACD_Hist"])
    diff = (valid["MACD"] - valid["MACD_Signal"]).round(10)
    hist = valid["MACD_Hist"].round(10)
    assert np.allclose(diff, hist), "Histogram should equal MACD - Signal"


def test_macd_signal_types():
    df = calc_macd(_make_df(100))
    signals = detect_macd_signals(df)
    for s in signals:
        assert s["type"] in ("BUY", "SELL")
        assert "macd" in s and "signal" in s


def test_flat_prices_no_signals():
    df = pd.DataFrame({
        "Date": pd.date_range("2025-01-01", periods=60),
        "Open": [100.0] * 60,
        "High": [101.0] * 60,
        "Low": [99.0] * 60,
        "Close": [100.0] * 60,
    })
    df = calc_macd(df)
    signals = detect_macd_signals(df)
    assert len(signals) == 0


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    for t in tests:
        try:
            t()
            print(f"  ✓ {t.__name__}")
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\nRan {len(tests)} tests.")
