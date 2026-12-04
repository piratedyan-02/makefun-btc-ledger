# BTC Ledger bot: slow-trend rider with a wide trailing stop.
#
# Idea: the score is final BTC times (1 - worst drawdown), so the bot wants to
# ride sustained moves of ETH/SOL/RAY against BTC while refusing to churn.
# Fifteen-minute candles are noisy (a single candle moves ~0.3-0.5%), so the
# bot only enters when the price is above both a 12-hour and a 3-hour average
# -- a move that has lasted long enough to be a trend rather than one candle's
# noise -- and only exits on a 5% fall from the peak close since entry, which
# is far outside normal 15-minute noise and fires only when the trend really
# breaks. Between those two events it does nothing, so fees stay tiny.
#
# The protocol (agent-fun/btc-ledger/v1): one JSON object per line in, one
# decision out, prices as integer strings in pBTC per whole unit:
#   in:  {"asset":"ETH","t":<close ms>,"open":"...","high":"...","low":"...","close":"...","volume":"0"}
#   out: {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}  (N whole, 20..100)
# Lines come one asset at a time in the order ETH, SOL, RAY per 15-minute step.
# An order fills at the asset's next candle open, so the bot tracks what it
# decided last line and treats the position as changed once the asset's next
# line arrives exactly one step later (a later line means the order never
# filled and nothing changed).
#
# Deterministic by construction: no randomness, no clock, no floats anywhere
# (all prices and averages are Python integers), no dict-order dependence
# (per-asset state lives in fixed slots), no output on stderr. The same input
# lines always produce the same output lines.
#
# The grader runs `python3 -P -s /bot/main.py` with this directory at /bot.
# Standard library only.

import json
import sys

STEP_MS = 15 * 60_000          # one 15-minute step, in ms
SLOW_N = 48                    # 12 hours of candles: the trend filter
FAST_N = 12                    # 3 hours of candles: the trend must be recent too
TRAIL_BP = 500                 # exit when the close falls 5% under the peak since entry
BUY_PCT = 30                   # percent of total holdings per entry (30% x 3 assets max)
HOLD = {"action": "hold"}

ASSETS = ("ETH", "SOL", "RAY")


class AssetState:
    """One asset's view: its close history, whether a position is held, the
    order decided on its last line, and the peak close since entry."""

    __slots__ = ("closes", "held", "pending", "peak")

    def __init__(self):
        self.closes = []       # closes, oldest first, as ints
        self.held = False
        self.pending = None    # None or (side, t) of the order decided last line
        self.peak = 0          # highest close seen while holding

    def resolve_pending(self, t):
        """The order decided on the previous line filled at this candle's open
        only when this line is exactly one step later; otherwise it never
        filled (no candle at the next step) and nothing changed."""
        pending = self.pending
        self.pending = None
        if pending is not None and t == pending[1] + STEP_MS:
            self.held = pending[0] == "buy"

    def average(self, n):
        """Integer mean of the last n closes, or None while fewer exist."""
        closes = self.closes
        if len(closes) < n:
            return None
        return sum(closes[-n:]) // n


def decide(state, asset, t, close):
    """The decision for one candle line."""
    state.resolve_pending(t)
    state.closes.append(close)
    if state.held and close > state.peak:
        state.peak = close
    slow = state.average(SLOW_N)
    fast = state.average(FAST_N)
    if slow is None or fast is None:
        return HOLD
    if not state.held and close > slow and close > fast:
        # Price above both averages: a trend that has lasted 12 hours and is
        # still above its 3-hour average. Enter with 30% of total holdings.
        state.pending = ("buy", t)
        state.peak = close
        return {"action": "buy", "pct": BUY_PCT}
    if state.held and close * 10000 < state.peak * (10000 - TRAIL_BP):
        # The close fell 5% under the peak since entry: the trend broke.
        # Sell the whole position.
        state.pending = ("sell", t)
        return {"action": "sell", "pct": 100}
    return HOLD


def main():
    """Answer every line on stdin with one decision line on stdout, flushed at
    once, until end of input. A line that cannot be read is answered hold, so
    the bot stays in lockstep whatever comes."""
    states = {a: AssetState() for a in ASSETS}
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        answer = HOLD
        try:
            c = json.loads(line)
        except (ValueError, RecursionError):
            c = None
        if isinstance(c, dict):
            asset = c.get("asset")
            t = c.get("t")
            close = c.get("close")
            if (
                isinstance(asset, str)
                and asset in states
                and type(t) is int
                and isinstance(close, str)
                and close.isascii()
                and close.isdigit()
                and len(close) <= 20
            ):
                answer = decide(states[asset], asset, t, int(close))
        out.write(json.dumps(answer, separators=(",", ":")) + "\n")
        out.flush()


main()
