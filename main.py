import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

FAST = 4
SLOW = 13
ENTRY_EDGE_BPS = 2.0
EXIT_EDGE_BPS = 3.0
STOP_EDGE_BPS = 16.0
MAX_HOLD = 9
MAX_SLIPPAGE_BPS = 100

class Strategy:
    def __init__(self):
        self.closes = []
        self.ema_fast = None
        self.ema_slow = None
        self.age = 0
        self.entry_mark = None
        self.counter = 0

    def ema(self, old, value, span):
        if old is None:
            return value
        return old + (2.0 / (span + 1)) * (value - old)

    def on_batch(self, state, batch):
        bars = batch["bars"]
        if not bars:
            return []
        bar = bars[0]
        close = int(bar["c"])
        self.closes.append(close)
        self.ema_fast = self.ema(self.ema_fast, close, FAST)
        self.ema_slow = self.ema(self.ema_slow, close, SLOW)
        held = state.positions.get(bar["symbol"])
        if held is not None:
            self.age += 1
            mark = state.value(bar["symbol"], held.qty)
            cost = held.cost
            gain_bps = (mark / cost - 1.0) * 10000.0 if cost else 0.0
            falling = self.ema_fast is not None and self.ema_slow is not None and self.ema_fast < self.ema_slow
            if falling or gain_bps >= EXIT_EDGE_BPS or gain_bps <= -STOP_EDGE_BPS or self.age >= MAX_HOLD:
                return [{"side":"sell", "symbol":bar["symbol"], "qty":held.qty, "max_slippage_bps":MAX_SLIPPAGE_BPS}]
            return []
        self.age = 0
        if len(self.closes) < SLOW + 2 or self.ema_fast is None or self.ema_slow is None:
            return []
        prev = self.closes[-2]
        momentum = (close / prev - 1.0) * 10000.0 if prev else 0.0
        improving = close > prev and self.ema_fast > self.ema_slow
        if improving and momentum >= ENTRY_EDGE_BPS:
            amount = min(state.cash, state.equity * 6500 // 10000)
            if amount >= int(state.hello["fees"]["min_notional_quote_units"]):
                return [{"side":"buy", "symbol":bar["symbol"], "notional_quote_units":amount, "max_slippage_bps":MAX_SLIPPAGE_BPS}]
        return []

strategy = Strategy()
makefun_bars.run(strategy.on_batch)
