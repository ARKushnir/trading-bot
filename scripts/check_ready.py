"""
Проверка готовности системы к автоматической торговле
"""
import os
from dotenv import load_dotenv

load_dotenv()

print("="*80)
print("🔍 ПРОВЕРКА ГОТОВНОСТИ СИСТЕМЫ")
print("="*80)

# Проверяем API ключи
api_key = os.getenv('BYBIT_API_KEY')
api_secret = os.getenv('BYBIT_API_SECRET')
testnet = os.getenv('BYBIT_TESTNET', 'true').lower() == 'true'

print("\n📋 Конфигурация:")
print(f"   API Key: {api_key[:10]}..." if api_key else "   ❌ API Key не найден")
print(f"   API Secret: {api_secret[:10]}..." if api_secret else "   ❌ API Secret не найден")
print(f"   Режим: {'TESTNET' if testnet else 'MAINNET (боевой)'}")

# Параметры риск-менеджмента
position_size = os.getenv('POSITION_SIZE_USDT', '2')
max_positions = os.getenv('MAX_POSITIONS', '1')

print(f"\n💰 Риск-менеджмент:")
print(f"   Размер позиции: ${position_size} USDT")
print(f"   Макс. позиций: {max_positions}")

# Проверяем подключение к Bybit
print(f"\n🔌 Проверка подключения к Bybit...")

try:
    from bybit_trader import BybitTrader
    
    trader = BybitTrader(testnet=testnet)
    
    # Баланс
    balance = trader.get_wallet_balance()
    if balance.get("success"):
        bal = balance['balance']
        avail = balance['available']
        print(f"   ✅ Баланс: ${bal:.2f} USDT")
        print(f"   💵 Доступно: ${avail:.2f} USDT")
        
        # Проверяем достаточно ли средств
        required = float(position_size)
        if avail >= required:
            print(f"   ✅ Достаточно средств для торговли")
        else:
            print(f"   ⚠️  Недостаточно средств! Нужно минимум ${required}")
            print(f"      Рекомендация: установите POSITION_SIZE_USDT={avail:.0f}")
    else:
        print(f"   ❌ Ошибка: {balance.get('error')}")
    
    # Позиции
    positions = trader.get_positions()
    if positions.get("success"):
        count = positions['count']
        print(f"   📊 Открытых позиций: {count}")
    
except Exception as e:
    print(f"   ❌ Ошибка: {e}")

# Проверяем Telegram
print(f"\n📱 Telegram:")
api_id = os.getenv('API_ID')
api_hash = os.getenv('API_HASH')
channel = os.getenv('CHANNEL_LINK')

if api_id and api_hash:
    print(f"   ✅ API ID: {api_id}")
    print(f"   ✅ API Hash: установлен")
    print(f"   ✅ Канал: {channel}")
else:
    print(f"   ❌ Telegram не настроен")

# Финальная проверка
print(f"\n{'='*80}")

checks = [
    api_key and api_secret,
    api_id and api_hash,
]

if all(checks):
    print("✅ СИСТЕМА ГОТОВА К ЗАПУСКУ!")
    print(f"\n🚀 Запустите автотрейдер:")
    print(f"   python auto_trader.py")
else:
    print("❌ СИСТЕМА НЕ ГОТОВА")
    print(f"\n🔧 Выполните настройку:")
    print(f"   python setup_env.py")

print(f"{'='*80}\n")

