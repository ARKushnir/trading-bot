"""
Менеджер ордеров - отслеживание и предотвращение дублирования
"""
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional


class OrderManager:
    """Класс для управления ордерами и предотвращения дублирования"""
    
    def __init__(self, storage_file: str = "orders_history.json"):
        """
        Инициализация менеджера
        
        Args:
            storage_file: Файл для хранения истории ордеров
        """
        self.storage_file = storage_file
        self.orders = self._load_orders()
        
        print(f"✅ OrderManager инициализирован (загружено {len(self.orders)} ордеров)")
    
    def _load_orders(self) -> List[Dict]:
        """Загружает историю ордеров из файла"""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Ошибка загрузки ордеров: {e}")
                return []
        return []
    
    def _save_orders(self):
        """Сохраняет историю ордеров в файл"""
        try:
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(self.orders, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Ошибка сохранения ордеров: {e}")
    
    def is_signal_processed(self, signal_id: str) -> bool:
        """
        Проверяет, был ли сигнал уже обработан
        
        Args:
            signal_id: Уникальный ID сигнала (обычно message_id из Telegram)
        
        Returns:
            bool: True если сигнал уже был обработан
        """
        for order in self.orders:
            if order.get("signal_id") == signal_id:
                return True
        return False
    
    def get_signal_order(self, signal_id: str) -> Optional[Dict]:
        """
        Получает ордер по ID сигнала
        
        Args:
            signal_id: ID сигнала
        
        Returns:
            dict или None: Данные ордера
        """
        for order in self.orders:
            if order.get("signal_id") == signal_id:
                return order
        return None
    
    def add_order(self, signal_id: str, symbol: str, side: str, 
                  qty: float, price: float, leverage: int,
                  take_profits: List[float], stop_loss: float,
                  order_id: str = None, signal_data: Dict = None) -> Dict:
        """
        Добавляет новый ордер в историю
        
        Args:
            signal_id: ID сигнала из Telegram
            symbol: Тикер
            side: "Buy" или "Sell"
            qty: Количество
            price: Цена входа
            leverage: Плечо
            take_profits: Список тейк-профитов
            stop_loss: Стоп-лосс
            order_id: ID ордера от биржи
            signal_data: Полные данные сигнала
        
        Returns:
            dict: Добавленный ордер
        """
        order = {
            "signal_id": signal_id,
            "order_id": order_id,
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "entry_price": price,
            "leverage": leverage,
            "take_profits": take_profits,
            "stop_loss": stop_loss,
            "status": "open",
            "created_at": datetime.now().isoformat(),
            "signal_data": signal_data
        }
        
        self.orders.append(order)
        self._save_orders()
        
        print(f"✅ Ордер добавлен: {symbol} {side} x{leverage}")
        
        return order
    
    def update_order_status(self, signal_id: str, status: str, 
                           exit_price: float = None, pnl: float = None):
        """
        Обновляет статус ордера
        
        Args:
            signal_id: ID сигнала
            status: Новый статус ("closed", "tp_hit", "sl_hit", "cancelled", "tp1_hit", "tp2_hit", "tp3_hit")
            exit_price: Цена закрытия
            pnl: Прибыль/убыток
        """
        for order in self.orders:
            if order.get("signal_id") == signal_id:
                order["status"] = status
                order["updated_at"] = datetime.now().isoformat()
                
                if exit_price:
                    order["exit_price"] = exit_price
                
                if pnl is not None:
                    order["pnl"] = pnl
                
                self._save_orders()
                print(f"✅ Ордер обновлен: {signal_id} -> {status}")
                return True
        
        return False
    
    def mark_tp_hit(self, signal_id: str, tp_number: int, price: float):
        """
        Отмечает достижение тейк-профита
        
        Args:
            signal_id: ID сигнала
            tp_number: Номер тейк-профита (1, 2, 3...)
            price: Цена на которой сработал TP
        """
        for order in self.orders:
            if order.get("signal_id") == signal_id:
                # Инициализируем массив tp_hits если его нет
                if "tp_hits" not in order:
                    order["tp_hits"] = []
                
                # Добавляем информацию о достигнутом TP
                tp_hit = {
                    "tp_number": tp_number,
                    "price": price,
                    "hit_at": datetime.now().isoformat()
                }
                order["tp_hits"].append(tp_hit)
                
                # Обновляем статус
                order["status"] = f"tp{tp_number}_hit"
                order["updated_at"] = datetime.now().isoformat()
                
                self._save_orders()
                print(f"🎯 Тейк-профит {tp_number} достигнут: {signal_id} @ ${price:.4f}")
                return True
        
        return False
    
    def get_open_orders(self) -> List[Dict]:
        """Возвращает список открытых ордеров"""
        return [o for o in self.orders if o.get("status") == "open"]
    
    def get_last_order_time(self) -> Optional[datetime]:
        """
        Возвращает время создания последнего ордера
        
        Returns:
            datetime или None если ордеров нет
        """
        if not self.orders:
            return None
        
        # Сортируем по времени создания и берем последний
        sorted_orders = sorted(self.orders, key=lambda x: x.get("created_at", ""), reverse=True)
        
        if sorted_orders:
            last_order = sorted_orders[0]
            created_at = last_order.get("created_at")
            if created_at:
                try:
                    return datetime.fromisoformat(created_at)
                except:
                    return None
        
        return None
    
    def is_too_soon_for_new_order(self, min_minutes: int = 5) -> bool:
        """
        Проверяет, не слишком ли рано для нового ордера
        
        Args:
            min_minutes: Минимум минут между ордерами
        
        Returns:
            bool: True если слишком рано, False если можно выставлять
        """
        last_time = self.get_last_order_time()
        
        if not last_time:
            # Нет ордеров - можно выставлять
            return False
        
        time_passed = datetime.now() - last_time
        
        if time_passed < timedelta(minutes=min_minutes):
            # Прошло меньше минимума - слишком рано
            return True
        
        # Прошло достаточно времени
        return False
    
    def get_statistics(self) -> Dict:
        """Возвращает статистику по ордерам"""
        total = len(self.orders)
        open_orders = len(self.get_open_orders())
        
        # Закрытые ордера (включая все варианты TP)
        closed_statuses = ["closed", "tp_hit", "sl_hit", "tp1_hit", "tp2_hit", "tp3_hit"]
        closed = len([o for o in self.orders if o.get("status") in closed_statuses])
        
        # Ордера с хотя бы одним достигнутым TP (частично закрытые или полностью)
        tp_orders = len([o for o in self.orders if o.get("status", "").startswith("tp")])
        
        # Подсчет PnL
        total_pnl = sum([o.get("pnl", 0) for o in self.orders if o.get("pnl")])
        
        return {
            "total_orders": total,
            "open_orders": open_orders,
            "closed_orders": closed,
            "tp_orders": tp_orders,
            "total_pnl": total_pnl
        }
    
    def print_statistics(self):
        """Выводит статистику в консоль"""
        stats = self.get_statistics()
        
        print("\n" + "="*80)
        print("📊 СТАТИСТИКА ОРДЕРОВ")
        print("="*80)
        print(f"Всего ордеров: {stats['total_orders']}")
        print(f"Открытых: {stats['open_orders']}")
        print(f"Закрытых: {stats['closed_orders']}")
        print(f"Общий PnL: {stats['total_pnl']:+.2f} USDT")
        print("="*80 + "\n")


if __name__ == "__main__":
    # Тестирование
    print("🧪 Тестирование OrderManager...\n")
    
    manager = OrderManager("test_orders.json")
    
    # Проверяем, обработан ли сигнал
    signal_id = "test_signal_123"
    
    if not manager.is_signal_processed(signal_id):
        print(f"✅ Сигнал {signal_id} еще не обработан\n")
        
        # Добавляем ордер
        manager.add_order(
            signal_id=signal_id,
            symbol="BTCUSDT",
            side="Buy",
            qty=0.1,
            price=50000,
            leverage=10,
            take_profits=[51000, 52000, 53000],
            stop_loss=49000,
            order_id="order_123"
        )
    else:
        print(f"⚠️  Сигнал {signal_id} уже был обработан\n")
    
    # Выводим статистику
    manager.print_statistics()
    
    # Очистка тестового файла
    if os.path.exists("test_orders.json"):
        os.remove("test_orders.json")
        print("🧹 Тестовый файл удален")


