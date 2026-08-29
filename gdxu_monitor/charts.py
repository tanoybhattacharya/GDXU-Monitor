from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from . import config

sns.set_theme(style="darkgrid")


def plot_price_and_ma(df: pd.DataFrame, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df.index, df["Close"], label="Close", linewidth=1.5)
    ax.plot(df.index, df["SMA_50"], label=f"SMA {config.SMA_SHORT}", linewidth=1)
    ax.plot(df.index, df["SMA_200"], label=f"SMA {config.SMA_LONG}", linewidth=1)
    ax.set_title(f"{config.TICKER} Price and Moving Averages")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def plot_rsi_macd(df: pd.DataFrame, out_path: Path) -> None:
    fig, (ax_rsi, ax_macd) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    ax_rsi.plot(df.index, df["RSI_14"], color="tab:purple", linewidth=1.2)
    ax_rsi.axhline(config.RSI_OVERBOUGHT, color="red", linestyle="--", linewidth=1)
    ax_rsi.axhline(config.RSI_OVERSOLD, color="green", linestyle="--", linewidth=1)
    ax_rsi.set_ylabel("RSI (14)")
    ax_rsi.set_title(f"{config.TICKER} RSI and MACD")

    ax_macd.plot(df.index, df["MACD"], label="MACD", linewidth=1.2)
    ax_macd.plot(df.index, df["MACD_signal"], label="Signal", linewidth=1.2)
    ax_macd.bar(df.index, df["MACD_hist"], label="Histogram", color="gray", alpha=0.4, width=1.0)
    ax_macd.axhline(0, color="black", linewidth=0.8)
    ax_macd.set_ylabel("MACD")
    ax_macd.set_xlabel("Date")
    ax_macd.legend()

    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
