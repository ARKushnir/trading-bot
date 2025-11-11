# 🤖 Telegram Trading Bot - Автоматическая торговля на Bybit

Профессиональный бот для автоматической торговли на основе сигналов из Telegram каналов.

## ✨ Возможности

- 📱 **Мониторинг Telegram каналов** - автоматический сбор торговых сигналов
- 💱 **Торговля на Bybit** - автоматическое выставление ордеров
- 🎯 **TP/SL управление** - автоматические тейк-профиты и стоп-лоссы
- 📊 **Аналитика** - статистика эффективности сигналов
- 🛡️ **Риск-менеджмент** - контроль размера позиций и количества сделок
- 🏗️ **Модульная архитектура** - легко расширяемая структура

---

## 🏗️ Архитектура проекта

```
tg_bot/
├── core/           # Базовые классы (BaseTrader, BaseParser)
├── traders/        # Модули торговли (BybitTrader, OrderManager)
├── telegram/       # Работа с Telegram (SignalParser, Monitor)
├── models/         # Модели данных (TradingSignal, Order)
├── storage/        # Хранилище (SignalStorage)
├── analytics/      # Аналитика сигналов
├── scripts/        # Вспомогательные скрипты
├── config/         # Конфигурация (Settings)
└── data/           # Данные (signals.json, orders.json)
```

Подробнее: [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)

---

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Настройка API ключей

Создайте файл `.env`:

```env
# Telegram API
API_ID=your_api_id
API_HASH=your_api_hash
PHONE_NUMBER=+1234567890
CHANNEL_LINK=https://t.me/investcoin4

# Bybit API
BYBIT_API_KEY=your_api_key
BYBIT_API_SECRET=your_api_secret
BYBIT_TESTNET=false

# Trading параметры
POSITION_SIZE_USDT=2
MAX_POSITIONS=1
```

Или используйте скрипт:

```bash
python scripts/setup_env.py
```

### 3. Проверка подключения

```bash
python scripts/check_ready.py
```

### 4. Запуск автотрейдера

```bash
python auto_trader.py
```

---

## 📚 Документация

### Основные документы

- 📖 [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) - Структура проекта
- 🚀 [QUICKSTART.md](QUICKSTART.md) - Быстрый старт
- 🤖 [README_AUTOTRADER.md](README_AUTOTRADER.md) - Автотрейдер
- ⚙️ [SETUP_TRADING.md](SETUP_TRADING.md) - Настройка торговли

### Модули

#### Core (Базовые классы)

```python
from core import BaseTrader, BaseParser

# BaseTrader - базовый класс для бирж
# BaseParser - базовый класс для парсеров
```

#### Models (Модели данных)

```python
from models import TradingSignal, Order, OrderStatus

signal = TradingSignal(
    ticker="BTC",
    direction="LONG",
    leverage=25,
    ...
)
```

#### Config (Конфигурация)

```python
from config import Settings

settings = Settings.from_env()
print(settings.position_size_usdt)
```

#### Traders (Торговля)

```python
from traders import BybitTrader, OrderManager

trader = BybitTrader(testnet=False)
balance = trader.get_wallet_balance()

manager = OrderManager()
manager.add_order(...)
```

---

## 🎯 Как это работает

### 1. Мониторинг Telegram

Бот проверяет канал каждые N секунд и парсит новые сообщения:

```python
# telegram/signal_parser.py
signals = parser.extract_signals_from_messages(messages)
```

### 2. Обработка сигнала

Проверяет:
- ✅ Не был ли уже обработан
- ✅ Не превышен ли лимит позиций
- ✅ Достаточно ли баланса

### 3. Выставление ордера

```python
# traders/bybit_trader.py
order = trader.place_market_order(
    symbol="BTCUSDT",
    side="Buy",
    qty=0.1,
    take_profit=52000,
    stop_loss=49000,
    leverage=25
)
```

### 4. Сохранение истории

