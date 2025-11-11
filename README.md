# 🤖 Crypto Trading Bot - Bybit + Telegram

Автоматический торговый бот для Bybit, который мониторит Telegram каналы с торговыми сигналами и автоматически выставляет ордера.

## 📋 Возможности

- ✅ Автоматический мониторинг Telegram каналов
- ✅ Парсинг торговых сигналов (LONG/SHORT)
- ✅ Автоматическое выставление ордеров на Bybit
- ✅ Поддержка Take Profit и Stop Loss
- ✅ Управление позициями с плечом
- ✅ Отслеживание истории сделок
- ✅ Защита от дублирования ордеров
- ✅ Работа с testnet и mainnet

## 🚀 Быстрый старт

### 1. Клонирование репозитория

```bash
git clone https://github.com/ARKushnir/tg_bot.git
cd tg_bot
```

### 2. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 3. Настройка

Создайте файл `.env` на основе `.env.example`:

```bash
cp .env.example .env
```

Заполните `.env` своими данными:

```env
# Bybit API ключи (получить на bybit.com → API)
BYBIT_API_KEY=ваш_api_ключ
BYBIT_API_SECRET=ваш_api_секрет
BYBIT_TESTNET=true  # true для testnet, false для mainnet

# Telegram API (получить на https://my.telegram.org/)
API_ID=ваш_api_id
API_HASH=ваш_api_hash
PHONE_NUMBER=+79991234567

# Канал для мониторинга
CHANNEL_LINK=https://t.me/ваш_канал
```

### 4. Запуск бота

```bash
python auto_trader.py
```

## 📁 Структура проекта

```
tg_bot/
├── auto_trader.py          # Главный файл бота
├── traders/
│   ├── bybit_trader.py     # API Bybit
│   └── order_manager.py    # Управление ордерами
├── telegram/
│   └── signal_parser.py    # Парсинг сигналов
├── models/
│   ├── signal.py           # Модель сигнала
│   └── order.py            # Модель ордера
├── core/
│   └── base_trader.py      # Базовый класс трейдера
├── requirements.txt        # Зависимости
└── .env.example            # Пример конфигурации
```

## 🔑 Где получить API ключи

### Bybit API

1. Зарегистрируйтесь на [bybit.com](https://www.bybit.com/) или [testnet.bybit.com](https://testnet.bybit.com/)
2. Перейдите в **API Management**
3. Создайте новый ключ с правами:
   - ✅ Read-Write
   - ✅ Contract Trading
   - ✅ Wallet

### Telegram API

1. Перейдите на [my.telegram.org](https://my.telegram.org/)
2. Войдите с вашим номером телефона
3. Выберите **API development tools**
4. Создайте новое приложение
5. Скопируйте `api_id` и `api_hash`

## ⚙️ Настройки торговли

В файле `.env` можно настроить:

```env
POSITION_SIZE_PERCENT=1.0   # Размер позиции (% от депозита)
MAX_POSITIONS=3             # Максимум одновременных позиций
```

## 📊 Статистика

Просмотр статистики ордеров:

```bash
python show_statistics.py
```

## 🛠️ Дополнительные скрипты

- `test_bot_state.py` - Проверка состояния бота
- `update_tp.py` - Ручное обновление тейк-профита
- `show_statistics.py` - Детальная статистика

## ⚠️ Важно

- 🔐 **Никогда не публикуйте файл `.env`** с вашими ключами!
- 💰 Начните с **testnet** для тестирования
- 📈 Используйте **небольшой размер позиции** (1-2%)
- 🛑 Всегда устанавливайте **Stop Loss**

## 📝 TODO

- [ ] Миграция на PostgreSQL
- [ ] Telegram бот для управления
- [ ] Веб-дашборд (FastAPI)
- [ ] Webhooks от Bybit
- [ ] Бэктестинг стратегии

## 📄 Лицензия

MIT

## 👤 Автор

[ARKushnir](https://github.com/ARKushnir)

---

⭐ Если проект был полезен, поставьте звезду!
