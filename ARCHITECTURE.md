# 🏛️ Архитектура проекта

## 📐 Общая схема

```
┌─────────────────────────────────────────────────────────────┐
│                      AUTO TRADER                             │
│                     (auto_trader.py)                         │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
┌───────▼──────┐ ┌──▼──────┐ ┌──▼──────────┐
│   Config     │ │ Telegram│ │   Traders   │
│  (Settings)  │ │ (Parser)│ │  (Bybit)    │
└──────────────┘ └─────┬───┘ └──────┬──────┘
                       │            │
                ┌──────▼──────┐ ┌──▼──────┐
                │   Models    │ │ Storage │
                │  (Signal)   │ │ (JSON)  │
                └─────────────┘ └─────────┘
```

---

## 🔄 Поток данных

### 1. Получение сигнала

```
Telegram Channel
     ↓
Monitor (каждые 10 сек)
     ↓
SignalParser.parse_message()
     ↓
TradingSignal (модель)
     ↓
OrderManager.is_signal_processed()?
     ↓
[Да] → Пропустить
[Нет] → Продолжить
```

### 2. Обработка сигнала

```
AutoTrader.process_signal()
     ↓
Проверка лимитов
     ↓
Проверка баланса
     ↓
Расчет размера позиции
     ↓
BybitTrader.place_market_order()
     ↓
Установка TP/SL
     ↓
OrderManager.add_order()
     ↓
Сохранение в orders_history.json
```

### 3. Управление позицией

```
Order создан
     ↓
[Цена достигла TP] → Закрыть с прибылью
[Цена достигла SL] → Закрыть с убытком
[Ручное закрытие]  → Обновить статус
```

---

## 🎯 Классы и их взаимодействие

### Core Layer (Абстракции)

```python
BaseTrader (ABC)
  ├── abstract: get_wallet_balance()
  ├── abstract: get_positions()
  ├── abstract: place_market_order()
  └── concrete: calculate_position_size()
       ↓
  BybitTrader (implements)
       ↓
  BinanceTrader (future)
```

```python
BaseParser (ABC)
  ├── abstract: parse_message()
  ├── abstract: extract_signals_from_messages()
  └── static: clean_text(), is_valid_signal()
       ↓
  SignalParser (implements)
       ↓
  CustomParser (future)
```

### Models Layer (Данные)

```python
@dataclass TradingSignal
  - ticker: str
  - direction: str
  - leverage: int
  - take_profits: List[float]
  - stop_loss: float
  + to_dict()
  + to_json()
  + from_dict()
```

```python
@dataclass Order
  - signal_id: str
  - order_id: str
  - symbol: str
  - status: OrderStatus (Enum)
  + calculate_pnl()
  + update_status()
```

### Business Logic Layer

```python
AutoTrader
  - trader: BybitTrader
  - order_manager: OrderManager
  - settings: Settings
  + process_signal(signal)
  + monitor_channel()
  + show_status()
```

```python
OrderManager
  - orders: List[Order]
  + is_signal_processed(id)
  + add_order(...)
  + update_order_status(...)
  + get_statistics()
```

---

## 🔌 Интерфейсы и контракты

### ITrader Interface

```python
class ITrader(Protocol):
    def get_wallet_balance(self) -> Dict[str, Any]: ...
    def get_positions(self, symbol: Optional[str]) -> Dict[str, Any]: ...
    def place_market_order(...) -> Dict[str, Any]: ...
    def set_leverage(symbol: str, leverage: int) -> Dict[str, Any]: ...
    def get_current_price(symbol: str) -> Dict[str, Any]: ...
```

### IParser Interface

```python
class IParser(Protocol):
    def parse_message(self, message: Any) -> TradingSignal: ...
    def extract_signals_from_messages(messages: List) -> List[TradingSignal]: ...
```

### IStorage Interface

```python
class IStorage(Protocol):
    def save(self, data: Any) -> bool: ...
    def load(self, limit: Optional[int]) -> List[Any]: ...
    def get_stats(self) -> Dict[str, Any]: ...
```

---

## 📦 Модули и зависимости

### Граф зависимостей

