#!/usr/bin/env python3
"""
Скрипт для быстрого обновления статуса тейк-профита
"""
import sys
from traders.order_manager import OrderManager


def update_tp(signal_id: str, tp_number: int, price: float):
    """Обновляет информацию о достигнутом TP"""
    manager = OrderManager()
    
    # Находим ордер
    order = manager.get_signal_order(signal_id)
    
    if not order:
        print(f"❌ Ордер с signal_id={signal_id} не найден!")
        return False
    
    print(f"\n📊 Найден ордер:")
    print(f"   Символ: {order.get('symbol')}")
    print(f"   Направление: {order.get('side')}")
    print(f"   Текущий статус: {order.get('status')}")
    
    # Обновляем
    success = manager.mark_tp_hit(signal_id, tp_number, price)
    
    if success:
        print(f"\n✅ Успешно отмечен TP{tp_number} @ ${price:.4f}")
        print(f"   Новый статус: tp{tp_number}_hit")
        print(f"\n💡 ВАЖНО: Бот НЕ будет переоткрывать эту позицию!")
        return True
    else:
        print(f"\n❌ Не удалось обновить статус")
        return False


def main():
    """Главная функция"""
    print("="*80)
    print("🎯 ОБНОВЛЕНИЕ СТАТУСА ТЕЙК-ПРОФИТА")
    print("="*80)
    
    if len(sys.argv) < 4:
        print("\nИспользование:")
        print("  python update_tp.py <signal_id> <tp_number> <price>")
        print("\nПример:")
        print("  python update_tp.py 5512 1 8.379")
        print("  python update_tp.py 5512 2 8.462")
        print()
        
        # Показываем текущие ордера
        manager = OrderManager()
        open_orders = [o for o in manager.orders if o.get("status") in ["open", "tp1_hit", "tp2_hit"]]
        
        if open_orders:
            print("Активные ордера:")
            for order in open_orders:
                signal_id = order.get("signal_id")
                symbol = order.get("symbol")
                status = order.get("status")
                tps = order.get("take_profits", [])
                
                print(f"\n  Signal ID: {signal_id}")
                print(f"  Символ: {symbol}")
                print(f"  Статус: {status}")
                if tps:
                    print(f"  Тейк-профиты:")
                    for i, tp in enumerate(tps, 1):
                        print(f"    TP{i}: ${tp:.4f}")
        
        return
    
    signal_id = sys.argv[1]
    tp_number = int(sys.argv[2])
    price = float(sys.argv[3])
    
    update_tp(signal_id, tp_number, price)
    
    print("\n" + "="*80)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

