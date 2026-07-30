"""Price data loading.

Yahoo's batch endpoint is unreliable for .BK symbols - a single ``yf.download`` call for the
whole universe returned Redis errors for BBL, BEM, CPF, DELTA, KTB and TTB, all of which are
listed and all of which succeeded when fetched individually. So tickers are fetched one at a
time with retries, and the result is cached on disk so re-running the notebook does not repeat
a multi-minute download.

``auto_adjust=False`` keeps the raw unadjusted OHLC these strategies are built on. Newer
yfinance returns MultiIndex (Price, Ticker) columns, which break ``df.Close`` for pandas_ta,
so they are flattened.
"""

import pickle
import time
from pathlib import Path

import pandas as pd
import yfinance as yf

OHLCV_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]

DEFAULT_PERIOD = "5y"
DEFAULT_INTERVAL = "1d"

# Yahoo rate-limits a run of ~50 sequential requests, so back off exponentially rather than
# at a fixed interval - a flat 1.5s retry dropped 4 otherwise-healthy tickers.
MAX_ATTEMPTS = 4
RETRY_DELAY_SECONDS = 2.0
MIN_USABLE_ROWS = 250

CACHE_PATH = Path(__file__).resolve().parent.parent / "price_cache.pkl"


def _download_once(ticker, period, interval):
    raw = yf.download(ticker, period=period, interval=interval,
                      auto_adjust=False, progress=False)
    if raw is None or raw.empty:
        raise ValueError(f"yfinance returned no rows for {ticker!r}")

    df = pd.DataFrame(raw)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.drop(columns=["Adj Close"], errors="ignore")

    missing = [column for column in OHLCV_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"{ticker!r} is missing columns {missing}")

    df.index = pd.to_datetime(df.index)
    df.index.name = "Date"
    return df[OHLCV_COLUMNS].dropna().sort_index()


def fetch_ohlcv(ticker, period=DEFAULT_PERIOD, interval=DEFAULT_INTERVAL):
    """Download one ticker, retrying transient Yahoo failures.

    Raises ValueError if every attempt failed or the history is too short to compute a
    200-day SMA against.
    """
    last_error = None

    for attempt in range(MAX_ATTEMPTS):
        try:
            df = _download_once(ticker, period, interval)
            if len(df) >= MIN_USABLE_ROWS:
                return df
            last_error = ValueError(
                f"{ticker!r} returned only {len(df)} rows, need {MIN_USABLE_ROWS}"
            )
        except Exception as exc:  # noqa: BLE001 - retry any Yahoo-side failure
            last_error = exc

        if attempt < MAX_ATTEMPTS - 1:
            time.sleep(RETRY_DELAY_SECONDS * (2 ** attempt))

    raise ValueError(f"failed to load {ticker!r} after {MAX_ATTEMPTS} attempts: {last_error}")


def load_universe(tickers, period=DEFAULT_PERIOD, interval=DEFAULT_INTERVAL,
                  use_cache=True, cache_path=CACHE_PATH):
    """Fetch every ticker, returning ``(frames, errors)``.

    A ticker that cannot be loaded is recorded in ``errors`` and skipped rather than aborting
    the run, since a single delisting should not cost the other 49 symbols.
    """
    cached = {}
    if use_cache and Path(cache_path).exists():
        with open(cache_path, "rb") as handle:
            cached = pickle.load(handle)

    cache_key = f"{period}:{interval}"
    previously_fetched = cached.get(cache_key, {})

    # Only the requested tickers come back, even when the cache holds more.
    frames = {}
    errors = {}

    for ticker in tickers:
        if ticker in previously_fetched:
            frames[ticker] = previously_fetched[ticker]
            continue
        try:
            frames[ticker] = fetch_ohlcv(ticker, period, interval)
        except Exception as exc:  # noqa: BLE001 - report and continue to the next ticker
            errors[ticker] = str(exc)

    if use_cache:
        merged = {**cached, cache_key: {**previously_fetched, **frames}}
        with open(cache_path, "wb") as handle:
            pickle.dump(merged, handle)

    return frames, errors
