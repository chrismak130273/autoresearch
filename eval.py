#!/usr/bin/env python3
"""Fast single-run evaluator for the autoresearch loop — READ-ONLY harness.

Usage:
    python eval.py

    Runs example_strategy.py's parameters ONCE on the data in data/ (no
    stability sweep, no note writing) and prints one metric line the loop
    reads:

        metric: <in-sample total P&L in $>

        plus the supporting stats (OOS P&L, avg R, win rate, trade counts,
        drawdown). The loop optimises `metric` (in-sample total P&L, net of
        fees + slippage). A parameter set is only KEPT if the OOS total P&L
        does not go negative — the out-of-sample window is a validation gate,
        never the optimisation target.

        DO NOT MODIFY this file or example_strategy.py's logic. The only thing
        the loop may change is the parameter block at the top of
        example_strategy.py (FAST_SMA, SLOW_SMA, STOP_PCT, TARGET_PCT,
        TIME_EXIT_BARS). The data in data/ is fixed ground truth for the loop:
        regenerate it only with generate_sample_data.py, never by hand.
        """

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd

from example_strategy import (UNIVERSE, OOS_MONTHS, PAPER_CAPITAL, download,
                              run_one, trade_stats, max_drawdown, fmt)


def main():
      data = {}
      for t in UNIVERSE:
                df = download(t)
                if df is not None:
                              data[t] = df
                      if not data:
                                print("metric: 0.000000")
                                print("error: no data at all")
                                return

            ref_idx = next(iter(data.values())).index
    split_date = ref_idx.max() - pd.DateOffset(months=OOS_MONTHS)

    all_trades, equities = [], {}
    for t, df in data.items():
              pf, tr = run_one(df)
              tr = tr.copy()
              tr["Ticker"] = t
              all_trades.append(tr)
              equities[t] = pf.value()
          trades = pd.concat(all_trades, ignore_index=True)
    equity = pd.concat(equities, axis=1).ffill().sum(axis=1)

    is_tr = trades[pd.to_datetime(trades["Entry Timestamp"]) < split_date]
    oos_tr = trades[pd.to_datetime(trades["Entry Timestamp"]) >= split_date]
    st_in = trade_stats(is_tr)
    st_out = trade_stats(oos_tr)
    st_all = trade_stats(trades)
    dd_all = max_drawdown(equity)

    # THE metric the loop optimises: in-sample total P&L ($, net of fees).
    print(f"metric: {st_in['total_pnl']:.6f}")
    print(f"in_sample_pnl: {st_in['total_pnl']:.2f}")
    print(f"in_sample_avg_r: {fmt(st_in['avg_r'])}")
    print(f"in_sample_win_rate: {fmt(st_in['win_rate'], 1)}%")
    print(f"in_sample_trades: {st_in['n']}")
    print(f"oos_pnl: {st_out['total_pnl']:.2f}")
    print(f"oos_avg_r: {fmt(st_out['avg_r'])}")
    print(f"oos_win_rate: {fmt(st_out['win_rate'], 1)}%")
    print(f"oos_trades: {st_out['n']}")
    print(f"all_pnl: {st_all['total_pnl']:.2f}")
    print(f"max_drawdown: {dd_all[0]:.2f} ({dd_all[1]:.1f}%)")
    print(f"split_date: {split_date.date()}")
    print(f"data_last_bar: {ref_idx.max().date()}")


if __name__ == "__main__":
      main()