```python
# traders/order_manager.py
manager.add_order(
    signal_id=signal.message_id,
    order_id=order['orderId'],
    ...
)
```

---

## 📊 Аналитика

### Просмотр статистики сигналов

```bash
python analyze_signals.py
```

Результат:
```
📊 ИТОГОВАЯ СТАТИСТИКА
✅ Прибыльных: 18 (69.2%)
❌ Убыточных: 3 (11.5%)
💰 Общий результат: +1922.10%
```

### Сбор новых сигналов

```bash
python fetch_signals.py
```

---

## ⚙️ Конфигурация

### Параметры в .env

| Параметр | Описание | Пример |
|----------|----------|--------|
| `POSITION_SIZE_USDT` | Размер позиции в USDT | 2 |
| `MAX_POSITIONS` | Макс. одновременных позиций | 1 |
| `CHECK_INTERVAL` | Интервал проверки (сек) | 10 |
| `BYBIT_TESTNET` | Использовать testnet | false |

### Изменение параметров

Отредактируйте `.env` и перезапустите бота:

```bash
nano .env
python auto_trader.py
```

---

## 🛡️ Безопасность

### Риск-менеджмент

- ✅ Фиксированный размер позиции
- ✅ Лимит открытых позиций
- ✅ Автоматические стоп-лоссы
- ✅ Проверка баланса перед ордером

### Рекомендации

1. **Начните с малых сумм** - протестируйте
2. **Используйте стоп-лоссы** - всегда включены
3. **Следите за балансом** - регулярно проверяйте
4. **Не рискуйте всем** - диверсифицируйте

---

## 🔧 Вспомогательные скрипты

### scripts/setup_env.py
Настройка окружения и API ключей

### scripts/check_ready.py
Проверка готовности системы к работе

### scripts/test_bybit_connection.py
Тест подключения к Bybit API

---

## 📈 Расширение функциональности

### Добавление новой биржи

1. Создайте класс, наследующий `BaseTrader`:

```python
# traders/binance_trader.py
from core import BaseTrader

class BinanceTrader(BaseTrader):
    def _get_base_url(self):
        return "https://api.binance.com"
    
    def get_wallet_balance(self):
        # Ваша реализация
        pass
```

2. Используйте:

```python
from traders.binance_trader import BinanceTrader

trader = BinanceTrader(api_key, api_secret)
```

### Добавление нового парсера

1. Создайте класс, наследующий `BaseParser`:

```python
# telegram/my_parser.py
from core import BaseParser

class MyParser(BaseParser):
    def parse_message(self, message):
        # Ваша логика
        return signal
```

---

## 🐛 Отладка

### Проблемы с подключением

```bash
python scripts/test_bybit_connection.py
```

### Просмотр логов

Бот выводит детальную информацию:
- ✅ Успешные операции
- ⚠️ Предупреждения
- ❌ Ошибки

---

## 📦 Зависимости

```
telethon>=1.24.0
requests>=2.28.0
python-dotenv>=0.19.0
```

---

## 📞 Поддержка

- 📖 Документация в директории проекта
- 🐛 Issues на GitHub
- 💬 Telegram сообщество

---

## ⚖️ Disclaimer

**⚠️ ВАЖНО:**

Этот бот предназначен только для образовательных целей. Торговля криптовалютой связана с высоким риском. Используйте бота на свой страх и риск. Автор не несет ответственности за потерю средств.

- ✅ Всегда тестируйте на testnet
- ✅ Используйте только средства, которые готовы потерять
- ✅ Изучите риски перед использованием

---

## 📊 Статистика канала INVESTCOIN

По анализу 26 сигналов:
- **Винрейт**: 69.2%
- **Средняя прибыль**: +73.93% на сигнал
- **Общая прибыль**: +1922.10%

---

## 🎉 Готово к использованию!

```bash
python auto_trader.py
```

**Happy Trading! 🚀📈💰**



