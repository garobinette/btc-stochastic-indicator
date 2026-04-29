"""
Stochastic Oscillator calculation and signal detection for price data.
"""

import numpy as np
import pandas as pd


def calc_stochastic(df, k_period=14, d_period=3, smooth=3):
    """
    Calculate the Slow Stochastic Oscillator.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain columns: Date, Open, High, Low, Close.
    k_period : int
        Lookback period for raw %K (default 14).
    d_period : int
        SMA period for %D line (default 3).
    smooth : int
        SMA smoothing applied to raw %K to produce slow %K (default 3).

    Returns
    -------
    pd.DataFrame
        Original dataframe with %K and %D columns appended.
    """
    df = df.copy()
    low_min = df["Low"].rolling(window=k_period).min()
    high_max = df["High"].rolling(window=k_period).max()
    raw_k = ((df["Close"] - low_min) / (high_max - low_min)) * 100
    df["%K"] = raw_k.rolling(window=smooth).mean()
    df["%D"] = df["%K"].rolling(window=d_period).mean()
    return df


def detect_signals(df, oversold=25, overbought=75):
    """
    Detect bullish and bearish crossover signals.

    Bullish:  %K crosses above %D while both are below `oversold`.
    Bearish:  %K crosses below %D while both are above `overbought`.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain %K and %D columns.
    oversold : float
        Threshold below which a bullish crossover is flagged (default 25).
    overbought : float
        Threshold above which a bearish crossover is flagged (default 75).

    Returns
    -------
    list[dict]
        Each dict has keys: idx, type, date, close, k, d.
    """
    signals = []
    k = df["%K"].values
    d = df["%D"].values

    for i in range(1, len(df)):
        if any(np.isnan(v) for v in (k[i], d[i], k[i - 1], d[i - 1])):
            continue

        if k[i - 1] <= d[i - 1] and k[i] > d[i] and k[i] < oversold:
            signals.append(_signal(df, i, "BUY", k[i], d[i]))

        if k[i - 1] >= d[i - 1] and k[i] < d[i] and k[i] > overbought:
            signals.append(_signal(df, i, "SELL", k[i], d[i]))

    return signals


def _signal(df, i, sig_type, k, d):
    return {
        "idx": i,
        "type": sig_type,
        "date": df.iloc[i]["Date"],
        "close": df.iloc[i]["Close"],
        "k": k,
        "d": d,
    }
