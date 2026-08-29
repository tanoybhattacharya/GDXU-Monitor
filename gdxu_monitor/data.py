import pandas as pd
import yfinance as yf

from . import config


def fetch_history(period: str = config.DEFAULT_HISTORY_PERIOD) -> pd.DataFrame:
    df = yf.Ticker(config.TICKER).history(period=period)
    if df.empty:
        raise RuntimeError(
            f"yfinance returned no history for {config.TICKER} (period={period}). "
            "Check network connectivity and the ticker symbol."
        )
    # Drop trailing rows for a session still in progress (no Close yet).
    df = df.dropna(subset=["Close"])
    if df.empty:
        raise RuntimeError(
            f"yfinance returned only incomplete rows for {config.TICKER} (period={period})."
        )
    return df


def fetch_info() -> dict:
    info = yf.Ticker(config.TICKER).info or {}
    return {
        "eps": info.get("epsTrailingTwelveMonths", info.get("trailingEps")),
        "dividend_yield": info.get("dividendYield"),
        "dividend_rate": info.get("dividendRate"),
        "long_name": info.get("longName"),
        "quote_type": info.get("quoteType"),
    }
