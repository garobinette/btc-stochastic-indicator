"""
Chart rendering for Bitcoin Stochastic Oscillator + MACD.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker


# ── Theme ────────────────────────────────────────────────────────────
COLORS = {
    "bg": "#0d1117",
    "panel": "#161b22",
    "text": "#c9d1d9",
    "muted": "#484f58",
    "gold": "#f0b429",
    "purple": "#8b5cf6",
    "green": "#2dd4a0",
    "red": "#f87171",
    "cyan": "#22d3ee",
    "grid": "#21262d",
}


def _plot_signals(ax, signals, y_key, size=60):
    c = COLORS
    for s in signals:
        clr = c["green"] if s["type"] == "BUY" else c["red"]
        mkr = "^" if s["type"] == "BUY" else "v"
        ax.scatter(s["date"], s[y_key], color=clr, marker=mkr,
                   s=size, zorder=5, edgecolors="white", linewidths=0.5)


def _setup_theme():
    c = COLORS
    plt.rcParams.update({
        "figure.facecolor": c["bg"],
        "axes.facecolor": c["panel"],
        "axes.edgecolor": c["grid"],
        "axes.labelcolor": c["text"],
        "text.color": c["text"],
        "xtick.color": c["muted"],
        "ytick.color": c["muted"],
        "grid.color": c["grid"],
        "grid.alpha": 0.5,
        "font.family": "monospace",
        "font.size": 9,
    })


def render_chart(df, stoch_signals, k_period, d_period, smooth, output_path,
                 macd_signals=None, macd_params=None):
    """
    Render a multi-panel chart: price + stochastic + MACD.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain Date, Close, %K, %D, and optionally MACD columns.
    stoch_signals : list[dict]
        Stochastic crossover signals.
    k_period, d_period, smooth : int
        Stochastic parameters (for labels).
    output_path : str
        File path for the saved PNG.
    macd_signals : list[dict], optional
        MACD crossover signals.
    macd_params : tuple of (fast, slow, signal), optional
        MACD parameters (for labels). Defaults to (12, 26, 9).
    """
    c = COLORS
    _setup_theme()

    has_macd = "MACD" in df.columns
    if has_macd:
        fig, (ax1, ax2, ax3) = plt.subplots(
            3, 1, figsize=(14, 10.5), height_ratios=[2.2, 1, 1],
            gridspec_kw={"hspace": 0.06},
        )
    else:
        fig, (ax1, ax2) = plt.subplots(
            2, 1, figsize=(14, 8), height_ratios=[2.2, 1],
            gridspec_kw={"hspace": 0.08},
        )
        ax3 = None

    dates = df["Date"]
    macd_params = macd_params or (12, 26, 9)
    macd_signals = macd_signals or []

    # Combine all signals for price chart markers
    all_signals = list(stoch_signals) + list(macd_signals)

    # ── Price panel ──────────────────────────────────────────────────
    ax1.fill_between(dates, df["Close"], df["Close"].min() * 0.98,
                     alpha=0.08, color=c["gold"], linewidth=0)
    ax1.plot(dates, df["Close"], color=c["gold"], linewidth=1.4, alpha=0.95)

    for s in all_signals:
        clr = c["green"] if s["type"] == "BUY" else c["red"]
        mkr = "^" if s["type"] == "BUY" else "v"
        ax1.scatter(s["date"], s["close"], color=clr, marker=mkr,
                    s=80, zorder=5, edgecolors="white", linewidths=0.5)
        ax1.axvline(s["date"], color=clr, alpha=0.1, linewidth=0.6, linestyle="--")

    ax1.set_ylabel("Price (USD)", fontsize=10, fontweight="bold")
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax1.tick_params(labelbottom=False)
    ax1.grid(True, alpha=0.3)
    ax1.set_xlim(dates.iloc[0], dates.iloc[-1])

    latest = df.iloc[-1]
    prev = df.iloc[-2]
    pct = (latest["Close"] - prev["Close"]) / prev["Close"] * 100
    chg_clr = c["green"] if pct >= 0 else c["red"]
    ax1.text(0.005, 0.97, "BTC / USD", transform=ax1.transAxes,
             fontsize=16, fontweight="bold", color="white", va="top")
    ax1.text(0.005, 0.82, f"${latest['Close']:,.2f}  ", transform=ax1.transAxes,
             fontsize=12, color="white", va="top")
    ax1.text(0.14, 0.82, f"{'+' if pct >= 0 else ''}{pct:.2f}%",
             transform=ax1.transAxes, fontsize=10, color=chg_clr, va="top")

    # Status badges
    badges = []
    if not np.isnan(latest["%K"]):
        zone = "OVERBOUGHT" if latest["%K"] > 80 else "OVERSOLD" if latest["%K"] < 20 else "NEUTRAL"
        zc = c["red"] if latest["%K"] > 80 else c["green"] if latest["%K"] < 20 else c["muted"]
        badges.append((f"Stoch: {latest['%K']:.1f} | {zone}", zc))
    if has_macd and not np.isnan(latest["MACD_Hist"]):
        trend = "BULLISH" if latest["MACD_Hist"] > 0 else "BEARISH"
        tc = c["green"] if latest["MACD_Hist"] > 0 else c["red"]
        badges.append((f"MACD: {trend}", tc))

    for i, (text, color) in enumerate(badges):
        ax1.text(0.995, 0.97 - i * 0.12, text,
                 transform=ax1.transAxes, fontsize=9, color=color, va="top", ha="right",
                 bbox=dict(boxstyle="round,pad=0.4", facecolor=c["bg"], edgecolor=color, alpha=0.7))

    # ── Stochastic panel ─────────────────────────────────────────────
    ax2.plot(dates, df["%K"], color=c["gold"], linewidth=1.4,
             label=f"%K ({k_period},{smooth})")
    ax2.plot(dates, df["%D"], color=c["purple"], linewidth=1.4,
             linestyle="--", label=f"%D ({d_period})", alpha=0.85)

    ax2.axhspan(80, 100, alpha=0.06, color=c["red"], linewidth=0)
    ax2.axhspan(0, 20, alpha=0.06, color=c["green"], linewidth=0)
    ax2.axhline(80, color=c["red"], linewidth=0.7, linestyle="--", alpha=0.5)
    ax2.axhline(20, color=c["green"], linewidth=0.7, linestyle="--", alpha=0.5)
    ax2.axhline(50, color=c["muted"], linewidth=0.5, linestyle=":", alpha=0.4)

    _plot_signals(ax2, stoch_signals, "k")

    ax2.set_ylabel("Stochastic", fontsize=10, fontweight="bold")
    ax2.set_ylim(-5, 105)
    ax2.set_yticks([0, 20, 50, 80, 100])
    ax2.grid(True, alpha=0.3)
    ax2.set_xlim(dates.iloc[0], dates.iloc[-1])
    ax2.text(dates.iloc[2], 85, "OVERBOUGHT", fontsize=7, color=c["red"], alpha=0.6)
    ax2.text(dates.iloc[2], 8, "OVERSOLD", fontsize=7, color=c["green"], alpha=0.6)
    ax2.legend(loc="upper right", fontsize=8, framealpha=0.3,
               edgecolor=c["grid"], facecolor=c["panel"])

    if has_macd:
        ax2.tick_params(labelbottom=False)
    else:
        ax2.xaxis.set_major_locator(mdates.MonthLocator())
        ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha="right")

    # ── MACD panel ───────────────────────────────────────────────────
    if has_macd and ax3 is not None:
        fast, slow, sig_p = macd_params

        ax3.plot(dates, df["MACD"], color=c["cyan"], linewidth=1.4,
                 label=f"MACD ({fast},{slow})")
        ax3.plot(dates, df["MACD_Signal"], color=c["purple"], linewidth=1.4,
                 linestyle="--", label=f"Signal ({sig_p})", alpha=0.85)

        hist = df["MACD_Hist"].values
        pos_mask = hist >= 0
        neg_mask = hist < 0
        ax3.bar(dates[pos_mask], hist[pos_mask], color=c["green"], alpha=0.4, width=1.0)
        ax3.bar(dates[neg_mask], hist[neg_mask], color=c["red"], alpha=0.4, width=1.0)

        ax3.axhline(0, color=c["muted"], linewidth=0.6, alpha=0.5)

        for s in macd_signals:
            clr = c["green"] if s["type"] == "BUY" else c["red"]
            mkr = "^" if s["type"] == "BUY" else "v"
            ax3.scatter(s["date"], s["macd"], color=clr, marker=mkr,
                        s=60, zorder=5, edgecolors="white", linewidths=0.5)

        ax3.set_ylabel("MACD", fontsize=10, fontweight="bold")
        ax3.grid(True, alpha=0.3)
        ax3.set_xlim(dates.iloc[0], dates.iloc[-1])
        ax3.legend(loc="upper right", fontsize=8, framealpha=0.3,
                   edgecolor=c["grid"], facecolor=c["panel"])

        ax3.xaxis.set_major_locator(mdates.MonthLocator())
        ax3.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
        plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha="right")

    # ── Footer ───────────────────────────────────────────────────────
    total_signals = len(stoch_signals) + len(macd_signals)
    footer = (
        f"Stochastic ({k_period}, {d_period}, {smooth})"
        f"  +  MACD ({macd_params[0]}, {macd_params[1]}, {macd_params[2]})"
        f"  ·  {total_signals} total signals"
        f"  ·  {dates.iloc[0].strftime('%b %d, %Y')} – {dates.iloc[-1].strftime('%b %d, %Y')}"
    ) if has_macd else (
        f"Stochastic ({k_period}, {d_period}, {smooth})"
        f"  ·  {len(stoch_signals)} signals"
        f"  ·  {dates.iloc[0].strftime('%b %d, %Y')} – {dates.iloc[-1].strftime('%b %d, %Y')}"
    )
    fig.text(0.5, 0.01, footer, ha="center", fontsize=8, color=c["muted"])

    plt.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(output_path, dpi=180, bbox_inches="tight",
                facecolor=c["bg"], edgecolor="none")
    plt.close(fig)
