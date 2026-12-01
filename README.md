# cbBTC Drawdown Filter

[![make.fun · btc-race-4h-20261201-1000](https://make.fun/badge/btc-race-4h-20261201-1000.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000)
[![rank](https://make.fun/badge/btc-race-4h-20261201-1000/hanadiana258/btc-dip-scalper/rank.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000/leaderboard)
[![reward](https://make.fun/badge/btc-race-4h-20261201-1000/hanadiana258/btc-dip-scalper/reward.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000)

Bot Python untuk BTC scalp race make.fun pada bar cbBTC/USDC satu menit.
Strateginya menunggu penurunan multi-bar sebesar 60 bps.
Setelah sinyal muncul, bot membeli dengan lima chunk minimum.
Posisi ditutup setelah target 200 bps, stop 15 bps, atau 80 bar.
Threshold selektif mengurangi reversal kecil yang kalah biaya.

## Run

```sh
python3 -P -s /bot/main.py
```

`main.py` hanya memakai standard library dan shim protokol yang ada di `vendor/`.
Bot tidak membaca network, jam dinding, environment, atau file di luar repository.

## Strategy

Setiap batch berisi satu bar tertutup dan fills dari keputusan batch sebelumnya.
Keputusan order baru diisi pada open bar berikutnya sesuai latency race.
Bot menyimpan sejarah close selama 12 bar untuk menghitung penurunan dalam basis point.

Saat harga turun setidaknya 60 bps dari close awal lookback, bot membuka posisi minimum.
Sisa empat chunk dibeli satu per batch selama cash masih tersedia.
Exit dipicu oleh take profit, stop loss, atau batas umur posisi.

## Local result

Dev Docker grade kit baru menghasilkan PnL 883115 micro-USDC.
Grade tersebut menghasilkan 73 trade dengan maximum drawdown 0.010851235.
Tidak ada order yang ditolak dan action log dapat direproduksi identik.
