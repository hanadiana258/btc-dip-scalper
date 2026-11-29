import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars


# Dip-buy mean reversion parameters.
LOOKBACK = 12
TRIG_BPS = 33
TAKE_BPS = 200
STOP_BPS = 15
HOLD = 80
CHUNKS = 5
MAX_SLIPPAGE_BPS = 100


class DipBuyStrategy:
    def __init__(self):
        self.close_history = []
        self.entry_price = None
        self.position_age = 0
        self.buys_left = 0

    @staticmethod
    def _minimum_notional(state):
        return int(state.hello["fees"]["min_notional_quote_units"])

    def _buy_order(self, state, symbol):
        minimum = self._minimum_notional(state)
        amount = min(minimum, state.cash)
        if amount < minimum:
            return None
        return {
            "side": "buy",
            "symbol": symbol,
            "notional_quote_units": amount,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }

    def _sell_order(self, state, symbol, holding):
        minimum = self._minimum_notional(state)
        position_value = state.value(symbol, holding.qty)
        if position_value <= minimum:
            quantity = holding.qty
        else:
            quantity = holding.qty * minimum // position_value
            while quantity < holding.qty and state.value(symbol, quantity) < minimum:
                quantity += 1
            if quantity >= holding.qty:
                quantity = holding.qty
        return {
            "side": "sell",
            "symbol": symbol,
            "qty": quantity,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }

    def on_batch(self, state, batch):
        bars = batch["bars"]
        if not bars:
            return []

        bar = bars[0]
        symbol = bar["symbol"]
        close = int(bar["c"])
        self.close_history.append(close)
        if len(self.close_history) > LOOKBACK + 1:
            self.close_history.pop(0)

        holding = state.positions.get(symbol)
        if holding is not None:
            self.position_age += 1
            change_bps = (close - self.entry_price) * 10_000 // self.entry_price
            should_exit = (
                change_bps >= TAKE_BPS
                or change_bps <= -STOP_BPS
                or self.position_age >= HOLD
            )
            if should_exit:
                self.buys_left = 0
                return [self._sell_order(state, symbol, holding)]

            if self.buys_left:
                order = self._buy_order(state, symbol)
                if order is not None:
                    self.buys_left -= 1
                    return [order]
            return []

        self.buys_left = 0
        if len(self.close_history) < LOOKBACK + 1:
            return []

        earlier_close = self.close_history[0]
        drop_bps = (close - earlier_close) * 10_000 // earlier_close
        if drop_bps > -TRIG_BPS:
            return []

        order = self._buy_order(state, symbol)
        if order is None:
            return []
        self.entry_price = close
        self.position_age = 0
        self.buys_left = CHUNKS - 1
        return [order]


makefun_bars.run(DipBuyStrategy().on_batch)