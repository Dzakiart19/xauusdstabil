#!/usr/bin/env python3
"""
Test script untuk verify semua komponen XAUUSD Signal Bot bekerja.
"""
import asyncio
import json
import aiohttp
import os
import sys

async def test_admin_endpoint():
    """Test admin HTTP endpoint untuk manual signal."""
    print("\n=== Testing Admin HTTP Endpoint ===")
    try:
        async with aiohttp.ClientSession() as session:
            payload = {
                "direction": "BUY",
                "entry": 2050.5,
                "tp": 2053.5,
                "sl": 2047.5
            }
            async with session.post("http://localhost:8080/send", json=payload) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    print(f"✅ Admin endpoint working: {data}")
                    return True
                else:
                    print(f"❌ Admin endpoint failed: {resp.status}")
                    return False
    except Exception as e:
        print(f"❌ Admin endpoint error: {e}")
        return False

async def test_telegram_token():
    """Check if Telegram token is configured."""
    print("\n=== Checking Telegram Configuration ===")
    token = os.getenv("TELEGRAM_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    
    if token and chat_id:
        print(f"✅ TELEGRAM_TOKEN is set")
        print(f"✅ TELEGRAM_CHAT_ID is set")
        return True
    else:
        print(f"⚠️  TELEGRAM_TOKEN: {'SET' if token else 'NOT SET'}")
        print(f"⚠️  TELEGRAM_CHAT_ID: {'SET' if chat_id else 'NOT SET'}")
        print(f"\n⚠️  Bot akan hanya print ke console tanpa Telegram!")
        print(f"   Untuk enable Telegram, set env vars:")
        print(f"   export TELEGRAM_TOKEN='your_bot_token'")
        print(f"   export TELEGRAM_CHAT_ID='your_chat_id'")
        return False

async def test_imports():
    """Test semua imports berjalan."""
    print("\n=== Testing Imports ===")
    try:
        from bot.telegram import TelegramNotifier, TelegramBotHandler
        from bot.stats import Stats
        from bot.state_manager import StateManager
        from bot.admin import AdminServer
        from bot.deriv_ws import DerivWS
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

async def test_stats():
    """Test Stats module."""
    print("\n=== Testing Stats Module ===")
    try:
        from bot.stats import Stats
        stats = Stats()
        stats.set_last_price(2050.5)
        price = stats.get_last_price()
        if price == 2050.5:
            print(f"✅ Stats working: {price}")
            return True
        else:
            print(f"❌ Stats broken: got {price}")
            return False
    except Exception as e:
        print(f"❌ Stats error: {e}")
        return False

async def test_state_manager():
    """Test StateManager module."""
    print("\n=== Testing StateManager ===")
    try:
        from bot.state_manager import StateManager
        state = StateManager()
        pos = {"direction": "BUY", "entry": 2050.5}
        await state.set_active(pos)
        active = await state.get_active()
        if active == pos:
            print(f"✅ StateManager working")
            return True
        else:
            print(f"❌ StateManager broken")
            return False
    except Exception as e:
        print(f"❌ StateManager error: {e}")
        return False

async def main():
    """Run all tests."""
    print("=" * 50)
    print("XAUUSD Signal Bot - Comprehensive Test Suite")
    print("=" * 50)
    
    results = []
    
    # Test imports
    results.append(("Imports", await test_imports()))
    
    # Test modules
    results.append(("Stats Module", await test_stats()))
    results.append(("StateManager", await test_state_manager()))
    
    # Test configuration
    results.append(("Telegram Config", await test_telegram_token()))
    
    # Test admin endpoint (wait 2 seconds for bot to start)
    print("\n⏳ Waiting for bot to start admin server...")
    await asyncio.sleep(2)
    results.append(("Admin Endpoint", await test_admin_endpoint()))
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Bot is ready!")
        sys.exit(0)
    else:
        print("\n⚠️  Some tests failed. Check above for details.")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
