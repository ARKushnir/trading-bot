from dataclasses import dataclass, asdict
from typing import List, Optional
from datetime import datetime
import json


@dataclass
class TradingSignal:
    """Структура данных для торгового сигнала"""
    
    # Основные параметры
    ticker: str                      # Тикер монеты (BTC, ETH, SOL и т.д.)
    direction: str                   # Направление (LONG/SHORT)
    leverage: int                    # Плечо (25x -> 25)
    
    # Цены
    entry_price: Optional[str]       # Точка входа ("по рынку" или цена)
    take_profits: List[float]        # Список целевых цен (тейков)
    stop_loss: float                 # Стоп-лосс
    
    # Метаданные
    message_id: int                  # ID сообщения в Telegram
    channel_name: str                # Название канала
    sender_id: int                   # ID отправителя
    sender_username: Optional[str]   # Username отправителя
    date: str                        # Дата и время сигнала
    original_text: str               # Оригинальный текст сообщения
    
    # Статус (для отслеживания выполнения)
    status: str = "new"              # new, active, completed, stopped
    created_at: str = None           # Время создания записи
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        """Преобразует объект в словарь"""
        return asdict(self)
    
    def to_json(self) -> str:
        """Преобразует объект в JSON строку"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)
    
    @classmethod
    def from_dict(cls, data: dict):
        """Создает объект из словаря"""
        return cls(**data)
    
    def __str__(self) -> str:
        """Красивый вывод сигнала"""
        return f"""
🎯 Торговый сигнал #{self.ticker}
━━━━━━━━━━━━━━━━━━━━━━━━
📊 Тикер: {self.ticker}
📈 Направление: {self.direction}
⚡️ Плечо: {self.leverage}x
💰 Вход: {self.entry_price}
✅ Тейки: {', '.join(map(str, self.take_profits))}
❌ Стоп-лосс: {self.stop_loss}
🕐 Дата: {self.date}
📱 Канал: {self.channel_name}
━━━━━━━━━━━━━━━━━━━━━━━━
        """.strip()


@dataclass
class SignalStats:
    """Статистика по сигналам"""
    total_signals: int = 0
    long_signals: int = 0
    short_signals: int = 0
    unique_tickers: List[str] = None
    
    def __post_init__(self):
        if self.unique_tickers is None:
            self.unique_tickers = []
    
    def to_dict(self) -> dict:
        return asdict(self)


