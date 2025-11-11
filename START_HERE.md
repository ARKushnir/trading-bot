# 🚀 Быстрый старт

## ✨ Проект готов к использованию!

---

## 📂 Структура проекта

```
tg_bot/
├── 🚀 auto_trader.py       # ← ЗАПУСКАЙТЕ ЭТОТ ФАЙЛ!
├── 📄 README.md            # Полная документация
├── 📦 requirements.txt     # Зависимости
│
├── 📁 analytics/           # Аналитика сигналов
├── 📁 config/              # Конфигурация (Settings)
├── 📁 core/                # Базовые классы
├── 📁 data/                # Данные (signals.json)
├── 📁 docs/                # Документация
├── 📁 models/              # Модели (TradingSignal, Order)
├── 📁 scripts/             # Утилиты
├── 📁 storage/             # Хранилище данных
├── 📁 telegram/            # Telegram API
└── 📁 traders/             # Торговля на биржах
```

---

## 🎯 Точка входа

### Главный файл:
```bash
python auto_trader.py
```

Этот файл:
- ✅ Подключается к Telegram
- ✅ Мониторит канал INVESTCOIN
- ✅ Парсит торговые сигналы
- ✅ Автоматически выставляет ордера на Bybit
- ✅ Устанавливает TP и SL

---

## ⚙️ Настройка

### 1. Установите зависимости:
```bash
pip install -r requirements.txt
```

### 2. Настройте API ключи:
```bash
python scripts/setup_env.py
```

Или создайте `.env` вручную:
```env
# Telegram
API_ID=your_api_id
API_HASH=your_api_hash
PHONE_NUMBER=+1234567890

# Bybit
BYBIT_API_KEY=your_key
BYBIT_API_SECRET=your_secret
BYBIT_TESTNET=false

# Trading
POSITION_SIZE_PERCENT=1.0  # 1% от депозита
MAX_POSITIONS=3
```

### 3. Проверьте готовность:
```bash
python scripts/check_ready.py
```

### 4. Запустите!
```bash
python auto_trader.py
```

---

## 🛠️ Полезные команды

```bash
# Проверка подключения к Bybit
python scripts/test_bybit_connection.py

# Сбор сигналов из Telegram (без торговли)
python scripts/fetch_signals.py

# Анализ эффективности сигналов
python analytics/analyze_signals.py

# Просмотр сохраненных сигналов
python scripts/view_signals.py
```

---

## 📚 Документация

Вся документация в папке **docs/**:

- **README.md** (корень) - главная документация
- **docs/PROJECT_STRUCTURE.md** - детальная структура
- **docs/ARCHITECTURE.md** - архитектура системы
- **docs/QUICKSTART.md** - быстрый старт
- **docs/STRUCTURE.md** - текущая структура

---

## 🎨 Модульная архитектура

### Добавить новую биржу:
```python
from core import BaseTrader

class MyExchangeTrader(BaseTrader):
    # Реализуйте методы
    pass
```

### Добавить новый парсер:
```python
from core import BaseParser

class MyParser(BaseParser):
    # Реализуйте методы
    pass
```

---

## ⚡ Быстрый тест

```bash
# 1. Проверка
python scripts/check_ready.py

# 2. Запуск
python auto_trader.py
```

---

## 📊 Статистика канала

По анализу 26 сигналов из INVESTCOIN:
- **Винрейт**: 69.2% ✅
- **Средняя прибыль**: +73.93% 💰
- **Общая прибыль**: +1922.10% 🚀

---

## 🛡️ Безопасность

- ✅ API ключи в `.env` (не в git)
- ✅ Фиксированный размер позиций
- ✅ Лимит открытых позиций
- ✅ Автоматические стоп-лоссы
- ✅ Проверка баланса перед ордером

---

## ⛔ Остановка

Нажмите `Ctrl+C` для безопасной остановки бота.

---

## 🆘 Проблемы?

1. **Ошибка API ключей** → Проверьте `.env`
2. **Нет подключения** → `python scripts/test_bybit_connection.py`
3. **Недостаточно баланса** → Пополните или уменьшите `POSITION_SIZE_USDT`

---

## 📞 Помощь

Смотрите документацию в:
- `README.md` - главная документация
- `docs/` - детальные гайды

---

**Готово к запуску! 🎉**

```bash
python auto_trader.py
```

**Happy Trading! 🚀📈💰**

