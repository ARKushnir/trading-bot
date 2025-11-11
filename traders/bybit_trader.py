"""
Класс для торговли на Bybit через API
"""
import os
import time
import hmac
import hashlib
import requests
from datetime import datetime
from dotenv import load_dotenv
import json

load_dotenv()


class BybitTrader:
    """Класс для работы с Bybit API (Linear Perpetual)"""
    
    def __init__(self, testnet=True):
        """
        Инициализация трейдера
        
        Args:
            testnet: Использовать testnet (True) или mainnet (False)
        """
        self.api_key = os.getenv('BYBIT_API_KEY')
        self.api_secret = os.getenv('BYBIT_API_SECRET')
        
        if not self.api_key or not self.api_secret:
            raise ValueError("❌ API ключи не найдены в .env файле!")
        
        self.testnet = testnet
        if testnet:
            self.base_url = "https://api-testnet.bybit.com"
        else:
            self.base_url = "https://api.bybit.com"
        
        self.recv_window = 5000
        
        # Файл для хранения состояния бота
        self.state_file = "bot_state.json"
        
        # Загружаем предыдущее состояние
        self.state = self._load_state()
        
        print(f"✅ BybitTrader инициализирован ({'TESTNET' if testnet else 'MAINNET'})")
    
    def _load_state(self) -> dict:
        """Загружает состояние бота из файла"""
        try:
            if os.path.exists(self.state_file):
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                    print(f"📂 Состояние загружено из {self.state_file}")
                    return state
        except Exception as e:
            print(f"⚠️  Не удалось загрузить состояние: {e}")
        
        # Возвращаем начальное состояние
        return {
            "last_trade": None,
            "total_trades": 0,
            "last_update": None
        }
    
    def _save_state(self):
        """Сохраняет текущее состояние бота в файл"""
        try:
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(self.state, f, indent=2, ensure_ascii=False)
            print(f"💾 Состояние сохранено в {self.state_file}")
        except Exception as e:
            print(f"⚠️  Не удалось сохранить состояние: {e}")
    
    def _update_trade_state(self, action: str, symbol: str, side: str, 
                           qty: float, price: float = None):
        """Обновляет состояние последней сделки"""
        self.state["last_trade"] = {
            "action": action,  # "opened" или "closed"
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "price": price,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.state["last_update"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if action == "opened":
            self.state["total_trades"] = self.state.get("total_trades", 0) + 1
        
        self._save_state()
    
    def _generate_signature(self, timestamp: int, params_str: str) -> str:
        """Генерирует подпись для Bybit V5 API"""
        # Для V5 API: timestamp + api_key + recv_window + params
        sign_str = f"{timestamp}{self.api_key}{self.recv_window}{params_str}"
        
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            sign_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return signature
    
    def _send_request(self, endpoint: str, method: str = "GET", params: dict = None) -> dict:
        """
        Отправляет запрос к API Bybit V5
        
        Args:
            endpoint: Путь к endpoint (например, "/v5/account/wallet-balance")
            method: HTTP метод (GET, POST)
            params: Параметры запроса
        
        Returns:
            dict: Ответ от API
        """
        if params is None:
            params = {}
        
        timestamp = int(time.time() * 1000)
        
        # Создаем query string для GET или body для POST
        if method == "GET":
            params_str = "&".join([f"{k}={v}" for k, v in sorted(params.items())])
        else:
            params_str = json.dumps(params) if params else ""
        
        # Генерируем подпись
        signature = self._generate_signature(timestamp, params_str)
        
        # Заголовки
        headers = {
            "X-BAPI-API-KEY": self.api_key,
            "X-BAPI-SIGN": signature,
            "X-BAPI-TIMESTAMP": str(timestamp),
            "X-BAPI-RECV-WINDOW": str(self.recv_window),
            "Content-Type": "application/json"
        }
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method == "GET":
                if params_str:
                    url = f"{url}?{params_str}"
                response = requests.get(url, headers=headers, timeout=10)
            else:
                response = requests.post(url, headers=headers, data=params_str, timeout=10)
            
            # Отладочная информация
            if response.status_code != 200:
                print(f"⚠️  HTTP Status: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
            
            data = response.json()
            
            # Выводим ошибки API
            if data.get("retCode") != 0:
                print(f"⚠️  API Error: {data.get('retCode')} - {data.get('retMsg')}")
            
            return data
        except Exception as e:
            print(f"⚠️  Exception: {type(e).__name__}: {str(e)}")
            return {
                "retCode": -1,
                "retMsg": f"Request error: {str(e)}"
            }
    
    def get_wallet_balance(self) -> dict:
        """Получает баланс кошелька"""
        endpoint = "/v5/account/wallet-balance"
        params = {
            "accountType": "UNIFIED"  # Unified Trading Account
        }
        
        result = self._send_request(endpoint, "GET", params)
        
        if result.get("retCode") == 0:
            # Ищем USDT баланс
            coins = result.get("result", {}).get("list", [{}])[0].get("coin", [])
            for coin in coins:
                if coin.get("coin") == "USDT":
                    # Обрабатываем пустые строки (API может возвращать "")
                    balance = float(coin.get("walletBalance") or "0")
                    equity = float(coin.get("equity") or "0")
                    
                    # Для расчета доступных средств:
                    # 1. Пробуем использовать availableToWithdraw если оно не пустое
                    available_str = coin.get("availableToWithdraw", "")
                    if available_str and available_str.strip():
                        available = float(available_str)
                    else:
                        # 2. Иначе вычисляем: equity - маржа позиций - маржа ордеров
                        total_position_im = float(coin.get("totalPositionIM") or "0")
                        total_order_im = float(coin.get("totalOrderIM") or "0")
                        available = equity - total_position_im - total_order_im
                    
                    return {
                        "success": True,
                        "balance": balance,
                        "available": available,
                        "equity": equity
                    }
        
        return {
            "success": False,
            "error": result.get("retMsg", "Unknown error")
        }
    
    def get_positions(self, symbol: str = None) -> dict:
        """
        Получает открытые позиции
        
        Args:
            symbol: Тикер (например, "BTCUSDT"). Если None - все позиции
        """
        endpoint = "/v5/position/list"
        params = {
            "category": "linear",
            "settleCoin": "USDT"
        }
        
        if symbol:
            params["symbol"] = symbol
        
        result = self._send_request(endpoint, "GET", params)
        
        if result.get("retCode") == 0:
            positions = result.get("result", {}).get("list", [])
            active_positions = [p for p in positions if float(p.get("size", 0)) > 0]
            
            return {
                "success": True,
                "positions": active_positions,
                "count": len(active_positions)
            }
        
        return {
            "success": False,
            "error": result.get("retMsg", "Unknown error")
        }
    
    def place_market_order(self, symbol: str, side: str, qty: float, 
                          take_profit: float = None, stop_loss: float = None,
                          leverage: int = 1) -> dict:
        """
        Выставляет рыночный ордер
        
        Args:
            symbol: Тикер (например, "BTCUSDT")
            side: "Buy" или "Sell"
            qty: Количество контрактов
            take_profit: Цена тейк-профита (опционально)
            stop_loss: Цена стоп-лосса (опционально)
            leverage: Плечо (по умолчанию 1)
        
        Returns:
            dict: Результат выполнения ордера
        """
        # Устанавливаем плечо
        leverage_result = self.set_leverage(symbol, leverage)
        if not leverage_result.get("success"):
            print(f"⚠️  Не удалось установить плечо: {leverage_result.get('error')}")
        
        endpoint = "/v5/order/create"
        params = {
            "category": "linear",
            "symbol": symbol,
            "side": side,
            "orderType": "Market",
            "qty": str(qty),
            "timeInForce": "GTC",
            "positionIdx": 0  # One-way mode
        }
        
        # Добавляем TP/SL если указаны
        if take_profit:
            params["takeProfit"] = str(take_profit)
        
        if stop_loss:
            params["stopLoss"] = str(stop_loss)
        
        result = self._send_request(endpoint, "POST", params)
        
        if result.get("retCode") == 0:
            order_data = result.get("result", {})
            
            # Получаем текущую цену для записи в состояние
            price_data = self.get_current_price(symbol)
            current_price = price_data.get("price") if price_data.get("success") else None
            
            # Обновляем состояние (сохраняем как открытие позиции)
            self._update_trade_state(
                action="opened",
                symbol=symbol,
                side=side,
                qty=qty,
                price=current_price
            )
            
            return {
                "success": True,
                "orderId": order_data.get("orderId"),
                "symbol": symbol,
                "side": side,
                "qty": qty,
                "message": "Ордер успешно размещен"
            }
        
        return {
            "success": False,
            "error": result.get("retMsg", "Unknown error"),
            "retCode": result.get("retCode")
        }
    
    def set_leverage(self, symbol: str, leverage: int) -> dict:
        """
        Устанавливает плечо для символа
        
        Args:
            symbol: Тикер
            leverage: Плечо (1-100)
        """
        endpoint = "/v5/position/set-leverage"
        params = {
            "category": "linear",
            "symbol": symbol,
            "buyLeverage": str(leverage),
            "sellLeverage": str(leverage)
        }
        
        result = self._send_request(endpoint, "POST", params)
        
        if result.get("retCode") == 0:
            return {"success": True}
        
        return {
            "success": False,
            "error": result.get("retMsg", "Unknown error")
        }
    
    def set_trading_stop(self, symbol: str, take_profit: float = None, 
                        stop_loss: float = None, position_idx: int = 0) -> dict:
        """
        Устанавливает/обновляет TP/SL для существующей позиции
        
        Args:
            symbol: Тикер
            take_profit: Цена тейк-профита
            stop_loss: Цена стоп-лосса
            position_idx: Индекс позиции (0 - one-way mode)
        """
        endpoint = "/v5/position/trading-stop"
        params = {
            "category": "linear",
            "symbol": symbol,
            "positionIdx": position_idx
        }
        
        if take_profit:
            params["takeProfit"] = str(take_profit)
        
        if stop_loss:
            params["stopLoss"] = str(stop_loss)
        
        result = self._send_request(endpoint, "POST", params)
        
        if result.get("retCode") == 0:
            return {"success": True}
        
        return {
            "success": False,
            "error": result.get("retMsg", "Unknown error")
        }
    
    def get_current_price(self, symbol: str) -> dict:
        """Получает текущую цену символа"""
        endpoint = "/v5/market/tickers"
        params = {
            "category": "linear",
            "symbol": symbol
        }
        
        # Этот endpoint не требует аутентификации
        url = f"{self.base_url}{endpoint}"
        response = requests.get(url, params=params)
        data = response.json()
        
        if data.get("retCode") == 0 and data.get("result", {}).get("list"):
            ticker = data["result"]["list"][0]
            return {
                "success": True,
                "price": float(ticker.get("lastPrice", 0)),
                "bid": float(ticker.get("bid1Price", 0)),
                "ask": float(ticker.get("ask1Price", 0))
            }
        
        return {
            "success": False,
            "error": data.get("retMsg", "Unknown error")
        }
    
    def calculate_position_size(self, symbol: str, usdt_amount: float, 
                                leverage: int, side: str) -> dict:
        """
        Рассчитывает размер позиции в контрактах
        
        Args:
            symbol: Тикер
            usdt_amount: Сумма в USDT
            leverage: Плечо
            side: "Buy" или "Sell"
        
        Returns:
            dict: Размер позиции и параметры
        """
        price_data = self.get_current_price(symbol)
        
        if not price_data.get("success"):
            return {
                "success": False,
                "error": "Не удалось получить цену"
            }
        
        price = price_data.get("price")
        
        # Размер позиции = (USDT сумма * плечо) / цена
        qty = (usdt_amount * leverage) / price
        
        # Округляем до разумного количества знаков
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
    
    def get_instrument_info(self, symbol: str) -> dict:
        """
        Получает информацию об инструменте (лот, точность и т.д.)
        
        Args:
            symbol: Тикер (например, "BTCUSDT")
        
        Returns:
            dict: Информация об инструменте
        """
        endpoint = "/v5/market/instruments-info"
        params = {
            "category": "linear",
            "symbol": symbol
        }
        
        result = self._send_request(endpoint, "GET", params)
        
        if result.get("retCode") == 0:
            instruments = result.get("result", {}).get("list", [])
            if instruments:
                info = instruments[0]
                lot_size = info.get("lotSizeFilter", {})
                price_filter = info.get("priceFilter", {})
                
                return {
                    "success": True,
                    "minOrderQty": float(lot_size.get("minOrderQty", 0)),
                    "maxOrderQty": float(lot_size.get("maxOrderQty", 0)),
                    "qtyStep": float(lot_size.get("qtyStep", 0.001)),
                    "tickSize": float(price_filter.get("tickSize", 0.001))
                }
        
        return {
            "success": False,
            "error": result.get("retMsg", "Unknown error")
        }
    
    def round_to_step(self, value: float, step: float) -> float:
        """
        Округляет значение к ближайшему шагу (вниз для безопасности)
        
        Args:
            value: Значение для округления
            step: Шаг округления
        
        Returns:
            float: Округленное значение
        """
        import math
        
        # Округляем вниз до ближайшего шага
        result = math.floor(value / step) * step
        
        # Определяем количество десятичных знаков на основе шага
        step_str = f"{step:.10f}".rstrip('0')
        if '.' in step_str:
            decimals = len(step_str.split('.')[1])
        else:
            decimals = 0
        
        # Округляем результат для устранения ошибок float
        return round(result, decimals)
    
    def calculate_position_size(self, symbol: str, usdt_amount: float,
                               leverage: int, side: str) -> dict:
        """
        Рассчитывает размер позиции с учетом требований биржи
        
        Args:
            symbol: Тикер
            usdt_amount: Сумма в USDT
            leverage: Плечо
            side: "Buy" или "Sell"
        
        Returns:
            dict: {"success": bool, "qty": float, "price": float, ...}
        """
        # Получаем текущую цену
        price_data = self.get_current_price(symbol)
        if not price_data.get("success"):
            return {"success": False, "error": "Failed to get price"}
        
        price = price_data.get("price")
        
        # Получаем информацию об инструменте
        instrument_info = self.get_instrument_info(symbol)
        if not instrument_info.get("success"):
            return {"success": False, "error": "Failed to get instrument info"}
        
        qty_step = instrument_info.get("qtyStep", 0.001)
        min_qty = instrument_info.get("minOrderQty", 0)
        
        # Рассчитываем количество
        qty = (usdt_amount * leverage) / price
        
        # Округляем по шагу (вниз для безопасности)
        qty = self.round_to_step(qty, qty_step)
        
        # Проверяем минимальное количество
        if qty < min_qty:
            return {
                "success": False,
                "error": f"Quantity {qty} is less than minimum {min_qty}"
            }
        
        return {
            "success": True,
            "qty": qty,
            "price": price,
            "usdt_value": usdt_amount * leverage,
            "leverage": leverage
        }
    
    def get_bot_status(self) -> dict:
        """
        Возвращает полное состояние бота с информацией о балансе,
        открытых позициях и последней сделке

        Returns:
            dict: Полная информация о состоянии бота
        """
        # Получаем баланс
        balance = self.get_wallet_balance()
        
        # Получаем открытые позиции
        positions = self.get_positions()
        
        # Формируем ответ
        status = {
            "balance": balance,
            "positions": positions,
            "last_trade": self.state.get("last_trade"),
            "total_trades": self.state.get("total_trades", 0),
            "last_update": self.state.get("last_update"),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        return status
    
    def close_position(self, symbol: str) -> dict:
        """
        Закрывает открытую позицию по рыночной цене
        
        Args:
            symbol: Тикер позиции для закрытия
        
        Returns:
            dict: Результат закрытия позиции
        """
        # Получаем текущую позицию
        positions = self.get_positions(symbol)
        
        if not positions.get("success"):
            return {
                "success": False,
                "error": "Не удалось получить информацию о позиции"
            }
        
        if positions.get("count") == 0:
            return {
                "success": False,
                "error": "Нет открытых позиций для закрытия"
            }
        
        position = positions["positions"][0]
        side = position.get("side")
        size = float(position.get("size", 0))
        avg_price = float(position.get("avgPrice", 0))
        
        # Для закрытия позиции нужно открыть противоположную сделку
        close_side = "Sell" if side == "Buy" else "Buy"
        
        # Закрываем позицию
        result = self.place_market_order(symbol, close_side, size)
        
        if result.get("success"):
            # Обновляем состояние
            self._update_trade_state(
                action="closed",
                symbol=symbol,
                side=side,
                qty=size,
                price=avg_price
            )
            
            return {
                "success": True,
                "message": f"Позиция {symbol} успешно закрыта",
                "closed_side": side,
                "qty": size,
                "avg_price": avg_price
            }
        
        return result


if __name__ == "__main__":
    # Тестирование
    print("🚀 Тестирование BybitTrader...\n")
    
    try:
        trader = BybitTrader(testnet=True)
        
        # Проверяем баланс
        print("📊 Получаю баланс...")
        balance = trader.get_wallet_balance()
        
        if balance.get("success"):
            print(f"✅ Баланс: ${balance['balance']:.2f} USDT")
            print(f"   Доступно: ${balance['available']:.2f} USDT")
            print(f"   Эквити: ${balance['equity']:.2f} USDT\n")
        else:
            print(f"❌ Ошибка: {balance.get('error')}\n")
        
        # Проверяем позиции
        print("📊 Получаю открытые позиции...")
        positions = trader.get_positions()
        
        if positions.get("success"):
            print(f"✅ Открытых позиций: {positions['count']}\n")
            
            for pos in positions['positions']:
                print(f"   {pos['symbol']}: {pos['side']} {pos['size']} @ ${pos['avgPrice']}")
        else:
            print(f"❌ Ошибка: {positions.get('error')}\n")
        
        # Проверяем текущую цену BTC
        print("📊 Получаю цену BTCUSDT...")
        price = trader.get_current_price("BTCUSDT")
        
        if price.get("success"):
            print(f"✅ Цена BTC: ${price['price']:.2f}\n")
        else:
            print(f"❌ Ошибка: {price.get('error')}\n")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

