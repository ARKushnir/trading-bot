"""
Автоматический трейдер - интеграция всех компонентов
"""
import os
import asyncio
from datetime import datetime, timedelta
from telethon import TelegramClient
from dotenv import load_dotenv

from traders.bybit_trader import BybitTrader
from traders.order_manager import OrderManager
from telegram.signal_parser import SignalParser
from models.signal import TradingSignal

load_dotenv()


class AutoTrader:
    """Главный класс автоматической торговли"""
    
    def __init__(self, testnet: bool = True, position_size_percent: float = 1.0, 
                 max_positions: int = 3):
        """
        Инициализация автотрейдера
        
        Args:
            testnet: Использовать testnet
            position_size_percent: Размер позиции в % от депозита (по умолчанию 1%)
            max_positions: Максимум одновременных позиций
        """
        print("🚀 Инициализация AutoTrader...\n")
        
        # Инициализируем компоненты
        self.trader = BybitTrader(testnet=testnet)
        self.order_manager = OrderManager()
        
        # Параметры
        self.position_size_percent = position_size_percent
        self.max_positions = max_positions
        
        # Telegram параметры
        self.api_id = os.getenv('API_ID')
        self.api_hash = os.getenv('API_HASH')
        self.phone = os.getenv('PHONE_NUMBER')
        self.channel_link = os.getenv('CHANNEL_LINK', 'https://t.me/investcoin4')
        
        print(f"✅ AutoTrader готов к работе!")
        print(f"   Размер позиции: {position_size_percent}% от депозита")
        print(f"   Макс. позиций: {max_positions}")
        print(f"   Режим: {'TESTNET' if testnet else 'MAINNET'}\n")
    
    def check_signal_price_relevance(self, signal: TradingSignal, max_deviation_percent: float = 5.0) -> dict:
        """
        Проверяет актуальность сигнала по цене
        
        Args:
            signal: Торговый сигнал
            max_deviation_percent: Максимальное отклонение цены в процентах (по умолчанию 5%)
        
        Returns:
            dict: {"is_relevant": bool, "current_price": float, "deviation": float, "reason": str}
        """
        symbol = f"{signal.ticker}USDT"
        
        # Получаем текущую цену
        price_data = self.trader.get_current_price(symbol)
        if not price_data.get("success"):
            return {
                "is_relevant": False,
                "reason": f"Не удалось получить цену для {symbol}",
                "error": price_data.get("error")
            }
        
        current_price = price_data["price"]
        
        # Если вход "по рынку", используем стоп-лосс как базу для расчета
        # Для LONG: входим выше стопа, для SHORT: входим ниже стопа
        if signal.entry_price == "по рынку" or not signal.entry_price:
            # Считаем примерную цену входа относительно стоп-лосса
            if signal.direction == "LONG":
                # Для LONG: цена должна быть выше стопа, но не слишком далеко
                # Проверяем что текущая цена не слишком далеко от первого тейка
                reference_price = signal.take_profits[0] if signal.take_profits else signal.stop_loss * 1.1
                deviation = abs((current_price - reference_price) / reference_price * 100)
            else:  # SHORT
                # Для SHORT: цена должна быть ниже стопа
                reference_price = signal.take_profits[0] if signal.take_profits else signal.stop_loss * 0.9
                deviation = abs((current_price - reference_price) / reference_price * 100)
        else:
            # Если указана конкретная цена входа
            try:
                entry_price = float(signal.entry_price)
                deviation = abs((current_price - entry_price) / entry_price * 100)
                reference_price = entry_price
            except (ValueError, TypeError):
                # Если не удалось распарсить цену, используем первый тейк
                reference_price = signal.take_profits[0] if signal.take_profits else signal.stop_loss
                deviation = abs((current_price - reference_price) / reference_price * 100)
        
        is_relevant = deviation <= max_deviation_percent
        
        return {
            "is_relevant": is_relevant,
            "current_price": current_price,
            "reference_price": reference_price,
            "deviation": deviation,
            "reason": f"Отклонение {deviation:.2f}% {'<=' if is_relevant else '>'} {max_deviation_percent}%"
        }
    
    def process_signal(self, signal: TradingSignal) -> dict:
        """
        Обрабатывает торговый сигнал
        
        Args:
            signal: Объект TradingSignal
        
        Returns:
            dict: Результат обработки
        """
        print(f"\n{'='*80}")
        print(f"🎯 ОБРАБОТКА СИГНАЛА")
        print(f"{'='*80}")
        print(f"📊 Тикер: {signal.ticker}")
        print(f"📈 Направление: {signal.direction}")
        print(f"⚡️ Плечо: {signal.leverage}x")
        print(f"🕐 Время: {signal.date}")
        
        signal_id = str(signal.message_id)
        
        # 0. Проверяем актуальность сигнала по цене
        price_check = self.check_signal_price_relevance(signal, max_deviation_percent=5.0)
        print(f"\n💹 Проверка актуальности цены:")
        print(f"   Текущая цена: ${price_check.get('current_price', 0):.4f}")
        print(f"   Референсная цена: ${price_check.get('reference_price', 0):.4f}")
        print(f"   {price_check.get('reason', 'N/A')}")
        
        if not price_check.get("is_relevant"):
            print(f"❌ Сигнал неактуален - цена ушла слишком далеко!")
            print(f"   Отклонение: {price_check.get('deviation', 0):.2f}% (макс. 5%)")
            return {
                "success": False,
                "reason": f"Price deviation too high: {price_check.get('deviation', 0):.2f}%"
            }
        
        print(f"✅ Цена актуальна! Продолжаю обработку...\n")
        
        # 1. Проверяем, не обработан ли уже этот сигнал
        if self.order_manager.is_signal_processed(signal_id):
            print(f"⚠️  Сигнал уже был обработан ранее")
            return {
                "success": False,
                "reason": "Signal already processed"
            }
        
        # 2. Проверяем, не слишком ли рано для нового ордера (минимум 5 минут)
        if self.order_manager.is_too_soon_for_new_order(min_minutes=5):
            last_time = self.order_manager.get_last_order_time()
            if last_time:
                time_passed = datetime.now() - last_time
                minutes_passed = int(time_passed.total_seconds() / 60)
                print(f"⏰ Последний ордер был {minutes_passed} мин назад. Жду минимум 5 минут между ордерами.")
            return {
                "success": False,
                "reason": "Too soon for new order (min 5 minutes)"
            }
        
        # 3. Проверяем наличие стоп-лосса (обязательно!)
        if not signal.stop_loss or signal.stop_loss <= 0:
            print(f"❌ В сигнале нет стоп-лосса! Позиция НЕ будет открыта.")
            print(f"   ⚠️  ПРАВИЛО: Торгуем ТОЛЬКО с установленным стоп-лоссом!")
            return {
                "success": False,
                "reason": "No stop-loss in signal (required for safety)"
            }
        
        # 4. Проверяем количество открытых позиций
        open_orders = self.order_manager.get_open_orders()
        if len(open_orders) >= self.max_positions:
            print(f"⚠️  Достигнут лимит открытых позиций ({self.max_positions})")
            return {
                "success": False,
                "reason": "Max positions limit reached"
            }
        
        # 5. Формируем символ для Bybit
        symbol = f"{signal.ticker}USDT"
        
        # 6. Проверяем баланс
        balance = self.trader.get_wallet_balance()
        if not balance.get("success"):
            print(f"❌ Не удалось получить баланс: {balance.get('error')}")
            return {
                "success": False,
                "reason": "Failed to get balance"
            }
        
        available_balance = balance.get("available", 0)
        print(f"💰 Доступный баланс: ${available_balance:.2f} USDT")
        
        # Рассчитываем размер позиции как процент от баланса
        position_size_usdt = available_balance * (self.position_size_percent / 100)
        print(f"📊 Размер позиции ({self.position_size_percent}% от депозита): ${position_size_usdt:.2f} USDT")
        
        if available_balance < 1:
            print(f"❌ Недостаточно средств (баланс: ${available_balance:.2f})")
            return {
                "success": False,
                "reason": "Insufficient balance"
            }
        
        # 7. Рассчитываем размер позиции
        side = "Buy" if signal.direction == "LONG" else "Sell"
        
        position_calc = self.trader.calculate_position_size(
            symbol=symbol,
            usdt_amount=position_size_usdt,
            leverage=signal.leverage,
            side=side
        )
        
        if not position_calc.get("success"):
            print(f"❌ Ошибка расчета позиции: {position_calc.get('error')}")
            return {
                "success": False,
                "reason": "Position calculation failed"
            }
        
        qty = position_calc.get("qty")
        entry_price = position_calc.get("price")
        
        print(f"\n📊 Параметры позиции:")
        print(f"   Количество: {qty}")
        print(f"   Цена входа: ${entry_price:.4f}")
        print(f"   Стоимость: ${position_calc.get('usdt_value'):.2f} USDT")
        
        # 8. Определяем TP и SL
        # Берем первый тейк-профит для установки на бирже
        take_profit = signal.take_profits[0] if signal.take_profits else None
        stop_loss = signal.stop_loss
        
        print(f"   Take Profit: ${take_profit:.4f}" if take_profit else "   Take Profit: не установлен")
        print(f"   Stop Loss: ${stop_loss:.4f}" if stop_loss else "   Stop Loss: не установлен")
        
        # 9. Выставляем ордер
        print(f"\n🚀 Выставляю ордер на бирже...")
        
        order_result = self.trader.place_market_order(
            symbol=symbol,
            side=side,
            qty=qty,
            take_profit=take_profit,
            stop_loss=stop_loss,
            leverage=signal.leverage
        )
        
        if not order_result.get("success"):
            print(f"❌ Ошибка выставления ордера: {order_result.get('error')}")
            return {
                "success": False,
                "reason": "Order placement failed",
                "error": order_result.get("error")
            }
        
        order_id = order_result.get("orderId")
        print(f"✅ Ордер выставлен! ID: {order_id}")
        
        # 10. Сохраняем в историю
        self.order_manager.add_order(
            signal_id=signal_id,
            symbol=symbol,
            side=side,
            qty=qty,
            price=entry_price,
            leverage=signal.leverage,
            take_profits=signal.take_profits,
            stop_loss=signal.stop_loss,
            order_id=order_id,
            signal_data={
                "ticker": signal.ticker,
                "direction": signal.direction,
                "channel": signal.channel_name,
                "date": signal.date
            }
        )
        
        print(f"{'='*80}\n")
        
        return {
            "success": True,
            "order_id": order_id,
            "symbol": symbol,
            "qty": qty,
            "entry_price": entry_price
        }
    
    async def monitor_channel(self, check_interval: int = 10):
        """
        Мониторит Telegram канал и автоматически торгует
        
        Args:
            check_interval: Интервал проверки в секундах
        """
        # Создаем клиент с постоянным именем сессии
        client = TelegramClient('trading_bot_session', int(self.api_id), self.api_hash)
        
        try:
            await client.start(phone=self.phone)
            print("✅ Подключились к Telegram!\n")
            
            channel = await client.get_entity(self.channel_link)
            last_message_id = 0
            last_message = None
            
            # Получаем последнее сообщение
            async for message in client.iter_messages(channel, limit=1):
                last_message_id = message.id
                last_message = message
                break
            
            print(f"{'='*80}")
            print(f"🔄 ЗАПУСК МОНИТОРИНГА")
            print(f"{'='*80}")
            print(f"📱 Канал: {channel.title}")
            if check_interval >= 60:
                print(f"⏰ Интервал: {check_interval//60} мин ({check_interval} сек)")
            else:
                print(f"⏰ Интервал: {check_interval} секунд")
            print(f"🆔 Последнее сообщение: {last_message_id}")
            print(f"{'='*80}\n")
            
            # Проверяем последнее сообщение по цене (вместо времени)
            if last_message:
                message_age = datetime.now(last_message.date.tzinfo) - last_message.date
                age_minutes = message_age.total_seconds() / 60
                
                print(f"🕐 Возраст последнего сообщения: {age_minutes:.1f} минут")
                print(f"💹 Проверяю актуальность по цене (макс. отклонение: 5%)...\n")
                
                # Парсим последнее сообщение
                signals = SignalParser.extract_signals_from_messages([last_message])
                
                if signals:
                    print(f"🎯 Найден торговый сигнал в последнем сообщении!\n")
                    
                    # Обрабатываем сигнал (внутри будет проверка цены)
                    for signal in signals:
                        result = self.process_signal(signal)
                        
                        if result.get("success"):
                            print(f"✅ Сигнал успешно обработан!")
                        else:
                            print(f"⚠️  Сигнал не обработан: {result.get('reason')}")
                        print()
                else:
                    print(f"ℹ️  Последнее сообщение не содержит торгового сигнала\n")
            
            print(f"{'='*80}")
            print(f"🔄 НАЧИНАЮ МОНИТОРИНГ НОВЫХ СООБЩЕНИЙ")
            print(f"{'='*80}\n")
            
            # Основной цикл мониторинга
            while True:
                try:
                    await asyncio.sleep(check_interval)
                    
                    current_time = datetime.now().strftime('%H:%M:%S')
                    print(f"🔍 Проверка новых сообщений... [{current_time}]", end='')
                    
                    # Получаем новые сообщения
                    new_messages = []
                    async for message in client.iter_messages(channel, min_id=last_message_id):
                        new_messages.append(message)
                    
                    if new_messages:
                        print(f" - Найдено {len(new_messages)} новых сообщений")
                        
                        # Парсим сигналы
                        signals = SignalParser.extract_signals_from_messages(new_messages)
                        
                        if signals:
                            print(f"🎯 Найдено торговых сигналов: {len(signals)}\n")
                            
                            # Обрабатываем каждый сигнал
                            for signal in signals:
                                result = self.process_signal(signal)
                                
                                if result.get("success"):
                                    print(f"✅ Сигнал обработан успешно!")
                                else:
                                    print(f"⚠️  Сигнал не обработан: {result.get('reason')}")
                                
                                # Небольшая задержка между ордерами
                                await asyncio.sleep(1)
                        else:
                            print("   Торговых сигналов не найдено\n")
                        
                        # Обновляем last_message_id
                        for msg in new_messages:
                            last_message_id = max(last_message_id, msg.id)
                    else:
                        print(" - нет новых")
                    
                except KeyboardInterrupt:
                    print("\n\n⛔ Остановка мониторинга...")
                    break
                except Exception as e:
                    print(f"\n❌ Ошибка: {e}")
                    await asyncio.sleep(60)
            
        except Exception as e:
            print(f"❌ Критическая ошибка: {e}")
        finally:
            await client.disconnect()
            print("\n👋 Отключились от Telegram")
    
    def show_status(self):
        """Показывает текущий статус и статистику"""
        print(f"\n{'='*80}")
        print(f"📊 СТАТУС АВТОТРЕЙДЕРА")
        print(f"{'='*80}")
        
        # Получаем полный статус бота (включая сохраненное состояние)
        bot_status = self.trader.get_bot_status()
        
        # Баланс
        balance = bot_status.get("balance", {})
        if balance.get("success"):
            print(f"💰 Баланс: ${balance['balance']:.2f} USDT")
            print(f"   Доступно: ${balance['available']:.2f} USDT")
        
        # Открытые позиции
        positions = bot_status.get("positions", {})
        if positions.get("success"):
            print(f"\n📈 Открытых позиций на бирже: {positions['count']}")
            for pos in positions['positions']:
                side = pos.get('side')
                size = pos.get('size')
                pnl = float(pos.get('unrealisedPnl', 0))
                print(f"   {pos['symbol']}: {side} {size} (PnL: {pnl:+.2f} USDT)")
        
        # Информация о последней сделке (восстанавливается даже после перезапуска)
        last_trade = bot_status.get("last_trade")
        if last_trade:
            print(f"\n🔄 Последняя сделка:")
            action_emoji = "✅" if last_trade['action'] == "closed" else "🔓"
            action_text = "ЗАКРЫТА" if last_trade['action'] == "closed" else "ОТКРЫТА"
            print(f"   {action_emoji} Статус: {action_text}")
            print(f"   📊 Символ: {last_trade['symbol']}")
            print(f"   📈 Направление: {last_trade['side']}")
            print(f"   💹 Количество: {last_trade['qty']}")
            if last_trade.get('price'):
                print(f"   💵 Цена: ${last_trade['price']:.4f}")
            print(f"   🕐 Время: {last_trade['timestamp']}")
        else:
            print(f"\n🔄 Последняя сделка: Нет данных")
        
        # Общая статистика
        total_trades = bot_status.get("total_trades", 0)
        last_update = bot_status.get("last_update")
        print(f"\n📊 Общая статистика:")
        print(f"   Всего сделок: {total_trades}")
        if last_update:
            print(f"   Последнее обновление: {last_update}")
        
        # Статистика ордеров из менеджера
        print()
        self.order_manager.print_statistics()
        
        print(f"{'='*80}\n")


async def main():
    """Главная функция для запуска"""
    # Получаем параметры из .env или используем дефолтные
    testnet = os.getenv('BYBIT_TESTNET', 'true').lower() == 'true'
    position_size_percent = float(os.getenv('POSITION_SIZE_PERCENT', '1.0'))  # 1% по умолчанию
    max_positions = int(os.getenv('MAX_POSITIONS', '3'))
    
    # Создаем автотрейдер
    trader = AutoTrader(
        testnet=testnet,
        position_size_percent=position_size_percent,
        max_positions=max_positions
    )
    
    # Показываем текущий статус
    trader.show_status()
    
    # Запускаем мониторинг (проверка каждые 5 минут)
    await trader.monitor_channel(check_interval=300)


if __name__ == "__main__":
    print("="*80)
    print("🤖 АВТОМАТИЧЕСКИЙ ТРЕЙДЕР")
    print("="*80)
    print("Мониторинг Telegram → Парсинг сигналов → Автоматическая торговля")
    print("="*80 + "\n")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⛔ Программа остановлена пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")


