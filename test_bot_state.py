#!/usr/bin/env python3
"""
Скрипт для тестирования сохранения состояния бота
"""
from bybit_trader import BybitTrader


def test_bot_state():
    """Тестирование функционала сохранения состояния"""
    print("="*80)
    print("🧪 ТЕСТИРОВАНИЕ СОХРАНЕНИЯ СОСТОЯНИЯ БОТА")
    print("="*80)
    print()
    
    # Создаем трейдер
    trader = BybitTrader(testnet=True)
    
    # Получаем и выводим статус бота
    print("\n📊 Получаю состояние бота...")
    status = trader.get_bot_status()
    
    # Баланс
    print("\n💰 Баланс:")
    balance = status.get("balance", {})
    if balance.get("success"):
        print(f"   Баланс: ${balance['balance']:.2f} USDT")
        print(f"   Доступно: ${balance['available']:.2f} USDT")
    else:
        print(f"   ❌ Ошибка: {balance.get('error')}")
    
    # Открытые позиции
    print("\n📈 Открытые позиции:")
    positions = status.get("positions", {})
    if positions.get("success"):
        count = positions.get("count", 0)
        print(f"   Количество: {count}")
        if count > 0:
            for pos in positions['positions']:
                print(f"   • {pos['symbol']}: {pos['side']} {pos['size']} @ ${pos['avgPrice']}")
        else:
            print("   Нет открытых позиций")
    else:
        print(f"   ❌ Ошибка: {positions.get('error')}")
    
    # Последняя сделка (восстанавливается после перезапуска!)
    print("\n🔄 Последняя сделка:")
    last_trade = status.get("last_trade")
    if last_trade:
        action_emoji = "✅" if last_trade['action'] == "closed" else "🔓"
        action_text = "ЗАКРЫТА" if last_trade['action'] == "closed" else "ОТКРЫТА"
        print(f"   {action_emoji} Статус: {action_text}")
        print(f"   📊 Символ: {last_trade['symbol']}")
        print(f"   📈 Направление: {last_trade['side']}")
        print(f"   💹 Количество: {last_trade['qty']}")
        if last_trade.get('price'):
            print(f"   💵 Цена: ${last_trade['price']:.4f}")
        print(f"   🕐 Время: {last_trade['timestamp']}")
        
        # Важная информация
        if last_trade['action'] == "closed":
            print("\n   ℹ️  Эта позиция была закрыта до перезапуска бота!")
        else:
            print("\n   ⚠️  Внимание: Есть открытая позиция!")
    else:
        print("   ℹ️  Нет данных о предыдущих сделках")
    
    # Общая статистика
    print("\n📊 Общая статистика:")
    print(f"   Всего сделок: {status.get('total_trades', 0)}")
    if status.get('last_update'):
        print(f"   Последнее обновление: {status.get('last_update')}")
    
    print("\n" + "="*80)
    print("✅ Тест завершен!")
    print("="*80)
    
    # Подсказка
    print("\n💡 Совет:")
    print("   Состояние бота сохраняется в файл 'bot_state.json'")
    print("   Даже после перезапуска бот помнит о последней сделке!")
    print()


if __name__ == "__main__":
    try:
        test_bot_state()
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

