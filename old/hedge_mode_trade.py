# hedge_mode_trade.py
import gate_api
from gate_api import FuturesApi, FuturesOrder
import config
import requests
import json
import hashlib
import hmac
import time

configuration = gate_api.Configuration()
configuration.host = config.BASE_URL
configuration.key = config.GATE_API_KEY
configuration.secret = config.GATE_API_SECRET

api_client = gate_api.ApiClient(configuration)
futures_api = FuturesApi(api_client)
settle = "usdt"

def sign_request(method, path, body=''):
    """Подпись запроса"""
    timestamp = str(int(time.time()))
    hashed_body = hashlib.sha512(body.encode()).hexdigest()
    sign_str = f"{method}\n{path}\n{hashed_body}\n{timestamp}"
    signature = hmac.new(config.GATE_API_SECRET.encode(), sign_str.encode(), hashlib.sha512).hexdigest()
    
    return {
        "KEY": config.GATE_API_KEY,
        "Timestamp": timestamp,
        "SIGN": signature,
        "Content-Type": "application/json"
    }

def get_dual_positions():
    """Получить позиции в режиме хеджирования"""
    path = f"/api/v4/futures/{settle}/dual_comp/positions"
    url = f"{config.BASE_URL}{path}"
    headers = sign_request("GET", path)
    
    response = requests.get(url, headers=headers)
    return response.json()

def open_dual_position(contract, side, size, leverage=1):
    """
    Открыть позицию в режиме хеджирования
    side: "long" или "short"
    """
    # Сначала устанавливаем плечо
    futures_api.update_position_leverage(settle, contract, leverage)
    
    # Используем правильный endpoint для Hedge Mode
    path = f"/api/v4/futures/{settle}/dual_comp/orders"
    url = f"{config.BASE_URL}{path}"
    
    order_data = {
        "contract": contract,
        "size": str(size),
        "price": "0",  # рыночный ордер
        "tif": "ioc",
        "side": side  # "long" или "short" (не buy/sell!)
    }
    
    body = json.dumps(order_data)
    headers = sign_request("POST", path, body)
    
    print(f"Открываем {side.upper()}: {size} контрактов")
    response = requests.post(url, data=body, headers=headers)
    
    if response.status_code == 201:
        result = response.json()
        print(f"✅ {side.upper()} открыт! ID: {result.get('id')}")
        return result
    else:
        print(f"❌ Ошибка: {response.text}")
        return None

def close_dual_position(contract, side):
    """
    Закрыть позицию в режиме хеджирования
    side: "long" или "short" (какую позицию закрываем)
    """
    path = f"/api/v4/futures/{settle}/dual_comp/orders"
    url = f"{config.BASE_URL}{path}"
    
    # Получаем текущие позиции
    positions = get_dual_positions()
    
    # Находим нужную позицию
    pos_size = 0
    for pos in positions:
        if pos.get('contract') == contract and pos.get('mode') == 'dual':
            if side == "long" and float(pos.get('size', 0)) > 0:
                pos_size = abs(float(pos.get('size')))
            elif side == "short" and float(pos.get('size', 0)) < 0:
                pos_size = abs(float(pos.get('size')))
    
    if pos_size == 0:
        print(f"Нет {side} позиции для закрытия")
        return None
    
    order_data = {
        "contract": contract,
        "size": str(pos_size),
        "price": "0",
        "tif": "ioc",
        "side": side,  # закрываем ту же сторону
        "reduce_only": True
    }
    
    body = json.dumps(order_data)
    headers = sign_request("POST", path, body)
    
    print(f"Закрываем {side.upper()}: {pos_size} контрактов")
    response = requests.post(url, data=body, headers=headers)
    
    if response.status_code == 201:
        result = response.json()
        print(f"✅ {side.upper()} закрыт!")
        return result
    else:
        print(f"❌ Ошибка: {response.text}")
        return None

def test_hedge_mode():
    print("="*60)
    print("ТЕСТ HEDGE MODE (ДВУСТОРОННИЙ РЕЖИМ)")
    print("="*60)
    
    # 1. Проверяем текущие позиции
    print("\n1. ТЕКУЩИЕ ПОЗИЦИИ В HEDGE MODE:")
    positions = get_dual_positions()
    for pos in positions:
        size = float(pos.get('size', 0))
        if size != 0:
            print(f"   {pos.get('contract')}: {size} ({'LONG' if size > 0 else 'SHORT'})")
    
    # 2. Открываем LONG
    print("\n2. ОТКРЫВАЕМ LONG:")
    result_long = open_dual_position("BTC_USDT", "long", 1, 1)
    
    time.sleep(1)
    
    # 3. Открываем SHORT
    print("\n3. ОТКРЫВАЕМ SHORT:")
    result_short = open_dual_position("BTC_USDT", "short", 1, 1)
    
    time.sleep(1)
    
    # 4. Проверяем результат
    print("\n4. РЕЗУЛЬТАТ:")
    positions_after = get_dual_positions()
    for pos in positions_after:
        size = float(pos.get('size', 0))
        if size != 0:
            print(f"   {pos.get('contract')}: {size} ({'LONG' if size > 0 else 'SHORT'})")
    
    # 5. Закрываем всё
    print("\n5. ЗАКРЫВАЕМ ПОЗИЦИИ:")
    close_dual_position("BTC_USDT", "long")
    time.sleep(0.5)
    close_dual_position("BTC_USDT", "short")
    
    print("\n" + "="*60)
    print("ВАЖНО: Для Hedge Mode используйте:")
    print("  - side='long' или 'short' (не 'buy'/'sell')")
    print("  - Эндпоинт: /futures/{settle}/dual_comp/orders")
    print("="*60)

if __name__ == "__main__":
    test_hedge_mode()
