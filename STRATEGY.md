# Strategy: slow-trend rider with a wide trailing stop

## The scoring pressure

Score = final BTC × (1 − worst drawdown). Two things follow:

1. Every trade costs 0.6% round-trip (0.3% in, 0.3% out), and every exit
   forced by noise hands back hard-won gains. Churn is the enemy.
2. Drawdown is measured on the equity curve at every step's closes, so
   riding a position through a deep dip costs score even if the price later
   recovers. The exit has to fire when a trend genuinely breaks, not on
   every 15-minute wiggle.

## What the dev window showed

On the practice window (1–4 Dec 2026, 288 fifteen-minute candles) ETH, SOL
and RAY each gained 7–10% against BTC while BTC itself fell ~11% in USD.
One-candle returns are mean-reverting for ETH/SOL (lag-1 autocorrelation
about −0.13/−0.16) and a single candle's standard deviation is only
~0.3–0.45%, so chasing single candles loses to fees. The durable edge in
the data is the multi-hour trend: once a price is above its 12-hour
average it tends to stay there for a while.

## The rules

Per asset (ETH, SOL, RAY), independently:

- **Enter** — buy 30% of total holdings when the close is above both the
  48-candle (12-hour) average and the 12-candle (3-hour) average. The
  48-candle filter means the move has lasted half a day; the 12-candle
  filter means it is still intact right now. No entry is made before 48
  candles of history exist.
- **Exit** — sell 100% when the close falls 5% below the highest close
  seen since entry. 5% is more than ten times a typical 15-minute move,
  so the stop only fires on a real break, not on noise.
- **Otherwise hold.** No partial sells, no re-entry timer: if the trend is
  still up after an exit, the entry rule can fire again on the next candle.

At most three positions of 30% each are held (90% invested, 10% BTC
buffer), so a buy is never rejected for insufficient BTC.

## Why this shape is robust, not fitted

The parameters are round and coarse (12h / 3h / 5% / 30%) and the dev
results barely move when they are varied: trailing stops of 4–7%, slow
averages of 36–96 candles, and buy sizes of 25–40% all score within ~0.5%
of each other, and the strategy is positive on both halves of the dev
window separately (flat first half ≈ 0.985, rally second half ≈ 1.060).
The final window is recorded after entries close and will be a different
regime; this bot is built to lose little in a flat or falling market (it
stays out while prices sit under their 12-hour average, and a 5% stop caps
any losing ride) and to capture a sustained move when one appears.

## Dev-window grade (local replay, exact integer engine)

- Final BTC: 1.0781 BTC
- Worst drawdown: 2.24%
- Score: 1.0539 BTC
- Filled trades: 3 (one entry per asset, no exits — the 5% stop never fired)

## Determinism

No randomness, no clock, no floats, no dict-order dependence: all prices
and averages are integers, per-asset state lives in fixed slots. Two runs
on the same candles produce byte-identical action logs (verified by
running the bot twice and diffing).
