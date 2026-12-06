#!/usr/bin/env python3
"""Generate small SYNTHETIC sample data for the autoresearch loop.

Usage:
    python generate_sample_data.py [--tickers AAA BBB CCC] [--bars 500]

    Writes data/<TICKER>.csv files with Open/High/Low/Close/Volume columns
    on business days ending 2026-12-04. The data is a seeded random walk
    with a slight upward drift and occasional volatility spikes — it has no
    real edge, so the example strategy will probably lose money on it.
    That is the honest starting point: the loop exists to find out whether
    parameter tuning can do better than the baseline, not to pretend the
    example is profitable.

    Deterministic: same seed -> same files, so every loop iteration is
    measured on identical bars. Regenerate any time with the same command.

    To use REAL data instead, drop your own CSVs (same columns) into data/
    or let example_strategy.py fall back to yfinance for tickers with no CSV.
    """

import argparse
import os

import numpy as np
import pandas as pd

DEFAULT_TICKERS = ["AAA", "BBB", "CCC"]
DEFAULT_BARS = 500
END_DATE = "2026-12-04"
SEED = 42


def generate(ticker, bars, seed):
      rng = np.random.default_rng(seed)
      # business days ending on END_DATE
      idx = pd.bdate_range(end=END_DATE, periods=bars)
      # daily returns: slight drift + noise, with a volatility regime switch
      drift = 0.0005
      vol = np.where(rng.random(bars) < 0.15, 0.035, 0.018)
      rets = rng.normal(drift, vol)
      close = 100.0 * np.exp(np.cumsum(rets))  
      # open = previous close (first open = first close / (1 + first ret))
      open_ = np.empty(bars)
      open_[0] = close[0] / (1 + rets[0])
      open_[1:] = close[:-1]
      # high/low straddle open and close with a little intraday range
      span = np.abs(close - open_) + rng.uniform(0.1, 0.9, bars)
      high = np.maximum(open_, close) + span * rng.uniform(0.1, 0.6, bars)
      low = np.minimum(open_, close) - span * rng.uniform(0.1, 0.6, bars)
      low = np.maximum(low, 0.5)  # prices stay positive
    volume = rng.integers(500_000, 2_500_000, bars)
    df = pd.DataFrame(
              {"Open": open_, "High": high, "Low": low, "Close": close,
                        "Volume": volume},
              index=idx,
    )
    df.index.name = "Date"
    return df.round(2)


def main():
      parser = argparse.ArgumentParser(description="Generate synthetic sample data.")
      parser.add_argument("--tickers", nargs="+", default=DEFAULT_TICKERS,
                          help="Ticker symbols to generate (default: AAA BBB CCC).")
      parser.add_argument("--bars", type=int, default=DEFAULT_BARS,
                          help="Business-day bars per ticker (default: 500).")
      args = parser.parse_args()

    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    for i, ticker in enumerate(args.tickers):
              df = generate(ticker, args.bars, SEED + i)
              path = os.path.join(data_dir, f"{ticker}.csv")
              df.to_csv(path)
              print(f"wrote {path}: {len(df)} bars, "
                    f"{df.index[0].date()} -> {df.index[-1].date()}")


if __name__ == "__main__":
      main()
  
