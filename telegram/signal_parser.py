import re
from typing import Optional, List, Tuple
from models.signal import TradingSignal
from datetime import datetime


class SignalParser:
    """Парсер торговых сигналов из текста сообщений"""
    
    # Регулярные выражения для парсинга
    # Поддержка различных форматов: #BTC LONG, **#BTC** LONG и т.д.
    TICKER_PATTERN = r'[#*\s]*#(\w+)[*\s]+(LONG|SHORT|long|short)'
    LEVERAGE_PATTERN = r'(\d+)x'
    # Поддержка различных вариантов написания
    ENTRY_PATTERN = r'[➡✅❌*]*\s*(?:Вход|Entry|вход):\s*(.+?)(?:\n|$|\*)'
    TAKE_PROFIT_PATTERN = r'[➡✅❌*]*\s*(?:Тейки|Take|Targets|тейки):\s*(.+?)(?:\n|$|\*)'
    STOP_LOSS_PATTERN = r'[➡✅❌*]*\s*(?:Стоп|Stop|стоп):\s*(.+?)(?:\n|$|\*)'
    
    @staticmethod
    def is_trading_signal(text: str) -> bool:
        """
        Проверяет, является ли сообщение торговым сигналом
        
        Args:
            text: Текст сообщения
            
        Returns:
            True если это торговый сигнал, False иначе
        """
        if not text:
            return False
        
        # Проверяем наличие ключевых элементов сигнала
        has_ticker = bool(re.search(SignalParser.TICKER_PATTERN, text, re.IGNORECASE))
        has_direction = bool(re.search(r'(LONG|SHORT)', text, re.IGNORECASE))
        has_entry_or_tp = bool(re.search(r'(Вход|Entry|Тейки|Take|вход|тейки)', text, re.IGNORECASE))
        
        return has_ticker and has_direction and has_entry_or_tp
    
    @staticmethod
    def parse_signal(message) -> Optional[TradingSignal]:
        """
        Парсит торговый сигнал из сообщения Telegram
        
        Args:
            message: Объект сообщения Telethon
            
        Returns:
            TradingSignal объект или None если не удалось распарсить
        """
        text = message.text
        if not text or not SignalParser.is_trading_signal(text):
            return None
        
        try:
            # Извлекаем тикер и направление
            ticker_match = re.search(SignalParser.TICKER_PATTERN, text, re.IGNORECASE)
            if not ticker_match:
                return None
            
            ticker = ticker_match.group(1).upper()
            direction = ticker_match.group(2).upper()
            
            # Извлекаем плечо
            leverage_match = re.search(SignalParser.LEVERAGE_PATTERN, text)
            leverage = int(leverage_match.group(1)) if leverage_match else 1
            
            # Извлекаем точку входа
            entry_match = re.search(SignalParser.ENTRY_PATTERN, text, re.IGNORECASE)
            entry_price = entry_match.group(1).strip() if entry_match else "по рынку"
            
            # Извлекаем тейки (целевые цены)
            take_profits = SignalParser._parse_take_profits(text)
            
            # Извлекаем стоп-лосс
            stop_loss = SignalParser._parse_stop_loss(text)
            
            # Получаем информацию об отправителе
            sender_username = None
            if message.sender:
                sender = message.sender
                if hasattr(sender, 'username'):
                    sender_username = sender.username
            
            # Получаем название канала
            channel_name = "Unknown"
            if message.chat:
                if hasattr(message.chat, 'title'):
                    channel_name = message.chat.title
                elif hasattr(message.chat, 'username'):
                    channel_name = message.chat.username
            
            # Создаем объект сигнала
            signal = TradingSignal(
                ticker=ticker,
                direction=direction,
                leverage=leverage,
                entry_price=entry_price,
                take_profits=take_profits,
                stop_loss=stop_loss,
                message_id=message.id,
                channel_name=channel_name,
                sender_id=message.sender_id,
                sender_username=sender_username,
                date=message.date.isoformat(),
                original_text=text
            )
            
            return signal
            
        except Exception as e:
            print(f"⚠️  Ошибка при парсинге сигнала: {e}")
            raise
    
    @staticmethod
    def _parse_take_profits(text: str) -> List[float]:
        """Извлекает целевые цены (тейки) из текста"""
        take_profits = []
        
        tp_match = re.search(SignalParser.TAKE_PROFIT_PATTERN, text, re.IGNORECASE)
        if tp_match:
            tp_text = tp_match.group(1)
            # Извлекаем все числа (включая десятичные)
            numbers = re.findall(r'\d+\.?\d*', tp_text)
            take_profits = [float(num) for num in numbers]
        
        return take_profits
    
    @staticmethod
    def _parse_stop_loss(text: str) -> Optional[float]:
        """Извлекает стоп-лосс из текста"""
        sl_match = re.search(SignalParser.STOP_LOSS_PATTERN, text, re.IGNORECASE)
        if sl_match:
            sl_text = sl_match.group(1)
            # Извлекаем число
            number = re.search(r'\d+\.?\d*', sl_text)
            if number:
                return float(number.group(0))
        
        return None
    
    @staticmethod
    def extract_signals_from_messages(messages: List) -> List[TradingSignal]:
        """
        Извлекает все торговые сигналы из списка сообщений
        
        Args:
            messages: Список сообщений Telethon
            
        Returns:
            Список объектов TradingSignal
        """
        signals = []
        
        for message in messages:
            signal = SignalParser.parse_signal(message)
            if signal:
                signals.append(signal)
        
        return signals

