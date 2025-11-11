# 📂 Структура проекта (обновлено)

## ✨ Чистая и организованная структура!

```
tg_bot/
│
├── 🚀 auto_trader.py          # ТОЧКА ВХОДА - главный файл!
├── 📄 README.md               # Документация
├── 📦 requirements.txt        # Зависимости
│
├── 📁 analytics/              # Аналитика и анализ
│   ├── analyze_signals.py    # Анализ эффективности сигналов
│   └── bybit_integration.py  # Проверка цен на Bybit
│
├── 📁 config/                 # Конфигурация
│   ├── __init__.py
│   └── settings.py           # Класс Settings
│
├── 📁 core/                   # Базовые классы
│   ├── __init__.py
│   ├── base_trader.py        # BaseTrader (ABC)
│   └── base_parser.py        # BaseParser (ABC)
│
├── 📁 data/                   # Файлы данных
│   ├── signals.json          # Сохраненные сигналы
│   └── orders_history.json   # История ордеров
│
├── 📁 docs/                   # Документация
│   ├── ARCHITECTURE.md       # Архитектура
│   ├── PROJECT_STRUCTURE.md  # Структура проекта
│   ├── QUICKSTART.md         # Быстрый старт
│   └── ...
│
├── 📁 models/                 # Модели данных
│   ├── __init__.py
│   ├── signal.py             # TradingSignal, SignalStats
│   └── order.py              # Order, OrderStatus
│
├── 📁 scripts/                # Вспомогательные скрипты
│   ├── check_ready.py        # Проверка готовности
│   ├── setup_env.py          # Настройка .env
│   ├── test_bybit_connection.py  # Тест API
│   ├── fetch_signals.py      # Сбор сигналов
│   ├── example_usage.py      # Примеры
│   └── view_signals.py       # Просмотр сигналов
│
├── 📁 storage/                # Хранилище данных
│   ├── __init__.py
│   └── signal_storage.py     # SignalStorage класс
│
├── 📁 telegram/               # Telegram модули
│   ├── __init__.py
│   └── signal_parser.py      # Парсинг сигналов
│
└── 📁 traders/                # Торговые модули
    ├── __init__.py
    ├── bybit_trader.py       # Торговля на Bybit
    └── order_manager.py      # Управление ордерами
```

---

## 🎯 Только необходимое в корне!

### В корне всего 3 файла:
1. **auto_trader.py** - точка входа 🚀
2. **README.md** - документация 📖
3. **requirements.txt** - зависимости 📦

### Всё остальное организовано по папкам!

---

## 📚 Импорты

### Из главного файла (auto_trader.py):

```python
from traders.bybit_trader import BybitTrader
from traders.order_manager import OrderManager
from telegram.signal_parser import SignalParser
from models.signal import TradingSignal
from config import Settings
```

### Или через модули:

```python
from traders import BybitTrader, OrderManager
from telegram import SignalParser
from models import TradingSignal, Order, OrderStatus
from storage import SignalStorage
from core import BaseTrader, BaseParser
```

---

## 🚀 Запуск

### Главная точка входа:
```bash
python auto_trader.py
```

### Вспомогательные скрипты:
```bash
# Проверка готовности
python scripts/check_ready.py

# Настройка
python scripts/setup_env.py

# Тест API
python scripts/test_bybit_connection.py

# Сбор сигналов
python scripts/fetch_signals.py

# Анализ
python analytics/analyze_signals.py
```

---

## 📊 Назначение папок

| Папка | Назначение | Примеры |
|-------|-----------|---------|
| **analytics/** | Аналитика и отчеты | analyze_signals.py |
| **config/** | Конфигурация | settings.py |
| **core/** | Базовые классы (ABC) | base_trader.py |
| **data/** | Файлы данных | signals.json |
| **docs/** | Документация | README, guides |
| **models/** | Модели данных | TradingSignal, Order |
| **scripts/** | Утилиты | check_ready.py |
| **storage/** | Работа с данными | signal_storage.py |
| **telegram/** | Telegram API | signal_parser.py |
| **traders/** | Торговля | bybit_trader.py |

---

## ✅ Что было сделано

### Удалены:
- ❌ Дубликаты файлов (check_ready.py, setup_env.py в корне)
- ❌ Старые файлы (main.py, signal_tracker.py)
- ❌ Ненужные файлы (config_example.txt, signal_report_*.json)
- ❌ Старая модель models.py (есть models/signal.py)

### Перемещены:
- ✅ bybit_trader.py → traders/
- ✅ order_manager.py → traders/
- ✅ signal_parser.py → telegram/
- ✅ storage.py → storage/signal_storage.py
- ✅ analyze_signals.py → analytics/
- ✅ fetch_signals.py → scripts/
- ✅ Вся документация → docs/
- ✅ README_NEW.md → README.md

### Обновлены:
- ✅ Импорты в auto_trader.py
- ✅ Импорты в модулях
- ✅ Пути к данным

---

## 🎨 Преимущества

✅ **Чистый корень** - только 3 файла!  
✅ **Понятная структура** - всё по папкам  
✅ **Легко найти** - логичная организация  
✅ **Модульность** - изолированные компоненты  
✅ **Масштабируемость** - легко добавлять новое  

---

## 📖 Документация

Вся документация в папке **docs/**:
- **ARCHITECTURE.md** - архитектура системы
- **PROJECT_STRUCTURE.md** - детальная структура
- **QUICKSTART.md** - быстрый старт
- **REFACTORING_COMPLETE.md** - описание рефакторинга

---

**Структура готова! Проект организован и чист! 🎉**