```
auto_trader.py
    ↓
    ├─→ config.Settings
    │      ↓
    │      └─→ os.getenv()
    │
    ├─→ traders.BybitTrader (BaseTrader)
    │      ↓
    │      ├─→ core.BaseTrader
    │      ├─→ requests
    │      └─→ hmac, hashlib
    │
    ├─→ traders.OrderManager
    │      ↓
    │      ├─→ models.Order
    │      └─→ json (storage)
    │
    ├─→ telegram.SignalParser (BaseParser)
    │      ↓
    │      ├─→ core.BaseParser
    │      ├─→ models.TradingSignal
    │      └─→ re (regex)
    │
    └─→ telethon.TelegramClient
           ↓
           └─→ Telegram API
```

### Внешние зависимости

```
telethon        → Telegram API
requests        → HTTP для Bybit
python-dotenv   → Чтение .env
dataclasses     → Модели данных
asyncio         → Асинхронность
```

---

## 🔐 Безопасность

### Уровни доступа

```
┌─────────────────────────────────┐
│          USER LEVEL             │
│  (auto_trader.py, scripts/)     │
├─────────────────────────────────┤
│        BUSINESS LOGIC           │
│    (traders/, telegram/)        │
├─────────────────────────────────┤
│          CORE LAYER             │
│     (core/, models/)            │
├─────────────────────────────────┤
│         DATA LAYER              │
│    (storage/, data/)            │
└─────────────────────────────────┘
```

### Защита API ключей

```
.env файл (ignored by git)
    ↓
os.getenv()
    ↓
Settings.from_env()
    ↓
[Используются в памяти]
    ↓
[Не логируются, не выводятся]
```

---

## ⚡ Производительность

### Оптимизации

1. **Кеширование**:
   - Цены кешируются на короткое время
   - Позиции обновляются по запросу

2. **Асинхронность**:
   - Telegram мониторинг - async
   - Множественные запросы - параллельно

3. **Ленивая загрузка**:
   - Данные загружаются по требованию
   - История ограничена лимитом

### Метрики

```
Проверка канала:    ~1-2 сек
Парсинг сообщения:  ~0.01 сек
API запрос Bybit:   ~0.5-1 сек
Выставление ордера: ~1-2 сек
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Общее время:        ~3-6 сек
```

---

## 🧪 Тестирование

### Структура тестов

```
tests/
├── unit/
│   ├── test_bybit_trader.py
│   ├── test_signal_parser.py
│   └── test_order_manager.py
├── integration/
│   ├── test_telegram_flow.py
│   └── test_trading_flow.py
└── e2e/
    └── test_full_cycle.py
```

### Моки и заглушки

```python
# Мок Bybit API
class MockBybitTrader(BaseTrader):
    def place_market_order(...):
        return {"success": True, "orderId": "mock_123"}

# Мок Telegram
class MockTelegramClient:
    async def iter_messages(...):
        yield mock_message
```

---

## 🚀 Развертывание

### Development

```bash
git clone repo
pip install -r requirements.txt
cp .env.example .env
# Edit .env
python auto_trader.py
```

### Production

```bash
# На VPS
git clone repo
pip install -r requirements.txt
nano .env
# Настроить .env
python auto_trader.py &
# Или через systemd service
```

### Docker (future)

```dockerfile
FROM python:3.10
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "auto_trader.py"]
```

---

## 📊 Мониторинг

### Логирование

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
logger.info("Order placed: {}", order_id)
```

### Метрики

```python
# Собирать метрики
metrics = {
    "orders_total": 100,
    "orders_success": 85,
    "orders_failed": 15,
    "avg_pnl": +73.5,
    "uptime": "24h"
}
```

---

## 🔄 Жизненный цикл

```
Запуск
  ↓
Инициализация компонентов
  ↓
Подключение к Telegram
  ↓
Подключение к Bybit
  ↓
[MAIN LOOP]
  ├─ Проверка новых сообщений
  ├─ Парсинг сигналов
  ├─ Обработка сигналов
  ├─ Выставление ордеров
  └─ Сохранение истории
  ↓
[Ctrl+C]
  ↓
Отключение от Telegram
  ↓
Сохранение данных
  ↓
Завершение
```

---

**Архитектура готова к масштабированию! 🏗️**



