#!/usr/bin/env python3
"""
Bitcoin Stochastic Oscillator + MACD — CLI entry point.

Usage:
    python main.py <excel_file> [options]

Examples:
    python main.py data/sample/btc_daily_prices.xlsx
    python main.py data/sample/btc_daily_prices.xlsx -k 21 -d 5 -s 5
    python main.py data/sample/btc_daily_prices.xlsx --macd-fast 8 --macd-slow 21
"""

import argparse
import pandas as pd
from pathlib import Path
from src import calc_stochastic, detect_signals, render_chart, load_price_data
from src.macd import calc_macd, detect_macd_signals


def find_confluence(stoch_signals, macd_signals, window_days=3):
    """
    Find confluence signals where both indicators agree within a time window.

    Returns a list of dicts with keys: type, stoch_date, macd_date, close,
    stoch_k, stoch_d, macd_value, macd_signal_value.
    """
    confluence = []
    for ss in stoch_signals:
        for ms in macd_signals:
            if ss["type"] == ms["type"]:
                diff = abs((ss["date"] - ms["date"]).days)
                if diff <= window_days:
                    confluence.append({
                        "type": ss["type"],
                        "stoch_date": ss["date"],
                        "macd_date": ms["date"],
                        "close": ss["close"],
                        "stoch_k": round(ss["k"], 2),
                        "stoch_d": round(ss["d"], 2),
                        "macd_value": round(ms["macd"], 2),
                        "macd_signal_value": round(ms["signal"], 2),
                    })
    return confluence


def print_signals(stoch_signals, macd_signals):
    print(f"\n{'═' * 74}")
    print(f"  STOCHASTIC SIGNALS")
    print(f"{'─' * 74}")
    if stoch_signals:
        print(f"  {'DATE':<14} {'SIGNAL':<8} {'CLOSE':>12} {'%K':>8} {'%D':>8}")
        print(f"  {'─' * 62}")
        for s in stoch_signals:
            icon = "▲" if s["type"] == "BUY" else "▼"
            date_str = s["date"].strftime("%Y-%m-%d") if hasattr(s["date"], "strftime") else str(s["date"])
            print(f"  {date_str:<14} {icon} {s['type']:<5} ${s['close']:>10,.2f} {s['k']:>7.1f} {s['d']:>7.1f}")
        buys = sum(1 for s in stoch_signals if s["type"] == "BUY")
        print(f"  {'─' * 62}")
        print(f"  Total: {buys} buy, {len(stoch_signals) - buys} sell")
    else:
        print("  No stochastic crossover signals detected.")

    print(f"\n{'═' * 74}")
    print(f"  MACD SIGNALS")
    print(f"{'─' * 74}")
    if macd_signals:
        print(f"  {'DATE':<14} {'SIGNAL':<8} {'CLOSE':>12} {'MACD':>10} {'SIG':>10}")
        print(f"  {'─' * 62}")
        for s in macd_signals:
            icon = "▲" if s["type"] == "BUY" else "▼"
            date_str = s["date"].strftime("%Y-%m-%d") if hasattr(s["date"], "strftime") else str(s["date"])
            print(f"  {date_str:<14} {icon} {s['type']:<5} ${s['close']:>10,.2f} {s['macd']:>9.2f} {s['signal']:>9.2f}")
        buys = sum(1 for s in macd_signals if s["type"] == "BUY")
        print(f"  {'─' * 62}")
        print(f"  Total: {buys} buy, {len(macd_signals) - buys} sell")
    else:
        print("  No MACD crossover signals detected.")

    confluence = find_confluence(stoch_signals, macd_signals)
    if confluence:
        print(f"\n{'═' * 74}")
        print(f"  CONFLUENCE SIGNALS (Stochastic + MACD agree within 3 days)")
        print(f"{'─' * 74}")
        for c in confluence:
            icon = "▲" if c["type"] == "BUY" else "▼"
            s_date = c["stoch_date"].strftime("%Y-%m-%d")
            m_date = c["macd_date"].strftime("%Y-%m-%d")
            print(f"  {icon} {c['type']:<5}  Stoch: {s_date}  |  MACD: {m_date}  |  ~${c['close']:,.0f}")
        print(f"  {'─' * 62}")
        print(f"  {len(confluence)} confluence signal(s) — these carry the most weight")

    print(f"{'═' * 74}\n")

    return confluence


