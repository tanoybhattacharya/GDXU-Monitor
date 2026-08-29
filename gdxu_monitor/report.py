from datetime import datetime, timezone

import pandas as pd

from . import config


def _na_or(value, suffix="N/A - ETN"):
    if value is None:
        return suffix
    return value


def build_report(mode: str, snapshot: dict, info: dict, news: list[dict], verdict: str, score: float, reasons: list[str]) -> dict:
    dividend_yield = info.get("dividend_yield")
    if not dividend_yield:
        dividend_yield = None

    run_date = snapshot["date"]
    if getattr(run_date, "tzinfo", None) is not None:
        run_date = run_date.tz_localize(None)

    return {
        "run_timestamp": datetime.now(timezone.utc).isoformat(),
        "mode": mode,
        "date": run_date,
        "price": snapshot["price"],
        "volume": snapshot["volume"],
        "daily_change_pct": snapshot["daily_change_pct"],
        "sma_50": snapshot["sma_50"],
        "sma_200": snapshot["sma_200"],
        "rsi_14": snapshot["rsi_14"],
        "macd": snapshot["macd"],
        "macd_signal": snapshot["macd_signal"],
        "macd_hist": snapshot["macd_hist"],
        "eps": _na_or(info.get("eps")),
        "dividend_yield": _na_or(dividend_yield),
        "news_count": len(news),
        "verdict": verdict,
        "score": score,
        "reasons": "; ".join(reasons),
    }


def append_to_excel(row: dict, path=None) -> None:
    path = path or config.EXCEL_PATH
    path.parent.mkdir(parents=True, exist_ok=True)

    new_row_df = pd.DataFrame([row])

    if path.exists():
        existing = pd.read_excel(path)
        combined = pd.concat([existing, new_row_df], ignore_index=True)
    else:
        combined = new_row_df

    combined.to_excel(path, index=False)


def read_history(path=None) -> pd.DataFrame:
    path = path or config.EXCEL_PATH
    if not path.exists():
        return pd.DataFrame()
    return pd.read_excel(path)


def print_console_summary(row: dict) -> None:
    print("=" * 60)
    print(f"GDXU Monitor - {row['mode'].upper()} run @ {row['run_timestamp']}")
    print("=" * 60)
    print(f"Date:           {row['date']}")
    print(f"Price:          {row['price']:.2f}")
    if row["daily_change_pct"] is not None:
        print(f"Daily change:   {row['daily_change_pct']:.2f}%")
    print(f"Volume:         {row['volume']:,.0f}")
    print(f"SMA 50 / 200:   {row['sma_50']:.2f} / {row['sma_200']:.2f}")
    print(f"RSI (14):       {row['rsi_14']:.2f}")
    print(f"MACD / Signal:  {row['macd']:.4f} / {row['macd_signal']:.4f}")
    print(f"EPS:            {row['eps']}")
    print(f"Dividend Yield: {row['dividend_yield']}")
    print(f"News articles:  {row['news_count']}")
    print(f"Verdict:        {row['verdict']} (score={row['score']:+.1f})")
    print(f"Reasons:        {row['reasons']}")

    alerts = []
    if row["daily_change_pct"] is not None and abs(row["daily_change_pct"]) >= config.SIGNIFICANT_DAILY_MOVE_PCT:
        alerts.append(f"Significant price move: {row['daily_change_pct']:.2f}%")
    if row["rsi_14"] >= config.RSI_OVERBOUGHT:
        alerts.append(f"RSI overbought: {row['rsi_14']:.1f}")
    elif row["rsi_14"] <= config.RSI_OVERSOLD:
        alerts.append(f"RSI oversold: {row['rsi_14']:.1f}")
    if row["news_count"] > 0:
        alerts.append(f"{row['news_count']} news article(s) found")

    if alerts:
        print("-" * 60)
        print("ALERTS:")
        for alert in alerts:
            print(f"  * {alert}")
    print("=" * 60)
