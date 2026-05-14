from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RESULTS_DIR = PROJECT_ROOT / "results"

PRICE_FILE = DATA_DIR / "prices.csv"

# The default data source is the public Kaggle S&P 500 five-year OHLCV file.
# End date is exclusive when a provider supports date filtering.
START_DATE = "2013-02-08"
END_DATE = "2018-02-08"
TRAIN_END_DATE = "2016-12-30"

TOP_BOTTOM_QUANTILE = 0.20
MAX_ABS_CORRELATION = 0.50
MIN_NAMES_PER_SIDE = 6
TRADING_DAYS = 252

# Liquid US large-cap universe used only by the optional Yahoo Finance fallback.
# The default Kaggle source contains a broader S&P 500-style universe.
TICKERS = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "AVGO", "TSLA",
    "COST", "JPM", "V", "MA", "NFLX", "WMT", "LLY", "ORCL",
    "HD", "PG", "XOM", "BAC", "KO", "PEP", "CSCO", "CRM",
    "MRK", "ABBV", "CVX", "MCD", "ACN", "AMD", "LIN", "ABT",
    "TMO", "DHR", "TXN", "QCOM", "IBM", "UNH", "NKE", "DIS",
    "PM", "AMAT", "INTU", "ISRG", "GS", "CAT", "RTX", "SPGI",
    "NOW", "BKNG", "HON", "LOW", "SBUX", "ADP", "GILD", "MDLZ",
    "TJX", "VRTX", "REGN", "SCHW", "BLK", "UPS", "DE", "PLD",
    "BA", "COP", "AMGN", "LMT", "ELV", "CVS", "MS", "AXP",
    "C", "MU", "ADI", "PFE", "T", "CMCSA", "NEE", "SO",
]
