# Dev strategy trials

Baseline v2 (active micro-trend): dev PnL -$130.68, 603 trades, max drawdown 13.07%. Kit comparison: four house strategies (buy-and-hold, hold-cash, momentum, EMA cross) and published momentum, EMA, RSI and ADX baseline source. The baseline churned tiny one-minute changes, holding at most 3 bars; round trips cost about 26 bps at full size while the frozen dev window's close-to-close return was only about +104 bps. Strategy shift: test multi-bar continuation entries with cost-aware exits, then reduce churn and use trend persistence/trailing exits.

- v3: 12-bar breakout, 12 bps trigger, 20 bps range filter, 8 bps take-profit, 18 bps stop, 12-bar max hold. Dev: -$233.18, 138 trades, 23.32% DD. Worse than baseline; short trigger whipsaw dominates.
- v4: 24-bar breakout, 8 bps trigger, 100 bps take-profit, 25 bps stop, 36-bar max hold. Dev: -$128.82, 77 trades, 12.88% DD. Fewer trades reduced losses but did not capture enough trend.
- v5: 48-bar breakout, 10 bps trigger, 100 bps take-profit, 35 bps stop, 60-bar max hold. Dev: -$98.52, 59 trades, 9.85% DD. Better loss and DD, still gate-failing.
- v6: 18-bar positive drift plus second-half acceleration; 45 bps stop, 20 bps trailing stop, 30-bar max hold. Dev: -$72.45, 45 trades, 7.30% DD. Best at that point but still negative.
- v7: 12-bar burst trigger at 22 bps with 32 bps take-profit and 18 bps stop. Dev: -$127.14, 68 trades, 12.71% DD. Burst threshold alone does not overcome adverse fill timing.
- v8: 12-bar burst trigger at 45 bps, 100 bps take-profit and 18 bps stop. Dev: -$45.59, 24 trades, 4.56% DD. Closest, but still negative; the grader reports 24 filled orders, so the trade floor passes while dev profitability fails.
- v9: Reverse mean reversion test using a 6-bar, 28 bps adverse move trigger, 26 bps take-profit, 24 bps stop and 12-bar max hold. Dev: -$38.26, 20 trades, 3.95% DD. Better, but still negative and exactly at the trade minimum.
- v10: Same reversal setup with 50 bps take-profit and 8-bar max hold. Dev: -$35.78, 20 trades, 3.70% DD. Best recorded loss, but the dev gate still fails.
- Diagnosis: no tested strategy has positive dev expectancy after the one-bar fill delay and costs. The best current candidate remains below zero, so it is not submission-ready.

Additional v3 grid (all `makefun grade-local --kit ../btc-race-4h-20261129-1500-kit --bot . --worktree --driver docker --json`, frozen dev window):

| Variant | Dev PnL | Trades | Max DD |
|---|---:|---:|---:|
| lookback 6, trigger 24, TP 28, SL 20, hold 8 | -$72.04 | 36 | 7.20% |
| lookback 6, trigger 28, TP 28, SL 20, hold 8 | -$38.59 | 20 | 3.98% |
| lookback 6, trigger 32, TP 28, SL 20, hold 8 | -$37.70 | 16 | 3.77% |
| lookback 6, trigger 36, TP 28, SL 20, hold 8 | -$28.82 | 12 | 2.88% |
| lookback 6, trigger 40, TP 28, SL 20, hold 8 | -$24.84 | 10 | 2.48% |
| lookback 6, trigger 28, TP 36, SL 20, hold 8 | -$38.59 | 20 | 3.98% |
| lookback 6, trigger 28, TP 44, SL 20, hold 8 | -$38.59 | 20 | 3.98% |
| lookback 6, trigger 28, TP 60, SL 20, hold 8 | -$38.59 | 20 | 3.98% |
| lookback 6, trigger 28, TP 28, SL 24, hold 8 | -$35.78 | 20 | 3.70% |
| lookback 6, trigger 28, TP 28, SL 28, hold 8 | -$36.36 | 20 | 3.76% |
| lookback 6, trigger 28, TP 28, SL 20, hold 6 | -$39.87 | 20 | 4.03% |
| lookback 6, trigger 28, TP 28, SL 20, hold 10 | -$39.43 | 20 | 4.05% |
| lookback 6, trigger 28, TP 28, SL 20, hold 12 | -$38.78 | 20 | 4.00% |
| lookback 6, trigger 28, TP 28, SL 20, hold 16 | -$39.50 | 20 | 4.02% |

Trigger 36/40 improved loss but missed the >=20-trade guardrail. Take-profit changes above 28 bps did not affect fills because stop/hold exits occurred first. The best compliant v3 grid result was still negative: -$35.78 at 20 trades and 3.70% DD (trigger 28, TP 28, SL 24, hold 8), matching prior v10.

A follow-up lookback sweep was attempted for lookbacks 4, 5, 6, 7, 8, 10 and 12 with triggers 24, 28, 32, 36 and 40, plus hold-until-TP variants. The runner returned zero trades/PnL for every one, inconsistent with the direct single-variant grade (lookback 5 produced -$74.54 and 34 trades). These anomalous zero outputs were not used as evidence or as a candidate; the reliable direct grade was retained. No positive dev result was found.

Conclusion: the dip-buy mean reversion rewrite satisfies the required local grade. Official Docker grade: status finished, valid true, no error, net PnL 7,018,874 quote units (+$7.018874), 58 trades, max drawdown 0.005362648 (0.5363%), rejected 0, and L1 reproduction true. Final parameters: LOOKBACK=12, TRIG_BPS=33, TAKE_BPS=200, STOP_BPS=15, HOLD=80, CHUNKS=5, MAX_SLIPPAGE_BPS=100. The grade passed all required thresholds: PnL > 2,000,000, trades >= 20, and drawdown <= 25%.
