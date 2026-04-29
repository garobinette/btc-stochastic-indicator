#!/usr/bin/env python3
"""Generate sample BTC daily price data for testing."""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta


def generate(days=365, seed=42):
    np.random.seed(seed)
    price = 68000
    rows = []
    now = datetime.now()

    for i in range(days, 0, -1):
        date = now - timedelta(days=i)
        volatility = 0.025 + np.random.random() * 0.02
        drift = (np.random.random() - 0.48) * 0.008
        change = price * (drift + volatility * (np.random.random() - 0.5))
        price = max(price + change, 20000)
        rows.append({
            "Date": date.strftime("%Y-%m-%d"),
            "Open": round(price + (np.random.random() - 0.5) * price * 0.015, 2),
            "High": round(price * (1 + np.random.random() * 0.025), 2),
            "Low": round(price * (1 - np.random.random() * 0.025), 2),
            "Close": round(price, 2),
            "Volume": int(15000 + np.random.random() * 35000),
        })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = generate()
    out = "data/sample/btc_daily_prices.xlsx"
    df.to_excel(out, index=False)
    print(f"Generated {len(df)} rows → {out}")
