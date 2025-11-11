import json
import sqlite3
from storage import SignalStorage
from models import TradingSignal
from datetime import datetime


def view_signals():
    """Просмотр всех сохраненных сигналов"""
    storage = SignalStorage()
    
    print("\n" + "="*80)
    print("📊 ПРОСМОТР СОХРАНЕННЫХ СИГНАЛОВ")
    print("="*80)
    
    # Статистика
    stats = storage.get_stats()
    print(f"\n📈 ОБЩАЯ СТАТИСТИКА:")
    print(f"  Всего сигналов: {stats.total_signals}")
    print(f"  LONG сигналов: {stats.long_signals}")
    print(f"  SHORT сигналов: {stats.short_signals}")
    print(f"  Уникальных тикеров: {len(stats.unique_tickers)}")
    print(f"  Тикеры: {', '.join(stats.unique_tickers)}")
    
    # Меню
    print("\n" + "="*80)
    print("Выберите действие:")
    print("1 - Показать все сигналы")
    print("2 - Показать последние N сигналов")
    print("3 - Показать сигналы по конкретному тикеру")
    print("4 - Показать только LONG сигналы")
    print("5 - Показать только SHORT сигналы")
    print("6 - Экспортировать в CSV")
    print("0 - Выход")
    
    choice = input("\nВаш выбор: ").strip()
    
    if choice == "1":
        signals = storage.load_from_json()
        display_signals(signals)
        
    elif choice == "2":
        limit = int(input("Сколько последних сигналов показать? "))
        signals = storage.load_from_json(limit=limit)
        display_signals(signals)
        
    elif choice == "3":
        print(f"\nДоступные тикеры: {', '.join(stats.unique_tickers)}")
        ticker = input("Введите тикер: ").strip().upper()
        signals = storage.get_signals_by_ticker(ticker)
        display_signals(signals)
        
    elif choice == "4":
        signals = storage.load_from_json()
        long_signals = [s for s in signals if s.direction == "LONG"]
        display_signals(long_signals)
        
    elif choice == "5":
        signals = storage.load_from_json()
        short_signals = [s for s in signals if s.direction == "SHORT"]
        display_signals(short_signals)
        
    elif choice == "6":
        export_to_csv(storage)
        
    elif choice == "0":
        print("Выход...")
    else:
        print("❌ Неверный выбор")


def display_signals(signals):
    """Отображает список сигналов"""
    if not signals:
        print("\n⚠️  Сигналы не найдены")
        return
    
    print(f"\n📋 Найдено сигналов: {len(signals)}\n")
    print("="*80)
    
    for i, signal in enumerate(signals, 1):
        print(f"\n🎯 СИГНАЛ #{i}")
        print("-"*80)
        print(f"📊 Тикер: {signal.ticker}")
        print(f"📈 Направление: {signal.direction}")
        print(f"⚡️ Плечо: {signal.leverage}x")
        print(f"💰 Вход: {signal.entry_price}")
        print(f"✅ Тейки: {', '.join(map(str, signal.take_profits))}")
        print(f"❌ Стоп-лосс: {signal.stop_loss}")
        print(f"🕐 Дата сигнала: {signal.date}")
        print(f"📱 Канал: {signal.channel_name}")
        print(f"🔄 Статус: {signal.status}")
        print("="*80)


def export_to_csv(storage):
    """Экспортирует сигналы в CSV файл"""
    import csv
    
    signals = storage.load_from_json()
    
    if not signals:
        print("⚠️  Нет сигналов для экспорта")
        return
    
    filename = f"signals_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Заголовки
        writer.writerow([
            'Тикер', 'Направление', 'Плечо', 'Вход', 
            'Тейк 1', 'Тейк 2', 'Тейк 3', 'Стоп-лосс',
            'Дата', 'Канал', 'Статус'
        ])
        
        # Данные
        for signal in signals:
            tp1 = signal.take_profits[0] if len(signal.take_profits) > 0 else ''
            tp2 = signal.take_profits[1] if len(signal.take_profits) > 1 else ''
            tp3 = signal.take_profits[2] if len(signal.take_profits) > 2 else ''
            
            writer.writerow([
                signal.ticker,
                signal.direction,
                signal.leverage,
                signal.entry_price,
                tp1, tp2, tp3,
                signal.stop_loss,
                signal.date,
                signal.channel_name,
                signal.status
            ])
    
    print(f"✅ Сигналы экспортированы в файл: {filename}")


def get_trading_summary():
    """Получает сводку для торговли"""
    storage = SignalStorage()
    signals = storage.load_from_json(limit=10)
    
    print("\n" + "="*80)
    print("💼 ТОРГОВАЯ СВОДКА (последние 10 сигналов)")
    print("="*80)
    
    for signal in signals:
        print(f"\n{signal.ticker} {signal.direction} {signal.leverage}x")
        print(f"  Вход: {signal.entry_price}")
        print(f"  Тейки: {' → '.join(map(str, signal.take_profits))}")
        print(f"  Стоп: {signal.stop_loss}")
        print(f"  Дата: {signal.date[:10]}")
        print("-"*80)


def main():
    """Главное меню"""
    while True:
        print("\n" + "="*80)
        print("🔍 МЕНЕДЖЕР ТОРГОВЫХ СИГНАЛОВ")
        print("="*80)
        print("1 - Просмотр сигналов")
        print("2 - Торговая сводка")
        print("3 - Статистика")
        print("0 - Выход")
        
        choice = input("\nВыберите действие: ").strip()
        
        if choice == "1":
            view_signals()
        elif choice == "2":
            get_trading_summary()
        elif choice == "3":
            storage = SignalStorage()
            stats = storage.get_stats()
            print(f"\n📊 СТАТИСТИКА:")
            print(f"  Всего: {stats.total_signals}")
            print(f"  LONG: {stats.long_signals}")
            print(f"  SHORT: {stats.short_signals}")
            print(f"  Тикеры: {', '.join(stats.unique_tickers)}")
        elif choice == "0":
            print("Выход...")
            break
        else:
            print("❌ Неверный выбор")


if __name__ == "__main__":
    main()