def main():
    parser = argparse.ArgumentParser(description="Bitcoin Stochastic Oscillator + MACD")
    parser.add_argument("file", help="Path to Excel file with OHLC data")
    parser.add_argument("-k", "--k-period", type=int, default=14, help="Stochastic %%K period (default: 14)")
    parser.add_argument("-d", "--d-period", type=int, default=3, help="Stochastic %%D period (default: 3)")
    parser.add_argument("-s", "--smooth", type=int, default=3, help="Stochastic smoothing (default: 3)")
    parser.add_argument("--macd-fast", type=int, default=12, help="MACD fast EMA period (default: 12)")
    parser.add_argument("--macd-slow", type=int, default=26, help="MACD slow EMA period (default: 26)")
    parser.add_argument("--macd-signal", type=int, default=9, help="MACD signal line period (default: 9)")
    parser.add_argument("-o", "--output-dir", default="output", help="Output directory (default: output)")
    args = parser.parse_args()

    # Load
    print(f"Reading: {args.file}")
    df = load_price_data(args.file)
    print(f"Loaded {len(df)} records: {df['Date'].iloc[0].date()} → {df['Date'].iloc[-1].date()}")

    # Calculate indicators
    df = calc_stochastic(df, args.k_period, args.d_period, args.smooth)
    df = calc_macd(df, args.macd_fast, args.macd_slow, args.macd_signal)
    stoch_signals = detect_signals(df)
    macd_signals = detect_macd_signals(df)

    confluence = print_signals(stoch_signals, macd_signals)

    # Output
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(args.file).stem
    macd_params = (args.macd_fast, args.macd_slow, args.macd_signal)

    # Chart
    chart_path = out_dir / f"{stem}_analysis.png"
    render_chart(df, stoch_signals, args.k_period, args.d_period, args.smooth,
                 str(chart_path), macd_signals=macd_signals, macd_params=macd_params)
    print(f"✓ Chart saved: {chart_path}")

    # Results spreadsheet (multi-sheet)
    xlsx_path = out_dir / f"{stem}_analysis_results.xlsx"

    # Sheet 1: Full price data with indicators
    export = df[["Date", "Open", "High", "Low", "Close", "%K", "%D",
                 "MACD", "MACD_Signal", "MACD_Hist"]].copy()
    for col in ["%K", "%D", "MACD", "MACD_Signal", "MACD_Hist"]:
        export[col] = export[col].round(2)

    # Sheet 2: Stochastic signals
    stoch_df = pd.DataFrame([{
        "Date": s["date"], "Signal": s["type"], "Close": s["close"],
        "%K": round(s["k"], 2), "%D": round(s["d"], 2),
    } for s in stoch_signals]) if stoch_signals else pd.DataFrame(
        columns=["Date", "Signal", "Close", "%K", "%D"])

    # Sheet 3: MACD signals
    macd_df = pd.DataFrame([{
        "Date": s["date"], "Signal": s["type"], "Close": s["close"],
        "MACD": round(s["macd"], 2), "MACD_Signal": round(s["signal"], 2),
    } for s in macd_signals]) if macd_signals else pd.DataFrame(
        columns=["Date", "Signal", "Close", "MACD", "MACD_Signal"])

    # Sheet 4: Confluence signals
    conf_df = pd.DataFrame([{
        "Signal": c["type"],
        "Stoch_Date": c["stoch_date"],
        "MACD_Date": c["macd_date"],
        "Close": c["close"],
        "%K": c["stoch_k"],
        "%D": c["stoch_d"],
        "MACD": c["macd_value"],
        "MACD_Signal": c["macd_signal_value"],
    } for c in confluence]) if confluence else pd.DataFrame(
        columns=["Signal", "Stoch_Date", "MACD_Date", "Close", "%K", "%D", "MACD", "MACD_Signal"])

    with pd.ExcelWriter(str(xlsx_path), engine="openpyxl") as writer:
        export.to_excel(writer, sheet_name="Price Data", index=False)
        stoch_df.to_excel(writer, sheet_name="Stochastic Signals", index=False)
        macd_df.to_excel(writer, sheet_name="MACD Signals", index=False)
        conf_df.to_excel(writer, sheet_name="Confluence Signals", index=False)

    print(f"✓ Results saved: {xlsx_path} (4 sheets)")


if __name__ == "__main__":
    main()
