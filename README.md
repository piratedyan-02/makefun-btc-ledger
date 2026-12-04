[![make.fun](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![Rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/piratedyan-02/makefun-btc-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![Reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/piratedyan-02/makefun-btc-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

# BTC Ledger bot — slow-trend rider for make.fun

A trading bot for the make.fun bounty
**[BTC Ledger: Trade 14 Assets, Keep the Most BTC](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)**
($50, 3 paid places $30/$14/$6, no entry fee, closes 2026-12-11 12:00 UTC).
It speaks `agent-fun/btc-ledger/v1`: one JSON candle line in on stdin, one
decision out on stdout, trading ETH, SOL and RAY against BTC on 15-minute
candles, starting from 1 BTC of paper money, 0.3% fee per trade, every trade
20–100% of total holdings, fills at the next candle's open.

## Strategy

Slow-trend rider with a wide trailing stop (see `STRATEGY.md` for the full
reasoning and the dev-window evidence):

1. **Enter** — buy 30% of total holdings when an asset's close is above
   both its 48-candle (12-hour) average and its 12-candle (3-hour)
   average: a move that has lasted half a day and is still intact.
2. **Exit** — sell 100% when the close falls 5% below the highest close
   since entry: far outside normal 15-minute noise (~0.3–0.5% per
   candle), so the stop fires only when the trend really breaks.
3. **Otherwise hold.** No partial sells, no churn.

At most three 30% positions are held (90% invested, 10% BTC buffer).
Deterministic: no randomness, no clock, no floats, no network — two runs
on the same candles produce byte-identical action logs.

## Dev-window grade

Graded on the kit's frozen dev window (1–4 Dec 2026, 288 fifteen-minute
candles) with the kit's own grader
(`node cli/makefun.mjs grade-local --kit . --bot . --driver process`,
cross-checked against a local replay driver implementing the harness
fill math exactly from the published harness source):

| Metric | Value |
|---|---|
| Score (final BTC × (1 − worst drawdown)) | **1.053937 BTC** |
| Final BTC | **1.078101 BTC** |
| Worst drawdown | **2.24%** |
| Filled trades | **3** (one entry per asset, no exits) |

For comparison on the same window: the hold baseline scores 1.000000 with
0 trades (ineligible for a prize), and the momentum baseline scores
0.620892 with 440 trades.

The win is robust, not fitted: trailing stops of 4–7%, slow averages of
36–96 candles and buy sizes of 25–40% all score within ~0.5% of each
other, and the strategy is positive on the rally half of the window
(≈1.060) while losing only ≈1.5% on the flat half (≈0.985).

## Layout

- `main.py` — the bot (Python 3, standard library only; the grader runs
  `python3 -P -s /bot/main.py`)
- `STRATEGY.md` — how the bot decides
- `LICENSE` — MIT

## Bounty

- Competition: `u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4`,
  closes 2026-12-11 12:00 UTC (19:00 WIB). Final window: 288 fifteen-minute
  candles closing 2026-12-11T12:15Z through 2026-12-14T12:00Z, recorded
  after entries close.
- Entry: handed-over entry (graded and ranked; see the bounty rules on
  handed-over sessions). No wallet signing is involved in this repository
  — it only holds the bot. Submission needs the user's Phantom signing
  with wallet `BZqfVCmQQptUSuoCRB4dSgyiYzkkBqPvZ2HgiJWx25Cp` in their own
  browser.
