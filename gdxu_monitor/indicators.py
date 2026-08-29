import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import MACD, sma_indicator

from . import config


def add_moving_averages(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["SMA_50"] = sma_indicator(df["Close"], window=config.SMA_SHORT)
    df["SMA_200"] = sma_indicator(df["Close"], window=config.SMA_LONG)
    return df


def add_rsi(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["RSI_14"] = RSIIndicator(df["Close"], window=config.RSI_PERIOD).rsi()
    return df


def add_macd(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    macd = MACD(
        df["Close"],
        window_fast=config.MACD_FAST,
        window_slow=config.MACD_SLOW,
        window_sign=config.MACD_SIGNAL,
    )
    df["MACD"] = macd.macd()
    df["MACD_signal"] = macd.macd_signal()
    df["MACD_hist"] = macd.macd_diff()
    return df


def compute_all(df: pd.DataFrame) -> pd.DataFrame:
    df = add_moving_averages(df)
    df = add_rsi(df)
    df = add_macd(df)
    return df


def _crossover_state(df: pd.DataFrame) -> str:
    """Compare the last two rows' SMA50 vs SMA200 to detect a fresh crossover."""
    if len(df) < 2:
        return "unknown"
    prev, last = df.iloc[-2], df.iloc[-1]
    if pd.isna(prev["SMA_50"]) or pd.isna(prev["SMA_200"]) or pd.isna(last["SMA_50"]) or pd.isna(last["SMA_200"]):
        return "unknown"
    was_above = prev["SMA_50"] > prev["SMA_200"]
    now_above = last["SMA_50"] > last["SMA_200"]
    if not was_above and now_above:
        return "golden_cross"
    if was_above and not now_above:
        return "death_cross"
    return "above" if now_above else "below"


def latest_snapshot(df: pd.DataFrame) -> dict:
    last = df.iloc[-1]
    prev_close = df.iloc[-2]["Close"] if len(df) >= 2 else None
    daily_change_pct = (
        ((last["Close"] - prev_close) / prev_close) * 100 if prev_close else None
    )
    return {
        "date": df.index[-1],
        "price": last["Close"],
        "volume": last["Volume"],
        "daily_change_pct": daily_change_pct,
        "sma_50": last.get("SMA_50"),
        "sma_200": last.get("SMA_200"),
        "rsi_14": last.get("RSI_14"),
        "macd": last.get("MACD"),
        "macd_signal": last.get("MACD_signal"),
        "macd_hist": last.get("MACD_hist"),
        "crossover_state": _crossover_state(df),
    }
