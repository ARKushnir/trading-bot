"""
Базовый класс для парсеров сигналов
"""
from abc import ABC, abstractmethod
from typing import List, Any
from models.signal import TradingSignal


class BaseParser(ABC):
    """Абстрактный базовый класс для парсеров торговых сигналов"""
    
    @abstractmethod
    def parse_message(self, message: Any) -> TradingSignal:
        """
        Парсит одно сообщение
        
        Args:
            message: Сообщение (структура зависит от источника)
        
        Returns:
            TradingSignal или None
        """
        pass
    
    @abstractmethod
    def extract_signals_from_messages(self, messages: List[Any]) -> List[TradingSignal]:
        """
        Извлекает сигналы из списка сообщений
        
        Args:
            messages: Список сообщений
        
        Returns:
            List[TradingSignal]: Список торговых сигналов
        """
        pass
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Очищает текст от лишних символов"""
        if not text:
            return ""
        
        # Убираем markdown символы
        text = text.replace("**", "").replace("__", "")
        text = text.replace("*", "").replace("_", "")
        
        return text.strip()
    
    @staticmethod
    def is_valid_signal(signal: TradingSignal) -> bool:
        """
        Проверяет валидность сигнала
        
        Args:
            signal: Торговый сигнал
        
        Returns:
            bool: True если сигнал валидный
        """
        if not signal:
            return False
        
        # Проверяем обязательные поля
        required_fields = [
            signal.ticker,
            signal.direction,
            signal.leverage,
            signal.stop_loss
        ]
        
        if not all(required_fields):
            return False
        
        # Проверяем направление
        if signal.direction not in ["LONG", "SHORT"]:
            return False
        
        # Проверяем плечо
        if signal.leverage < 1 or signal.leverage > 125:
            return False
        
        return True



