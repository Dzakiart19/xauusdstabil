# Setup Real XAUUSD Prices

## Option 1: Automatic Testing (Price Simulator) ✅ WORKS NOW
**No setup needed** - Bot uses realistic price simulation for testing.
```bash
python -m bot.main
```

**Note:** Prices move ±0.01-0.05 per tick (realistic XAUUSD movement) but are simulated.

---

## Option 2: Real Prices from Deriv

### Step 1: Get Deriv API Token
1. Go to https://app.deriv.com
2. Login or create account
3. Settings → API tokens
4. Create new token with "Read" permission
5. Copy your token

### Step 2: Set Environment Variable
```bash
export DERIV_TOKEN="your_token_here"
python -m bot.main
```

Bot will automatically use **REAL live prices** from Deriv.

---

## Verify Which Mode is Active

**Check logs:**
```
# Simulator mode:
⚠️  DERIV_TOKEN not set - using price simulator for testing

# Real mode:
Using REAL Deriv WebSocket prices
```

---

## Current Implementation

- **Deriv WebSocket**: Ready (connect when DERIV_TOKEN set)
- **Price Simulator**: Ready (for testing without token)
- **Real-time tracking**: ✅ Updates Telegram every 5 seconds
- **TP/SL detection**: ✅ Automatic when price hit

---

## Recommended Setup

For **PRODUCTION**: Use real Deriv token
For **TESTING**: Use simulator (current setup)

Both work with real-time Telegram tracking!
