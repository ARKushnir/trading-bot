"""
Базовый класс для всех трейдеров
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional


class BaseTrader(ABC):
    """Абстрактный базовый класс для трейдеров на различных биржах"""
    
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        """
        Инициализация трейдера
        
        Args:
            api_key: API ключ биржи
            api_secret: API секрет
            testnet: Использовать testnet или mainnet
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        self.base_url = self._get_base_url()
    
    @abstractmethod
    def _get_base_url(self) -> str:
        """Возвращает базовый URL API в зависимости от режима"""
        pass
    
    @abstractmethod
    def get_wallet_balance(self) -> Dict:
        """
        Получает баланс кошелька
        
        Returns:
            dict: {"success": bool, "balance": float, "available": float, ...}
        """
        pass
    
    @abstractmethod
    def get_positions(self, symbol: Optional[str] = None) -> Dict:
        """
        Получает открытые позиции
        
        Args:
            symbol: Тикер (опционально)
        
        Returns:
            dict: {"success": bool, "positions": list, "count": int}
        """
        pass
    
    @abstractmethod
    def place_market_order(self, symbol: str, side: str, qty: float,
                          take_profit: Optional[float] = None,
                          stop_loss: Optional[float] = None,
                          leverage: int = 1) -> Dict:
        """
        Выставляет рыночный ордер
        
        Args:
            symbol: Тикер
            side: "Buy" или "Sell"
            qty: Количество
            take_profit: Цена тейк-профита
            stop_loss: Цена стоп-лосса
            leverage: Плечо
        
        Returns:
            dict: {"success": bool, "orderId": str, ...}
        """
        pass
    
    @abstractmethod
    def get_current_price(self, symbol: str) -> Dict:
        """
        Получает текущую цену
        
        Args:
            symbol: Тикер
        
        Returns:
            dict: {"success": bool, "price": float, ...}
        """
        pass
    
    @abstractmethod
    def set_leverage(self, symbol: str, leverage: int) -> Dict:
        """
        Устанавливает плечо
        
        Args:
            symbol: Тикер
            leverage: Плечо
        
        Returns:
            dict: {"success": bool}
        """
        pass
    
    def calculate_position_size(self, symbol: str, usdt_amount: float,
                               leverage: int, side: str) -> Dict:
        """
        Рассчитывает размер позиции
        
        Args:
            symbol: Тикер
            usdt_amount: Сумма в USDT
            leverage: Плечо
            side: "Buy" или "Sell"
        
        Returns:
            dict: {"success": bool, "qty": float, "price": float, ...}
        """
        price_data = self.get_current_price(symbol)
        
        if not price_data.get("success"):
            return {"success": False, "error": "Failed to get price"}
        
        price = price_data.get("price")
        qty = (usdt_amount * leverage) / price
        
        # Округление
        if qty < 1:
            qty = round(qty, 3)
        else:
            qty = round(qty, 2)
        
        return {
            "success": True,
            "qty": qty,
            "price": price,
            "usdt_value": usdt_amount * leverage,
            "leverage": leverage
        }



