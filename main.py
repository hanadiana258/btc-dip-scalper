import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

STAKE_BPS = 2500
ENTRY_BPS = 1.0
TAKE_BPS = 3.0
STOP_BPS = 7.0
MAX_HOLD = 3
MAX_SLIPPAGE_BPS = 100

class MicroTrend:
    def __init__(self):
        self.prev = None
        self.prev2 = None
        self.age = 0

    def on_batch(self, state, batch):
        if not batch["bars"]:
            return []
        bar = batch["bars"][0]
        symbol = bar["symbol"]
        close = int(bar["c"])
        held = state.positions.get(symbol)
        if held is not None:
            self.age += 1
            value = state.value(symbol, held.qty)
            gain = (value / held.cost - 1.0) * 10000.0 if held.cost else 0.0
            if gain >= TAKE_BPS or gain <= -STOP_BPS or self.age >= MAX_HOLD:
                self.prev2, self.prev = self.prev, close
                return [{"side":"sell", "symbol":symbol, "qty":held.qty, "max_slippage_bps":MAX_SLIPPAGE_BPS}]
            self.prev2, self.prev = self.prev, close
            return []
        if self.prev is None:
            self.prev = close
            return []
        move = (close / self.prev - 1.0) * 10000.0 if self.prev else 0.0
        follow = self.prev2 is not None and self.prev > self.prev2
        self.prev2, self.prev = self.prev, close
        if move >= ENTRY_BPS or (follow and move > -0.5):
            amount = min(state.cash, state.equity * STAKE_BPS // 10000)
            if amount >= int(state.hello["fees"]["min_notional_quote_units"]):
                self.age = 0
                return [{"side":"buy", "symbol":symbol, "notional_quote_units":amount, "max_slippage_bps":MAX_SLIPPAGE_BPS}]
        return []

makefun_bars.run(MicroTrend().on_batch)
