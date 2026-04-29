"""Tests for stochastic oscillator calculations."""

import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.stochastic import calc_stochastic, detect_signals


def _make_df(closes, highs=None, lows=None, n=30):
    """Build a minimal OHLC dataframe from a list of close prices."""
    if closes is None:
        np.random.seed(0)
        closes = np.cumsum(np.random.randn(n)) + 100
    if highs is None:
        highs = [c + 1 for c in closes]
    if lows is None:
        lows = [c - 1 for c in closes]
    return pd.DataFrame({
        "Date": pd.date_range("2025-01-01", periods=len(closes)),
        "Open": closes,
        "High": highs,
        "Low": lows,
        "Close": closes,
    })


def test_stochastic_columns_exist():
    df = _make_df(None, n=30)
    result = calc_stochastic(df, k_period=5, d_period=3, smooth=3)
    assert "%K" in result.columns
    assert "%D" in result.columns


def test_stochastic_range():
    df = _make_df(None, n=60)
    result = calc_stochastic(df, k_period=14, d_period=3, smooth=3)
    valid_k = result["%K"].dropna()
    assert (valid_k >= 0).all() and (valid_k <= 100).all(), "%K out of [0,100]"


def test_stochastic_known_value():
    # When close equals the high of the range, %K raw should be 100
    closes = [10] * 14 + [20]  # last close = period high
    highs = [10] * 14 + [20]
    lows = [10] * 14 + [10]
    df = _make_df(closes, highs, lows)
    result = calc_stochastic(df, k_period=14, d_period=3, smooth=1)
    assert result["%K"].iloc[-1] == 100.0


def test_detect_no_false_signals_in_midrange():
    # Flat data in the 40-60 range should produce no signals
    closes = [50.0] * 40
    df = _make_df(closes, [51.0] * 40, [49.0] * 40)
    result = calc_stochastic(df, k_period=5, d_period=3, smooth=3)
    signals = detect_signals(result)
    assert len(signals) == 0


def test_signal_types():
    df = _make_df(None, n=100)
    result = calc_stochastic(df, k_period=14, d_period=3, smooth=3)
    signals = detect_signals(result)
    for s in signals:
        assert s["type"] in ("BUY", "SELL")
        assert "date" in s and "close" in s


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    for t in tests:
        try:
            t()
            print(f"  ✓ {t.__name__}")
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\nRan {len(tests)} tests.")
