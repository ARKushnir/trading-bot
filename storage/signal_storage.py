import json
from typing import List, Optional
from datetime import datetime
from models.signal import TradingSignal, SignalStats
from collections import Counter


class SignalStorage:
    """Класс для сохранения и загрузки торговых сигналов"""
    
    def __init__(self, json_file: str = "data/signals.json"):
        self.json_file = json_file
    
    def save_to_json(self, signals: List[TradingSignal], append: bool = True):
        """
        Сохраняет сигналы в JSON файл
        
        Args:
            signals: Список сигналов для сохранения
            append: Если True, добавляет к существующим, иначе перезаписывает
        """
        existing_signals = []
        
        if append:
            try:
                with open(self.json_file, 'r', encoding='utf-8') as f:
                    existing_signals = json.load(f)
            except FileNotFoundError:
                pass
        
        # Преобразуем сигналы в словари
        new_signals = [signal.to_dict() for signal in signals]
        
        # Объединяем (избегая дубликатов по message_id)
        existing_ids = {s['message_id'] for s in existing_signals}
        for signal in new_signals:
            if signal['message_id'] not in existing_ids:
                existing_signals.append(signal)
        
        # Сохраняем
        with open(self.json_file, 'w', encoding='utf-8') as f:
            json.dump(existing_signals, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Сохранено {len(signals)} сигналов в {self.json_file}")
    
    def load_from_json(self, limit: Optional[int] = None) -> List[TradingSignal]:
        """
        Загружает сигналы из JSON файла
        
        Args:
            limit: Максимальное количество сигналов для загрузки (последние N)
        """
        try:
            with open(self.json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                signals = [TradingSignal.from_dict(item) for item in data]
                
                # Сортируем по дате создания (новые сначала)
                signals.sort(key=lambda x: x.created_at, reverse=True)
                
                if limit:
                    return signals[:limit]
                return signals
        except FileNotFoundError:
            return []
    
    def get_stats(self) -> SignalStats:
        """Получает статистику по сигналам из JSON"""
        signals = self.load_from_json()
        
        total = len(signals)
        long_count = sum(1 for s in signals if s.direction == "LONG")
        short_count = sum(1 for s in signals if s.direction == "SHORT")
        
        # Уникальные тикеры
        tickers = list(set(s.ticker for s in signals))
        
        return SignalStats(
            total_signals=total,
            long_signals=long_count,
            short_signals=short_count,
            unique_tickers=tickers
        )
    
    def get_signals_by_ticker(self, ticker: str) -> List[TradingSignal]:
        """Получает все сигналы по конкретному тикеру"""
        signals = self.load_from_json()
        return [s for s in signals if s.ticker == ticker]

