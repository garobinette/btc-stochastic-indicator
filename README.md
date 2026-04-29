# Bitcoin Stochastic Oscillator + MACD

A Python tool that reads daily BTC/USD price data from an Excel file and computes two complementary technical indicators — the **Slow Stochastic Oscillator** and **MACD** — detects buy/sell crossover signals, identifies confluence between the two, and renders a publication-quality three-panel chart.

![Sample Output](docs/sample_chart.png)

## What It Does

- Computes **Slow %K** (smoothed) and **%D** (signal line) from OHLC data
- Computes **MACD line**, **signal line**, and **histogram**
- Detects **stochastic crossovers** in overbought/oversold zones
- Detects **MACD crossovers** (MACD crossing its signal line)
- Identifies **confluence signals** where both indicators agree within a 3-day window — the highest-confidence signals
- Outputs a three-panel PNG chart (price + stochastic + MACD) and a results spreadsheet

> **Disclaimer:** This is an educational/analytical tool. It does not constitute financial advice.

## Project Structure

```
btc-stochastic-indicator/
├── main.py                        # CLI entry point
├── src/
│   ├── __init__.py
│   ├── stochastic.py              # %K / %D calculation & signal detection
│   ├── macd.py                    # MACD, signal line, histogram & signals
│   ├── chart.py                   # Matplotlib chart rendering (3 panels)
│   └── loader.py                  # Excel file loading & validation
├── data/
│   └── sample/
│       └── btc_daily_prices.xlsx  # Sample dataset (365 days)
├── scripts/
│   └── generate_sample_data.py    # Generate synthetic BTC data
├── output/                        # Generated charts & results (git-ignored)
├── tests/
│   ├── test_stochastic.py         # Stochastic unit tests
│   └── test_macd.py               # MACD unit tests
├── docs/
│   └── sample_chart.png           # Screenshot for README
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/<your-username>/btc-stochastic-indicator.git
cd btc-stochastic-indicator
python -m venv .venv && source .venv/bin/activate   # macOS/Linux
# or on Windows:
# python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run with the sample data

```bash
python main.py data/sample/btc_daily_prices.xlsx
```

### 3. Run with your own data

Prepare an `.xlsx` file with these columns:

| Date       | Open     | High     | Low      | Close    | Volume |
|------------|----------|----------|----------|----------|--------|
| 2025-01-01 | 68000.00 | 68500.00 | 67200.00 | 68100.00 | 25000  |

Then run:

```bash
python main.py path/to/your_data.xlsx
```

`Volume` is optional — only `Date`, `Open`, `High`, `Low`, and `Close` are required.

You can place your file anywhere and pass the full path, or drop it in the `data/` folder for convenience.

## CLI Options

```
python main.py <file> [options]
```

### Stochastic Parameters

| Flag              | Default | Description                        |
|-------------------|---------|------------------------------------|
| `-k`, `--k-period`| 14      | %K lookback period                 |
| `-d`, `--d-period`| 3       | %D signal line SMA period          |
| `-s`, `--smooth`  | 3       | Smoothing factor applied to raw %K |

### MACD Parameters

| Flag              | Default | Description                        |
|-------------------|---------|------------------------------------|
| `--macd-fast`     | 12      | Fast EMA period                    |
| `--macd-slow`     | 26      | Slow EMA period                    |
| `--macd-signal`   | 9       | Signal line EMA period             |

### General

| Flag              | Default  | Description                       |
|-------------------|----------|-----------------------------------|
| `-o`, `--output-dir`| `output` | Directory for generated files   |

### Examples

```bash
# Default parameters — Stochastic (14, 3, 3) + MACD (12, 26, 9)
python main.py data/sample/btc_daily_prices.xlsx

# Slower stochastic with wider lookback
python main.py data/sample/btc_daily_prices.xlsx -k 21 -d 5 -s 5

# Custom MACD periods
python main.py data/sample/btc_daily_prices.xlsx --macd-fast 8 --macd-slow 21 --macd-signal 5

# Both customized with a specific output folder
python main.py data/sample/btc_daily_prices.xlsx -k 21 -s 5 --macd-fast 8 -o results/
```

## Output

Each run produces two files in the output directory:

1. **`<filename>_analysis.png`** — Three-panel chart with price, stochastic oscillator, and MACD
2. **`<filename>_analysis_results.xlsx`** — Multi-sheet workbook with four tabs:

| Sheet                | Contents                                                              |
|----------------------|-----------------------------------------------------------------------|
| **Price Data**       | Full daily OHLC data with computed %K, %D, MACD, MACD_Signal, MACD_Hist |
| **Stochastic Signals** | Every stochastic crossover — date, signal type, close, %K, %D      |
| **MACD Signals**     | Every MACD crossover — date, signal type, close, MACD, signal line   |
| **Confluence Signals** | Where both indicators agree within 3 days — stochastic date, MACD date, close, and all indicator values |

A signal summary is also printed to the terminal, including a confluence section when both indicators fire together:

```
══════════════════════════════════════════════════════════════════════════
  CONFLUENCE SIGNALS (Stochastic + MACD agree within 3 days)
──────────────────────────────────────────────────────────────────────────
  ▼ SELL   Stoch: 2025-06-22  |  MACD: 2025-06-24  |  ~$72,017
  ▼ SELL   Stoch: 2025-10-26  |  MACD: 2025-10-28  |  ~$89,304
  ──────────────────────────────────────────────────────────────
  2 confluence signal(s) — these carry the most weight
══════════════════════════════════════════════════════════════════════════
```

## Tests

```bash
python tests/test_stochastic.py
python tests/test_macd.py
```

## How the Indicators Work

### Stochastic Oscillator

The **Slow Stochastic** is computed in three steps:

1. **Raw %K** = (Close − Lowest Low) / (Highest High − Lowest Low) × 100, over the K period
2. **Slow %K** = Simple Moving Average of Raw %K, over the smoothing period
3. **%D** = Simple Moving Average of Slow %K, over the D period

Readings above **80** indicate overbought conditions; below **20** indicates oversold. Buy signals fire when %K crosses above %D in the oversold zone. Sell signals fire when %K crosses below %D in the overbought zone.

### MACD

**MACD** (Moving Average Convergence Divergence) tracks the relationship between two exponential moving averages:

1. **MACD Line** = Fast EMA − Slow EMA (default: 12-period − 26-period)
2. **Signal Line** = EMA of the MACD Line (default: 9-period)
3. **Histogram** = MACD Line − Signal Line

Buy signals fire when the MACD line crosses above the signal line. Sell signals fire when it crosses below. The histogram visualizes momentum — growing bars indicate strengthening trend, shrinking bars suggest a potential reversal.

### Confluence

When both indicators produce the same signal (buy or sell) within a 3-day window, it's called a **confluence signal**. These are the highest-confidence signals because two independent methods — one measuring overbought/oversold conditions, the other measuring trend momentum — are confirming the same move.

## License

MIT
