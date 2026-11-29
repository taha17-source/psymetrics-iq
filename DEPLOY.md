# PsyMetrics — Ücretsiz 7/24 Yayınlama Rehberi

Bu proje **%100 saf Python standart kütüphanesi** (`http.server` + `sqlite3`) kullanır; hiçbir harici paket kurulumu gerektirmez.

## Yöntem 1: Render.com (En Hızlı — 2 Dakika)
1. [github.com](https://github.com) üzerinde yeni bir repo aç (ör. `psymetrics-iq`).
2. `C:\Users\ASUS\Desktop\IQ-Test-Platformu` içindeki dosyaları (`server.py`, `database.py`, `scoring.py`, `tests_data.py`, `render.yaml`, `static/`) repoya yükle.
3. [render.com](https://render.com) → **New +** → **Web Service** → GitHub reponu seç.
4. **Start Command:** `python server.py` (otomatik algılanır) → **Free** planı seç → **Create Web Service**.
5. 1 dakika içinde `https://psymetrics-iq.onrender.com` adresinde tüm dünyaya açılır!

## Yöntem 2: Cloudflare Tunnel (Kendi PC'nden 30 Saniyede Test Linki)
Bilgisayarında `python server.py` çalışırken yeni bir terminalde:
```powershell
cloudflared tunnel --url http://127.0.0.1:8765
```
Anında `https://xxxx.trycloudflare.com` linki üretir.
