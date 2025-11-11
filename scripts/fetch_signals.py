"""
Скрипт для быстрого сбора последних сигналов из Telegram
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from telethon import TelegramClient
from telegram.signal_parser import SignalParser
from storage.signal_storage import SignalStorage

# API данные
API_ID = '28991435'
API_HASH = '092a216ffdb702385143a876eddfa3da'
PHONE_NUMBER = '+48733201672'
CHANNEL_LINK = 'https://t.me/investcoin4'

async def fetch_last_signals(limit=50):
    """
    Получает последние сигналы из канала
    
    Args:
        limit: Количество сообщений для проверки (по умолчанию 50)
    """
    # Создаем клиент
    client = TelegramClient('session_name', int(API_ID), API_HASH)
    
    try:
        # Подключаемся
        await client.start(phone=PHONE_NUMBER)
        print("✅ Успешно подключились к Telegram!\n")
        
        # Получаем entity канала
        channel = await client.get_entity(CHANNEL_LINK)
        
        print(f"📱 Канал: {channel.title}")
        print(f"📊 Подписчиков: {getattr(channel, 'participants_count', 'N/A')}")
        print(f"\n{'='*80}\n")
        
        # Получаем последние сообщения
        print(f"🔍 Получаю последние {limit} сообщений...\n")
        messages = []
        async for message in client.iter_messages(channel, limit=limit):
            messages.append(message)
        
        print(f"✅ Получено сообщений: {len(messages)}")
        print(f"🔍 Поиск торговых сигналов...\n")
        
        # Парсим торговые сигналы
        signals = SignalParser.extract_signals_from_messages(messages)
        
        if signals:
            print(f"✅ Найдено торговых сигналов: {len(signals)}\n")
            
            # Сохраняем сигналы
            storage = SignalStorage()
            storage.save_to_json(signals)
            
            # Выводим сигналы
            for i, signal in enumerate(signals, 1):
                print(f"{'='*80}")
                print(f"🎯 ТОРГОВЫЙ СИГНАЛ #{i}")
                print(f"{'='*80}")
                print(f"📊 Тикер: {signal.ticker}")
                print(f"📈 Направление: {signal.direction}")
                print(f"⚡️ Плечо: {signal.leverage}x")
                print(f"💰 Вход: {signal.entry_price}")
                print(f"✅ Тейки: {', '.join(map(str, signal.take_profits))}")
                print(f"❌ Стоп-лосс: {signal.stop_loss}")
                print(f"🕐 Дата: {signal.date}")
                print(f"📱 Канал: {signal.channel_name}")
                print(f"{'='*80}\n")
            
            # Выводим статистику
            stats = storage.get_stats()
            print(f"\n📊 ОБЩАЯ СТАТИСТИКА:")
            print(f"{'='*80}")
            print(f"Всего сигналов в базе: {stats.total_signals}")
            print(f"LONG сигналов: {stats.long_signals}")
            print(f"SHORT сигналов: {stats.short_signals}")
            print(f"Уникальных тикеров: {len(stats.unique_tickers)}")
            print(f"Тикеры: {', '.join(stats.unique_tickers)}")
            print(f"{'='*80}\n")
            
            return signals
        else:
            print("⚠️  Торговые сигналы не найдены в последних сообщениях\n")
            return []
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return []
        
    finally:
        await client.disconnect()
        print("👋 Отключились от Telegram")


if __name__ == "__main__":
    print("🚀 Запуск сбора сигналов из Telegram...\n")
    signals = asyncio.run(fetch_last_signals(limit=100))  # Проверяем последние 100 сообщений, чтобы точно найти 5+ сигналов
    print(f"\n✅ Готово! Собрано сигналов: {len(signals)}")


