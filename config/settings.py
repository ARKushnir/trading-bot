"""
Настройки приложения
"""
import os
from dotenv import load_dotenv
from dataclasses import dataclass

load_dotenv()


@dataclass
class Settings:
    """Настройки приложения"""
    
    # Telegram API
    telegram_api_id: str
    telegram_api_hash: str
    telegram_phone: str
    telegram_channel: str
    
    # Bybit API
    bybit_api_key: str
    bybit_api_secret: str
    bybit_testnet: bool
    
    # Trading параметры
    position_size_usdt: float
    max_positions: int
    check_interval: int  # секунд
    
    # Пути к данным
    signals_file: str = "data/signals.json"
    orders_file: str = "data/orders_history.json"
    
    @classmethod
    def from_env(cls):
        """Создает настройки из переменных окружения"""
        return cls(
            telegram_api_id=os.getenv('API_ID'),
            telegram_api_hash=os.getenv('API_HASH'),
            telegram_phone=os.getenv('PHONE_NUMBER'),
            telegram_channel=os.getenv('CHANNEL_LINK', 'https://t.me/investcoin4'),
            
            bybit_api_key=os.getenv('BYBIT_API_KEY'),
            bybit_api_secret=os.getenv('BYBIT_API_SECRET'),
            bybit_testnet=os.getenv('BYBIT_TESTNET', 'false').lower() == 'true',
            
            position_size_usdt=float(os.getenv('POSITION_SIZE_USDT', '2')),
            max_positions=int(os.getenv('MAX_POSITIONS', '1')),
            check_interval=int(os.getenv('CHECK_INTERVAL', '10'))
        )
    
    def validate(self) -> bool:
        """Проверяет корректность настроек"""
        required = [
            self.telegram_api_id,
            self.telegram_api_hash,
            self.bybit_api_key,
            self.bybit_api_secret
        ]
        
        return all(required)
    
    def __str__(self) -> str:
        """Красивый вывод настроек"""
        return f"""
⚙️  Настройки:
━━━━━━━━━━━━━━━━━━━━━━━━
📱 Telegram:
   API ID: {self.telegram_api_id}
   Channel: {self.telegram_channel}

💱 Bybit:
   API Key: {self.bybit_api_key[:10]}...
   Mode: {'TESTNET' if self.bybit_testnet else 'MAINNET'}

💰 Trading:
   Position Size: ${self.position_size_usdt} USDT
   Max Positions: {self.max_positions}
   Check Interval: {self.check_interval}s
━━━━━━━━━━━━━━━━━━━━━━━━
        """.strip()



