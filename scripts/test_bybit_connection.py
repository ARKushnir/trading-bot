"""
Тест подключения к Bybit mainnet
"""
import os
os.environ['BYBIT_API_KEY'] = 'Cx7bt3s2cu61XMmmJd'
os.environ['BYBIT_API_SECRET'] = 'fyUJRyJONzZFtyJf2bsR8aBypjcVKp7PDfl3'

from bybit_trader import BybitTrader

print("🔧 Тест подключения к MAINNET Bybit\n")

# Создаем трейдер с явным указанием mainnet
trader = BybitTrader(testnet=False)

print("\n1. Проверка баланса...")
balance = trader.get_wallet_balance()

if balance.get("success"):
    print(f"   ✅ Баланс: ${balance['balance']:.2f} USDT")
    print(f"   💰 Доступно: ${balance['available']:.2f} USDT")
else:
    print(f"   ❌ Ошибка: {balance.get('error')}")

print("\n2. Проверка открытых позиций...")
positions = trader.get_positions()

if positions.get("success"):
    print(f"   ✅ Открытых позиций: {positions['count']}")
    for pos in positions['positions']:
        print(f"      {pos['symbol']}: {pos['side']} {pos['size']}")
else:
    print(f"   ❌ Ошибка: {positions.get('error')}")

print("\n3. Проверка цены BTC...")
price = trader.get_current_price("BTCUSDT")

if price.get("success"):
    print(f"   ✅ BTC: ${price['price']:.2f}")
else:
    print(f"   ❌ Ошибка: {price.get('error')}")

print("\n" + "="*60)
print("Тест завершен")
print("="*60)

