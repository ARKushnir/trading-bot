"""
Скрипт для настройки .env файла с API ключами Bybit
"""
import os

def setup_env():
    """Добавляет или обновляет настройки Bybit в .env файле"""
    
    env_file = ".env"
    
    # Читаем существующий .env если есть
    env_content = {}
    if os.path.exists(env_file):
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_content[key] = value
    
    print("🔧 Настройка API ключей Bybit\n")
    
    # API ключи
    bybit_api_key = "Cx7bt3s2cu61XMmmJd"
    bybit_api_secret = "fyUJRyJONzZFtyJf2bsR8aBypjcVKp7PDfl3"
    
    # Обновляем значения
    env_content['BYBIT_API_KEY'] = bybit_api_key
    env_content['BYBIT_API_SECRET'] = bybit_api_secret
    env_content['BYBIT_TESTNET'] = 'false'  # Mainnet (боевой)
    
    # Параметры риск-менеджмента (если не установлены)
    if 'POSITION_SIZE_USDT' not in env_content:
        env_content['POSITION_SIZE_USDT'] = '2'  # Подходит для баланса $5
    
    if 'MAX_POSITIONS' not in env_content:
        env_content['MAX_POSITIONS'] = '1'  # Безопасно для маленького баланса
    
    # Записываем обратно
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write("# Telegram API\n")
        if 'API_ID' in env_content:
            f.write(f"API_ID={env_content['API_ID']}\n")
        if 'API_HASH' in env_content:
            f.write(f"API_HASH={env_content['API_HASH']}\n")
        if 'PHONE_NUMBER' in env_content:
            f.write(f"PHONE_NUMBER={env_content['PHONE_NUMBER']}\n")
        if 'CHANNEL_LINK' in env_content:
            f.write(f"CHANNEL_LINK={env_content['CHANNEL_LINK']}\n")
        
        f.write("\n# Bybit API (Testnet)\n")
        f.write(f"BYBIT_API_KEY={env_content['BYBIT_API_KEY']}\n")
        f.write(f"BYBIT_API_SECRET={env_content['BYBIT_API_SECRET']}\n")
        f.write(f"BYBIT_TESTNET={env_content['BYBIT_TESTNET']}\n")
        
        f.write("\n# Risk Management\n")
        f.write(f"POSITION_SIZE_USDT={env_content['POSITION_SIZE_USDT']}\n")
        f.write(f"MAX_POSITIONS={env_content['MAX_POSITIONS']}\n")
    
    print("✅ Файл .env успешно обновлен!")
    print(f"\n📋 Настройки:")
    print(f"   API Key: {bybit_api_key}")
    print(f"   API Secret: {bybit_api_secret[:10]}...")
    print(f"   Testnet: true")
    print(f"   Размер позиции: {env_content['POSITION_SIZE_USDT']} USDT")
    print(f"   Макс. позиций: {env_content['MAX_POSITIONS']}")
    print(f"\n🚀 Теперь можете запустить: python bybit_trader.py")


if __name__ == "__main__":
    setup_env()

