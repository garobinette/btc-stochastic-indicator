"""
MACD (Moving Average Convergence Divergence) calculation and signal detection.
"""

import numpy as np
import pandas as pd


def calc_macd(df, fast=12, slow=26, signal=9):
    """
    Calculate MACD line, signal line, and histogram.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain a Close column.
    fast : int
        Fast EMA period (default 12).
    slow : int
        Slow EMA period (default 26).
    signal : int
        Signal line EMA period (default 9).

    Returns
    -------
    pd.DataFrame
        Original dataframe with MACD, MACD_Signal, and MACD_Hist columns.
    """
    df = df.copy()
    ema_fast = df["Close"].ewm(span=fast, adjust=False).mean()
    ema_slow = df["Close"].ewm(span=slow, adjust=False).mean()
    df["MACD"] = ema_fast - ema_slow
    df["MACD_Signal"] = df["MACD"].ewm(span=signal, adjust=False).mean()
    df["MACD_Hist"] = df["MACD"] - df["MACD_Signal"]
    return df


def detect_macd_signals(df):
    """
    Detect MACD crossover signals.

    Bullish:  MACD crosses above the signal line.
    Bearish:  MACD crosses below the signal line.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain MACD and MACD_Signal columns.

    Returns
    -------
    list[dict]
        Each dict has keys: idx, type, date, close, macd, signal.
    """
    signals = []
    macd = df["MACD"].values
    sig = df["MACD_Signal"].values

    for i in range(1, len(df)):
        if any(np.isnan(v) for v in (macd[i], sig[i], macd[i - 1], sig[i - 1])):
            continue

        if macd[i - 1] <= sig[i - 1] and macd[i] > sig[i]:
            signals.append({
                "idx": i, "type": "BUY",
                "date": df.iloc[i]["Date"],
                "close": df.iloc[i]["Close"],
                "macd": macd[i], "signal": sig[i],
            })

        if macd[i - 1] >= sig[i - 1] and macd[i] < sig[i]:
            signals.append({
                "idx": i, "type": "SELL",
                "date": df.iloc[i]["Date"],
                "close": df.iloc[i]["Close"],
                "macd": macd[i], "signal": sig[i],
            })

    return signals
