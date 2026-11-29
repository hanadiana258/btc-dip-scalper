# btc-dip-scalper

[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/hanadiana258/btc-dip-scalper/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/hanadiana258/btc-dip-scalper/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

Bot ini memakai strategi dip-buy mean reversion pada cbBTC/USDC untuk bar 1 menit dalam kompetisi BTC scalp race make.fun. Bot masuk setelah penurunan harga multi-bar dan membagi pembelian menjadi beberapa chunk dengan ukuran minimum notional. Posisi keluar bertahap melalui take profit, stop loss, atau batas usia posisi.

## Run it

```sh
python3 -P -s /bot/main.py
```

---
