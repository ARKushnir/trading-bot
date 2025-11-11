"""
Пример использования библиотеки для работы с торговыми сигналами
"""

from storage import SignalStorage
from models import TradingSignal

# Инициализация хранилища
storage = SignalStorage()

# =====================================================
# ПРИМЕР 1: Получение статистики
# =====================================================
print("="*80)
print("ПРИМЕР 1: Статистика по всем сигналам")
print("="*80)

stats = storage.get_stats()
print(f"Всего сигналов: {stats.total_signals}")
print(f"LONG сигналов: {stats.long_signals}")
print(f"SHORT сигналов: {stats.short_signals}")
print(f"Уникальных тикеров: {len(stats.unique_tickers)}")
print(f"Тикеры: {', '.join(stats.unique_tickers)}")

# =====================================================
# ПРИМЕР 2: Получение последних сигналов
# =====================================================
print("\n" + "="*80)
print("ПРИМЕР 2: Последние 5 сигналов")
print("="*80)

signals = storage.load_from_json(limit=5)
for i, signal in enumerate(signals, 1):
    print(f"\n{i}. {signal.ticker} {signal.direction} {signal.leverage}x")
    print(f"   Вход: {signal.entry_price}")
    print(f"   Тейки: {', '.join(map(str, signal.take_profits))}")
    print(f"   Стоп: {signal.stop_loss}")
    print(f"   Дата: {signal.date}")

# =====================================================
# ПРИМЕР 3: Фильтрация по тикеру
# =====================================================
print("\n" + "="*80)
print("ПРИМЕР 3: Все сигналы по SOL")
print("="*80)

sol_signals = storage.get_signals_by_ticker("SOL")
print(f"Найдено SOL сигналов: {len(sol_signals)}")

for signal in sol_signals:
    print(f"\n{signal.direction} {signal.leverage}x")
    print(f"Вход: {signal.entry_price}")
    print(f"Тейки: {', '.join(map(str, signal.take_profits))}")
    print(f"Стоп: {signal.stop_loss}")
    print(f"Дата: {signal.date[:10]}")

# =====================================================
# ПРИМЕР 4: Работа с JSON
# =====================================================
print("\n" + "="*80)
print("ПРИМЕР 4: Загрузка из JSON")
print("="*80)

json_signals = storage.load_from_json()
print(f"Загружено из JSON: {len(json_signals)} сигналов")

# Пример доступа к данным
if json_signals:
    signal = json_signals[0]
    print(f"\nПервый сигнал:")
    print(f"Тикер: {signal.ticker}")
    print(f"Направление: {signal.direction}")
    print(f"Плечо: {signal.leverage}x")

# =====================================================
# ПРИМЕР 5: Создание пользовательского фильтра
# =====================================================
print("\n" + "="*80)
print("ПРИМЕР 5: Фильтры и анализ")
print("="*80)

all_signals = storage.load_from_json()

# Только LONG сигналы
long_signals = [s for s in all_signals if s.direction == "LONG"]
print(f"LONG сигналов: {len(long_signals)}")

# Только SHORT сигналы
short_signals = [s for s in all_signals if s.direction == "SHORT"]
print(f"SHORT сигналов: {len(short_signals)}")

# Сигналы с высоким плечом (>20x)
high_leverage = [s for s in all_signals if s.leverage > 20]
print(f"Сигналов с плечом >20x: {len(high_leverage)}")

# Группировка по тикерам
from collections import Counter
ticker_counts = Counter([s.ticker for s in all_signals])
print(f"\nТоп-3 популярных тикера:")
for ticker, count in ticker_counts.most_common(3):
    print(f"  {ticker}: {count} сигналов")

# =====================================================
# ПРИМЕР 6: Подготовка данных для торговли
# =====================================================
print("\n" + "="*80)
print("ПРИМЕР 6: Готовые данные для торговли")
print("="*80)

latest_signals = storage.load_from_json(limit=3)
print("Последние 3 сигнала для копирования:\n")

for signal in latest_signals:
    # Формат для копирования в биржу
    print(f"Монета: {signal.ticker}")
    print(f"Направление: {signal.direction}")
    print(f"Плечо: {signal.leverage}x")
    print(f"Вход: {signal.entry_price}")
    
    if signal.take_profits:
        print(f"TP1: {signal.take_profits[0] if len(signal.take_profits) > 0 else 'N/A'}")
        print(f"TP2: {signal.take_profits[1] if len(signal.take_profits) > 1 else 'N/A'}")
        print(f"TP3: {signal.take_profits[2] if len(signal.take_profits) > 2 else 'N/A'}")
    
    print(f"SL: {signal.stop_loss}")
    print("-" * 40)

print("\n" + "="*80)
print("✅ Примеры выполнены успешно!")
print("="*80)

