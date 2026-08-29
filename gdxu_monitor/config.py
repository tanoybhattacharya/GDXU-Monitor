import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

TICKER = "GDXU"

SMA_SHORT = 50
SMA_LONG = 200
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9

RSI_OVERBOUGHT = 70
RSI_OVERSOLD = 30

BUY_THRESHOLD = 1.5
SELL_THRESHOLD = -1.5

SIGNIFICANT_DAILY_MOVE_PCT = 5.0

NEWSAPI_KEY = os.environ.get("NEWSAPI_KEY")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"
EXCEL_PATH = REPORTS_DIR / "gdxu_monitor.xlsx"

DEFAULT_HISTORY_PERIOD = "2y"
