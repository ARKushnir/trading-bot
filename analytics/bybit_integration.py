import json
import requests
from datetime import datetime, timezone
import time

class BybitPriceChecker:
    """Класс для проверки цен на Bybit"""
    
    def __init__(self):
        self.base_url = "https://api.bybit.com"
        self.testnet_url = "https://api-testnet.bybit.com"
        
    def get_historical_price(self, symbol: str, timestamp: str, use_testnet: bool = False):
        """
        Получает историческую цену на момент времени
        
        Args:
            symbol: Тикер монеты (например, "OP")
            timestamp: Время в формате ISO (например, "2025-10-27T17:19:49+00:00")
            use_testnet: Использовать тестовую сеть
        
        Returns:
            dict с ценой и данными
        """
        # Преобразуем тикер в формат Bybit (OPUSDT для фьючерсов)
        bybit_symbol = f"{symbol}USDT"
        
        # Конвертируем время в timestamp (миллисекунды)
        dt = datetime.fromisoformat(timestamp.replace('+00:00', '+00:00'))
        signal_timestamp = int(dt.timestamp() * 1000)
        
        base_url = self.testnet_url if use_testnet else self.base_url
        
        # Получаем kline данные (1-минутная свеча)
        endpoint = f"{base_url}/v5/market/kline"
        
        params = {
            "category": "linear",  # Фьючерсы
            "symbol": bybit_symbol,
            "interval": "1",  # 1 минута
            "start": signal_timestamp - 60000,  # За минуту до
            "end": signal_timestamp + 60000,  # Через минуту после
            "limit": 3
        }
        
        try:
            response = requests.get(endpoint, params=params)
            data = response.json()
            
            if data["retCode"] == 0 and data["result"]["list"]:
                klines = data["result"]["list"]
                
                # Находим свечу, которая соответствует времени сигнала
                closest_kline = None
                min_diff = float('inf')
                
                for kline in klines:
                    kline_time = int(kline[0])
                    diff = abs(kline_time - signal_timestamp)
                    if diff < min_diff:
                        min_diff = diff
                        closest_kline = kline
                
                if closest_kline:
                    # Формат kline: [timestamp, open, high, low, close, volume, turnover]
                    return {
                        "success": True,
                        "symbol": bybit_symbol,
                        "signal_time": timestamp,
                        "signal_timestamp": signal_timestamp,
                        "kline_timestamp": int(closest_kline[0]),
                        "kline_time": datetime.fromtimestamp(int(closest_kline[0])/1000, tz=timezone.utc).isoformat(),
                        "time_diff_seconds": min_diff / 1000,
                        "open": float(closest_kline[1]),
                        "high": float(closest_kline[2]),
                        "low": float(closest_kline[3]),
                        "close": float(closest_kline[4]),
                        "volume": float(closest_kline[5]),
                        "turnover": float(closest_kline[6]),
                        "average_price": (float(closest_kline[2]) + float(closest_kline[3])) / 2
                    }
            
            return {
                "success": False,
                "error": data.get("retMsg", "Unknown error"),
                "retCode": data.get("retCode")
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_current_price(self, symbol: str, use_testnet: bool = False):
        """Получает текущую цену"""
        bybit_symbol = f"{symbol}USDT"
        base_url = self.testnet_url if use_testnet else self.base_url
        
        endpoint = f"{base_url}/v5/market/tickers"
        params = {
            "category": "linear",
            "symbol": bybit_symbol
        }
        
        try:
            response = requests.get(endpoint, params=params)
            data = response.json()
            
            if data["retCode"] == 0 and data["result"]["list"]:
                ticker = data["result"]["list"][0]
                return {
                    "success": True,
                    "symbol": bybit_symbol,
                    "last_price": float(ticker["lastPrice"]),
                    "bid1_price": float(ticker["bid1Price"]),
                    "ask1_price": float(ticker["ask1Price"]),
                    "volume_24h": float(ticker["volume24h"]),
                    "turnover_24h": float(ticker["turnover24h"]),
                    "price_change_24h": float(ticker["price24hPcnt"]) * 100
                }
            
            return {
                "success": False,
                "error": data.get("retMsg", "Unknown error")
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


def check_signal_price():
    """Проверяет цену для последнего сигнала из signals.json"""
    
    # Читаем последний сигнал
    try:
        with open('signals.json', 'r', encoding='utf-8') as f:
            signals = json.load(f)
            
        if not signals:
            print("❌ Нет сигналов в signals.json")
            return
        
        signal = signals[0]
        
        print("="*80)
        print("🎯 АНАЛИЗ ТОРГОВОГО СИГНАЛА")
        print("="*80)
        print(f"📊 Тикер: {signal['ticker']}")
        print(f"📈 Направление: {signal['direction']}")
        print(f"⚡️ Плечо: {signal['leverage']}x")
        print(f"💰 Вход: {signal['entry_price']}")
        print(f"✅ Тейки: {', '.join(map(str, signal['take_profits']))}")
        print(f"❌ Стоп-лосс: {signal['stop_loss']}")
        print(f"🕐 Время сигнала: {signal['date']}")
        print("="*80)
        
        # Проверяем цену на Bybit
        checker = BybitPriceChecker()
        
        print("\n🔍 Получаю историческую цену с Bybit...")
        historical = checker.get_historical_price(signal['ticker'], signal['date'])
        
        if historical["success"]:
            print("\n✅ ЦЕНА НА МОМЕНТ СИГНАЛА:")
            print(f"   Время свечи: {historical['kline_time']}")
            print(f"   Разница во времени: {historical['time_diff_seconds']:.1f} секунд")
            print(f"   Open:  ${historical['open']:.4f}")
            print(f"   High:  ${historical['high']:.4f}")
            print(f"   Low:   ${historical['low']:.4f}")
            print(f"   Close: ${historical['close']:.4f}")
            print(f"   Средняя цена: ${historical['average_price']:.4f}")
            print(f"   Объем: {historical['volume']:.2f}")
            
            # Анализируем сигнал
            print("\n📊 АНАЛИЗ СИГНАЛА:")
            entry_price = historical['close']  # Берем цену закрытия свечи
            
            if signal['direction'] == "LONG":
                print(f"   Цена входа (Close): ${entry_price:.4f}")
                print(f"\n   📈 Целевые прибыли (Take Profit):")
                for i, tp in enumerate(signal['take_profits'], 1):
                    profit_pct = ((tp - entry_price) / entry_price) * 100
                    profit_with_leverage = profit_pct * signal['leverage']
                    print(f"      TP{i}: ${tp:.4f} (+{profit_pct:.2f}% | x{signal['leverage']} = +{profit_with_leverage:.2f}%)")
                
                loss_pct = ((signal['stop_loss'] - entry_price) / entry_price) * 100
                loss_with_leverage = loss_pct * signal['leverage']
                print(f"\n   ❌ Стоп-лосс: ${signal['stop_loss']:.4f} ({loss_pct:.2f}% | x{signal['leverage']} = {loss_with_leverage:.2f}%)")
            
            else:  # SHORT
                print(f"   Цена входа (Close): ${entry_price:.4f}")
                print(f"\n   📉 Целевые прибыли (Take Profit):")
                for i, tp in enumerate(signal['take_profits'], 1):
                    profit_pct = ((entry_price - tp) / entry_price) * 100
                    profit_with_leverage = profit_pct * signal['leverage']
                    print(f"      TP{i}: ${tp:.4f} (+{profit_pct:.2f}% | x{signal['leverage']} = +{profit_with_leverage:.2f}%)")
                
                loss_pct = ((entry_price - signal['stop_loss']) / entry_price) * 100
                loss_with_leverage = loss_pct * signal['leverage']
                print(f"\n   ❌ Стоп-лосс: ${signal['stop_loss']:.4f} ({loss_pct:.2f}% | x{signal['leverage']} = {loss_with_leverage:.2f}%)")
        else:
            print(f"\n❌ Ошибка получения цены: {historical.get('error')}")
        
        # Получаем текущую цену
        print("\n🔍 Получаю текущую цену...")
        current = checker.get_current_price(signal['ticker'])
        
        if current["success"]:
            print("\n💹 ТЕКУЩАЯ ЦЕНА:")
            print(f"   Last Price: ${current['last_price']:.4f}")
            print(f"   Bid: ${current['bid1_price']:.4f}")
            print(f"   Ask: ${current['ask1_price']:.4f}")
            print(f"   Изменение 24ч: {current['price_change_24h']:.2f}%")
            
            # Сравнение с ценой сигнала
            if historical["success"]:
                signal_price = historical['close']
                current_price = current['last_price']
                price_change = ((current_price - signal_price) / signal_price) * 100
                
                print(f"\n📊 ИЗМЕНЕНИЕ С МОМЕНТА СИГНАЛА:")
                print(f"   Цена сигнала: ${signal_price:.4f}")
                print(f"   Текущая цена: ${current_price:.4f}")
                print(f"   Изменение: {price_change:+.2f}%")
                
                if signal['direction'] == "LONG" and price_change > 0:
                    print(f"   ✅ Сигнал LONG сработал! Прибыль: +{price_change * signal['leverage']:.2f}% (с плечом {signal['leverage']}x)")
                elif signal['direction'] == "SHORT" and price_change < 0:
                    print(f"   ✅ Сигнал SHORT сработал! Прибыль: +{abs(price_change) * signal['leverage']:.2f}% (с плечом {signal['leverage']}x)")
                else:
                    print(f"   ⚠️  Сигнал пока не достиг цели")
        
        print("\n" + "="*80)
        
    except FileNotFoundError:
        print("❌ Файл signals.json не найден")
    except Exception as e:
        print(f"❌ Ошибка: {e}")


if __name__ == "__main__":
    check_signal_price()

