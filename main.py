import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

FAST = 5
SLOW = 18
STAKE_BPS = 2200
TAKE_BPS = 10
STOP_BPS = 12
MAX_HOLD = 6
MAX_SLIPPAGE_BPS = 100

class ReversalScalper:
    def __init__(self):
        self.closes = []
        self.fast = None
        self.slow = None
        self.age = 0

    def step(self, value, span, old):
        return value if old is None else old + (2.0 / (span + 1)) * (value - old)

    def on_batch(self, state, batch):
        if not batch["bars"]:
            return []
        bar = batch["bars"][0]
        symbol = bar["symbol"]
        close = int(bar["c"])
        self.closes.append(close)
        self.fast = self.step(close, FAST, self.fast)
        self.slow = self.step(close, SLOW, self.slow)
        held = state.positions.get(symbol)
        if held is not None:
            self.age += 1
            value = state.value(symbol, held.qty)
            gain = (value / held.cost - 1.0) * 10000.0 if held.cost else 0.0
            if gain >= TAKE_BPS or gain <= -STOP_BPS or self.age >= MAX_HOLD:
                return [{"side":"sell", "symbol":symbol, "qty":held.qty, "max_slippage_bps":MAX_SLIPPAGE_BPS}]
            return []
        self.age = 0
        if len(self.closes) < SLOW + 3:
            return []
        a, b, c = self.closes[-3:]
        drop = (c / a - 1.0) * 10000.0 if a else 0.0
        uptick = c > b
        below = self.fast is not None and c < self.fast and c <= self.slow
        if drop <= -10.0 and uptick and below:
            amount = min(state.cash, state.equity * STAKE_BPS // 10000)
            if amount >= int(state.hello["fees"]["min_notional_quote_units"]):
                return [{"side":"buy", "symbol":symbol, "notional_quote_units":amount, "max_slippage_bps":MAX_SLIPPAGE_BPS}]
        return []

makefun_bars.run(ReversalScalper().on_batch)
