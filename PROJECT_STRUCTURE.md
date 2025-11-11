# 🏗️ Структура проекта

## 📁 Организация кода

```
tg_bot/
├── 📦 core/                    # Базовые классы и интерфейсы
│   ├── __init__.py
│   ├── base_trader.py         # Базовый класс для трейдеров
│   └── base_parser.py         # Базовый класс для парсеров
│
├── 💱 traders/                 # Торговые модули
│   ├── __init__.py
│   ├── bybit_trader.py        # Торговля на Bybit (наследует BaseTrader)
│   └── order_manager.py       # Управление ордерами
│
├── 📱 telegram/                # Работа с Telegram
│   ├── __init__.py
│   ├── signal_parser.py       # Парсинг сигналов (наследует BaseParser)
│   └── monitor.py             # Мониторинг каналов
│
├── 📊 models/                  # Модели данных
│   ├── __init__.py
│   ├── signal.py              # TradingSignal, SignalStats
│   └── order.py               # Order, OrderStatus
│
├── 💾 storage/                 # Хранилище данных
│   ├── __init__.py
│   └── signal_storage.py      # Работа с JSON файлами
│
├── 📈 analytics/               # Аналитика и отчеты
│   ├── __init__.py
│   └── analyzer.py            # Анализ эффективности сигналов
│
├── 🛠️  scripts/                 # Вспомогательные скрипты
│   ├── __init__.py
│   ├── setup_env.py           # Настройка окружения
│   ├── test_bybit_connection.py  # Тест подключения
│   └── check_ready.py         # Проверка готовности
│
├── ⚙️  config/                  # Конфигурация
│   ├── __init__.py
│   └── settings.py            # Класс Settings для управления настройками
│
├── 📁 data/                    # Файлы данных
│   ├── signals.json           # Сохраненные сигналы
│   └── orders_history.json    # История ордеров
│
├── 🤖 auto_trader.py           # Главный файл автоматической торговли
├── 📄 requirements.txt         # Зависимости
├── 🔐 .env                     # Конфигурация (не в git)
└── 📚 README.md               # Документация
```

---

## 🎯 Принципы организации

### 1. **Разделение ответственности**
Каждый модуль отвечает за свою область:
- `core/` - базовая функциональность
- `traders/` - работа с биржами
- `telegram/` - работа с Telegram
- `models/` - структуры данных
- `storage/` - сохранение/загрузка
- `analytics/` - аналитика

### 2. **Базовые классы**
Используются абстрактные базовые классы:
- `BaseTrader` - для добавления новых бирж
- `BaseParser` - для парсеров из разных источников

### 3. **Модели данных**
Все данные представлены через dataclass:
- `TradingSignal` - торговый сигнал
- `Order` - ордер на бирже
- `Settings` - конфигурация

---

## 📦 Основные модули

### Core (Базовые классы)

#### `BaseTrader`
Абстрактный класс для торговли:
```python
from core import BaseTrader

class MyExchangeTrader(BaseTrader):
    def _get_base_url(self): ...
    def get_wallet_balance(self): ...
    def place_market_order(self): ...
```

#### `BaseParser`
Абстрактный класс для парсеров:
```python
from core import BaseParser

class MyParser(BaseParser):
    def parse_message(self, msg): ...
    def extract_signals_from_messages(self, messages): ...
```

---

### Models (Модели данных)

#### `TradingSignal`
Торговый сигнал:
```python
from models import TradingSignal

signal = TradingSignal(
    ticker="BTC",
    direction="LONG",
    leverage=25,
    ...
)
```

#### `Order`
Ордер на бирже:
```python
from models import Order, OrderStatus

order = Order(
    signal_id="123",
    symbol="BTCUSDT",
    side="Buy",
    status=OrderStatus.OPEN
)
```

---

### Config (Конфигурация)

#### `Settings`
Централизованные настройки:
```python
from config import Settings

settings = Settings.from_env()
print(settings.position_size_usdt)
print(settings.bybit_api_key)
```

---

### Traders (Торговля)

#### `BybitTrader`
Наследует `BaseTrader`:
```python
from traders import BybitTrader

trader = BybitTrader(testnet=False)
balance = trader.get_wallet_balance()
trader.place_market_order(...)
```

#### `OrderManager`
Управление ордерами:
```python
from traders import OrderManager

manager = OrderManager()
if not manager.is_signal_processed(signal_id):
    manager.add_order(...)
```

---

### Telegram (Telegram API)

#### `SignalParser`
Парсинг сигналов из сообщений:
```python
from telegram import SignalParser

parser = SignalParser()
signals = parser.extract_signals_from_messages(messages)
```

---

### Storage (Хранилище)

#### `SignalStorage`
Сохранение и загрузка:
```python
from storage import SignalStorage

storage = SignalStorage()
storage.save_to_json(signals)
signals = storage.load_from_json()
```

---

## 🚀 Использование

### Запуск автотрейдера
```bash
python auto_trader.py
```

### Тестирование
```bash
# Проверка подключения
python scripts/test_bybit_connection.py

# Проверка готовности
python scripts/check_ready.py
```

### Настройка
```bash
python scripts/setup_env.py
```

---

## 🔄 Добавление новой биржи

1. Создайте класс, наследующий `BaseTrader`:
```python
from core import BaseTrader

class BinanceTrader(BaseTrader):
    def _get_base_url(self):
        return "https://api.binance.com"
    
    def get_wallet_balance(self):
        # Ваша реализация
        pass
    
    def place_market_order(self, ...):
        # Ваша реализация
        pass
```

2. Сохраните в `traders/binance_trader.py`

3. Добавьте в `traders/__init__.py`:
```python
from .binance_trader import BinanceTrader
```

---

## 📊 Добавление нового парсера

1. Создайте класс, наследующий `BaseParser`:
```python
from core import BaseParser

class MyChannelParser(BaseParser):
    def parse_message(self, message):
        # Парсинг сообщения
        return signal
    
    def extract_signals_from_messages(self, messages):
        # Обработка списка
        return signals
```

2. Сохраните в `telegram/my_parser.py`

---

## 🎨 Преимущества новой структуры

✅ **Модульность** - каждый компонент изолирован
✅ **Расширяемость** - легко добавить новую биржу/парсер
✅ **Читаемость** - понятная организация
✅ **Тестируемость** - каждый модуль можно тестировать отдельно
✅ **Масштабируемость** - проект готов к росту
✅ **Поддерживаемость** - легко найти нужный код

---

## 📝 Миграция старого кода

Старые файлы сохранены в корне для обратной совместимости.
Новый код использует импорты из модулей:

```python
# Старый способ
from bybit_trader import BybitTrader

# Новый способ
from traders import BybitTrader
```

---

## 🔗 Зависимости между модулями

```
auto_trader.py
    ↓
    ├─→ config.Settings
    ├─→ traders.BybitTrader
    ├─→ traders.OrderManager
    ├─→ telegram.SignalParser
    └─→ models.TradingSignal
```

---

**Структура готова к использованию! 🎉**



