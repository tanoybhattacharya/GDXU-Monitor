import argparse
import logging

import pandas as pd

from . import charts, config, data, indicators, news, recommend, report

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def _run_daily_core(period: str) -> tuple[dict, pd.DataFrame, dict, list[dict], str, float, list[str]]:
    df = data.fetch_history(period=period)
    df = indicators.compute_all(df)
    snapshot = indicators.latest_snapshot(df)
    info = data.fetch_info()
    articles = news.fetch_news()
    verdict, score, reasons = recommend.score_recommendation(snapshot)
    return snapshot, df, info, articles, verdict, score, reasons


def run_daily(period: str) -> None:
    snapshot, _df, info, articles, verdict, score, reasons = _run_daily_core(period)
    row = report.build_report("daily", snapshot, info, articles, verdict, score, reasons)
    report.append_to_excel(row)
    report.print_console_summary(row)


def run_weekly(period: str) -> None:
    snapshot, df, info, articles, verdict, score, reasons = _run_daily_core(period)
    row = report.build_report("weekly", snapshot, info, articles, verdict, score, reasons)
    report.append_to_excel(row)
    report.print_console_summary(row)

    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    run_date = snapshot["date"].strftime("%Y-%m-%d")
    charts.plot_price_and_ma(df, config.REPORTS_DIR / f"price_ma_{run_date}.png")
    charts.plot_rsi_macd(df, config.REPORTS_DIR / f"rsi_macd_{run_date}.png")
    print(f"Charts written to {config.REPORTS_DIR}")

    history = report.read_history()
    if not history.empty:
        history["date"] = pd.to_datetime(history["date"])
        cutoff = pd.Timestamp(row["date"]) - pd.Timedelta(days=7)
        week = history[history["date"] >= cutoff]
        if not week.empty:
            print("-" * 60)
            print("WEEKLY SUMMARY (last 7 days of recorded runs):")
            print(f"  Price range:      {week['price'].min():.2f} - {week['price'].max():.2f}")
            print(f"  Avg RSI (14):     {week['rsi_14'].mean():.2f}")
            print(f"  Verdicts seen:    {week['verdict'].value_counts().to_dict()}")
            print("=" * 60)


def run_monthly(period: str) -> None:
    snapshot, df, info, articles, verdict, score, reasons = _run_daily_core(period)
    row = report.build_report("monthly", snapshot, info, articles, verdict, score, reasons)
    report.append_to_excel(row)
    report.print_console_summary(row)

    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    run_date = snapshot["date"].strftime("%Y-%m-%d")
    charts.plot_price_and_ma(df, config.REPORTS_DIR / f"price_ma_{run_date}.png")
    charts.plot_rsi_macd(df, config.REPORTS_DIR / f"rsi_macd_{run_date}.png")
    print(f"Charts written to {config.REPORTS_DIR}")

    history = report.read_history()
    if not history.empty:
        history["date"] = pd.to_datetime(history["date"])
        cutoff = pd.Timestamp(row["date"]) - pd.Timedelta(days=30)
        month = history[history["date"] >= cutoff]
        if not month.empty:
            start_price = month.iloc[0]["price"]
            end_price = month.iloc[-1]["price"]
            mom_change = ((end_price - start_price) / start_price) * 100 if start_price else None

            print("-" * 60)
            print("MONTHLY COMPREHENSIVE REVIEW:")
            print(f"  Price range:        {month['price'].min():.2f} - {month['price'].max():.2f}")
            if mom_change is not None:
                print(f"  Month-over-month:   {mom_change:+.2f}%")
            print(f"  Avg RSI (14):       {month['rsi_14'].mean():.2f}")
            print(f"  Avg volume:         {month['volume'].mean():,.0f}")
            print(f"  EPS (latest):       {row['eps']}")
            print(f"  Dividend Yield:     {row['dividend_yield']}")
            print(f"  Total news hits:    {month['news_count'].sum()}")
            print(f"  Verdicts seen:      {month['verdict'].value_counts().to_dict()}")
            print(f"  Final recommendation: {verdict} (score={score:+.1f})")
            print("=" * 60)


MODE_HANDLERS = {
    "daily": run_daily,
    "weekly": run_weekly,
    "monthly": run_monthly,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="GDXU stock monitor")
    parser.add_argument("--mode", required=True, choices=sorted(MODE_HANDLERS), help="Monitoring run mode")
    parser.add_argument(
        "--period",
        default=config.DEFAULT_HISTORY_PERIOD,
        help="yfinance history period to fetch (default: %(default)s)",
    )
    args = parser.parse_args()

    MODE_HANDLERS[args.mode](args.period)


if __name__ == "__main__":
    main()
