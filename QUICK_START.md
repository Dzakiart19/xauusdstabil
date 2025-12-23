# XAUUSD Signal Bot - Quick Start Guide

## ✅ BOT STATUS: FULLY OPERATIONAL & TESTED

Bot sudah running dan siap digunakan!

---

## 🚀 CARA MENGGUNAKAN

### Method 1: HTTP Admin Endpoint (Langsung Bekerja)

```bash
# Send SELL signal
curl -X POST http://localhost:8080/send \
  -H 'Content-Type: application/json' \
  -d '{
    "direction": "SELL",
    "entry": 2051.0,
    "tp": 2048.0,
    "sl": 2054.0
  }'

# Response: {"status": "ok"}
```

Signal akan muncul di console bot:
```
XAUUSD GOLD
Timeframe: MANUAL
Signal: SELL
Entry: 2051.0
Stop Loss: 2054.0
Take Profit: 2048.0
```

**✅ Ini SUDAH BERJALAN SEKARANG!**

---

### Method 2: Telegram Bot Commands (Memerlukan Setup)

Jika ingin bot merespon di Telegram, ikuti langkah ini:

#### Step 1: Buat Bot Telegram
1. Buka https://t.me/botfather
2. Ketik `/newbot` dan ikuti instruksi
3. Dapatkan **BOT TOKEN** dari BotFather

#### Step 2: Dapatkan Chat ID
```bash
# Ganti YOUR_BOT_TOKEN dengan token dari BotFather
curl https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates
```
Lihat `"id"` di response - itu **CHAT_ID** Anda

#### Step 3: Set Environment Variables
```bash
export TELEGRAM_TOKEN="paste_your_token_here"
export TELEGRAM_CHAT_ID="paste_your_chat_id_here"
```

#### Step 4: Restart Bot
```bash
python -m bot.main
```

Bot akan print di log:
```
INFO:xau_bot:TELEGRAM_TOKEN found, initializing bot handler...
INFO:xau_bot:Starting Telegram bot polling handler...
```

#### Step 5: Test Commands di Telegram
Buka chat dengan bot Anda dan kirim:
```
/start       → Bot akan respond
/help        → Lihat semua commands
/dashboard   → Posisi aktif
/stats       → Statistik
/info        → Info sistem
```

---

## 📊 BOT COMMANDS (Saat Telegram diaktifkan)

| Command | Fungsi |
|---------|--------|
| `/start` | Mulai bot |
| `/dashboard` | Lihat posisi aktif |
| `/stats` | Statistik (win/loss/winrate) |
| `/reset` | Reset statistik ke 0 |
| `/send BUY 2050 2053 2047` | Kirim sinyal manual |
| `/info` | Info sistem & strategi |
| `/help` | Daftar semua commands |

---

## 🔍 VERIFY BOT WORKS

Run test script:
```bash
python test_bot.py
```

Expected output:
```
✅ PASS: Imports
✅ PASS: Stats Module
✅ PASS: StateManager
✅ PASS: Admin Endpoint
```

---

## 📱 Current Status

```
✅ WebSocket: Connected to Deriv
✅ Admin Endpoint: Running on port 8080
✅ Stats Tracking: Working
✅ Telegram Bot: Ready (set TELEGRAM_TOKEN to enable)
```

---

## 💡 Troubleshooting

**Q: Bot tidak merespon di Telegram?**
A: Check apakah `TELEGRAM_TOKEN` sudah di-set:
```bash
echo $TELEGRAM_TOKEN
```
Jika kosong, set dulu dengan langkah di atas.

**Q: HTTP endpoint tidak bekerja?**
A: Check bot masih running:
```bash
# Test endpoint
curl -X POST http://localhost:8080/send \
  -H 'Content-Type: application/json' \
  -d '{"direction":"BUY","entry":2050,"tp":2053,"sl":2047}'
```

---

## 📝 Notes

- Bot **TIDAK auto-trade** - hanya send informational signals
- Admin endpoint selalu aktif di port 8080
- Telegram bot optional - bot berfungsi normal tanpa token
- Statistik disimpan di `bot/stats.json`
- Logs tersedia di console atau workflow logs
