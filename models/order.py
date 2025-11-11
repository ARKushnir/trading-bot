"""
Модели для ордеров и позиций
"""
from dataclasses import dataclass, asdict
from typing import Optional, List
from datetime import datetime
from enum import Enum


class OrderStatus(Enum):
    """Статусы ордера"""
    PENDING = "pending"
    OPEN = "open"
    CLOSED = "closed"
    TP_HIT = "tp_hit"
    SL_HIT = "sl_hit"
    CANCELLED = "cancelled"
    ERROR = "error"


@dataclass
class Order:
    """Модель ордера"""
    
    # Идентификаторы
    signal_id: str                    # ID сигнала из Telegram
    order_id: Optional[str] = None    # ID ордера от биржи
    
    # Параметры ордера
    symbol: str = None                # Тикер (BTCUSDT)
    side: str = None                  # Buy/Sell
    qty: float = None                 # Количество
    leverage: int = None              # Плечо
    
    # Цены
    entry_price: float = None         # Цена входа
    current_price: float = None       # Текущая цена
    exit_price: Optional[float] = None  # Цена выхода
    
    # TP/SL
    take_profits: List[float] = None  # Список тейк-профитов
    stop_loss: float = None           # Стоп-лосс
    tp_reached: Optional[int] = None  # Какой TP достигнут (1, 2, 3)
    
    # Результаты
    pnl: Optional[float] = None       # Прибыль/убыток в USDT
    pnl_percent: Optional[float] = None  # Прибыль/убыток в %
    
    # Статус
    status: OrderStatus = OrderStatus.PENDING
    
    # Метаданные
    signal_data: Optional[dict] = None  # Полные данные сигнала
    created_at: str = None            # Время создания
    updated_at: Optional[str] = None  # Время обновления
    closed_at: Optional[str] = None   # Время закрытия
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
        
        if self.take_profits is None:
            self.take_profits = []
        
        # Конвертируем строку в Enum если нужно
        if isinstance(self.status, str):
            self.status = OrderStatus(self.status)
    
    def to_dict(self) -> dict:
        """Преобразует в словарь"""
        data = asdict(self)
        data['status'] = self.status.value
        return data
    
    def update_status(self, new_status: OrderStatus):
        """Обновляет статус"""
        self.status = new_status
        self.updated_at = datetime.now().isoformat()
        
        if new_status in [OrderStatus.CLOSED, OrderStatus.TP_HIT, 
                         OrderStatus.SL_HIT, OrderStatus.CANCELLED]:
            self.closed_at = datetime.now().isoformat()
    
    def calculate_pnl(self, exit_price: Optional[float] = None):
        """Рассчитывает PnL"""
        if not self.entry_price:
            return
        
        price = exit_price or self.current_price or self.entry_price
        
        if self.side == "Buy":
            pnl_percent = ((price - self.entry_price) / self.entry_price) * 100
        else:  # Sell
            pnl_percent = ((self.entry_price - price) / self.entry_price) * 100
        
        self.pnl_percent = pnl_percent
        
        # С учетом плеча
        if self.leverage:
            self.pnl = pnl_percent * self.leverage
        else:
            self.pnl = pnl_percent
    
    def __str__(self) -> str:
        """Красивый вывод"""
        status_emoji = {
            OrderStatus.PENDING: "⏳",
            OrderStatus.OPEN: "🔓",
            OrderStatus.CLOSED: "✅",
            OrderStatus.TP_HIT: "🎯",
            OrderStatus.SL_HIT: "❌",
            OrderStatus.CANCELLED: "⛔",
            OrderStatus.ERROR: "🚫"
        }
        
        emoji = status_emoji.get(self.status, "")
        
        return f"""
{emoji} Ордер #{self.order_id or 'N/A'}
━━━━━━━━━━━━━━━━━━━━━━━━
📊 {self.symbol} {self.side} x{self.leverage}
💰 Вход: ${self.entry_price:.4f}
💹 Текущая: ${self.current_price:.4f if self.current_price else 0}
📈 PnL: {self.pnl:+.2f}% ({self.pnl_percent:+.2f}%)
🎯 Статус: {self.status.value}
━━━━━━━━━━━━━━━━━━━━━━━━
        """.strip()



