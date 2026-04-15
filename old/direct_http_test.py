# direct_http_test.py
import requests
import json
import hashlib
import hmac
import time
import config

def gateio_request(method, path, body=None):
    """Прямой запрос к API Gate.io"""
    timestamp = str(int(time.time()))
    host = "https://api.gateio.ws"
    url = f"{host}{path}"
    
    if body:
        body_json = json.dumps(body)
        hashed = hashlib.sha512(body_json.encode()).hexdigest()
    else:
        body_json = ""
        hashed = hashlib.sha512(b"").hexdigest()
    
    sign_str = f"{method}\n{path}\n{hashed}\n{timestamp}"
    signature = hmac.new(config.GATE_API_SECRET.encode(), sign_str.encode(), hashlib.sha512).hexdigest()
    
    headers = {
        "KEY": config.GATE_API_KEY,
        "Timestamp": timestamp,
        "SIGN": signature,
        "Content-Type": "application/json"
    }
    
    print(f"📤 {method} {path}")
    print(f"   Timestamp: {timestamp}")
    
    if method == "GET":
        response = requests.get(url, headers=headers)
    else:
        response = requests.post(url, data=body_json, headers=headers)
    
    print(f"   Статус: {response.status_code}")
    
    if response.status_code in [200, 201]:
        return response.json()
    else:
        print(f"   Ошибка: {response.text}")
        return None

print("="*60)
print("ПРЯМОЙ ТЕСТ API (БЕЗ БИБЛИОТЕКИ)")
print("="*60)

# 1. Проверяем баланс
print("\n1. ПРОВЕРКА БАЛАНСА:")
account = gateio_request("GET", "/api/v4/futures/usdt/accounts")
if account:
    print(f"   Баланс: {account.get('available')} USDT")

# 2. Проверяем текущие позиции
print("\n2. ПРОВЕРКА ПОЗИЦИЙ:")
positions = gateio_request("GET", "/api/v4/futures/usdt/positions")
if positions:
    for pos in positions:
        size = float(pos.get('size', 0))
        if size != 0:
            print(f"   {pos.get('contract')}: {size} ({'LONG' if size > 0 else 'SHORT'})")
    if not any(float(p.get('size', 0)) != 0 for p in positions):
        print("   Нет открытых позиций")

# 3. ТЕСТ SHORT - открываем позицию
print("\n3. ТЕСТ SHORT (открытие):")
short_order = {
    "contract": "BTC_USDT",
    "size": "1",
    "price": "0",
    "tif": "ioc",
    "side": "sell"
}

result = gateio_request("POST", "/api/v4/futures/usdt/orders", short_order)
if result and result.get('status') == 'finished':
    print(f"   ✅ Ордер исполнен!")
    print(f"   Цена: ${result.get('fill_price')}")
    print(f"   ID: {result.get('id')}")
    
    # Проверяем, что открылось
    time.sleep(1)
    print("\n4. ПРОВЕРКА ПОЗИЦИИ ПОСЛЕ ОТКРЫТИЯ:")
    positions_after = gateio_request("GET", "/api/v4/futures/usdt/positions")
    if positions_after:
        for pos in positions_after:
            size = float(pos.get('size', 0))
            if size != 0:
                print(f"   {pos.get('contract')}: {size} ({'LONG' if size > 0 else 'SHORT'})")
                if size < 0:
                    print("   ✅ УСПЕХ! Открылся SHORT!")
                else:
                    print("   ❌ ПРОБЛЕМА! Открылся LONG!")
    
    # Закрываем позицию
    print("\n5. ЗАКРЫТИЕ ПОЗИЦИИ:")
    # Определяем сторону для закрытия
    for pos in positions_after:
        size = float(pos.get('size', 0))
        if size != 0:
            close_side = "sell" if size > 0 else "buy"
            close_order = {
                "contract": "BTC_USDT",
                "size": str(abs(int(size))),
                "price": "0",
                "tif": "ioc",
                "side": close_side,
                "reduce_only": True
            }
            close_result = gateio_request("POST", "/api/v4/futures/usdt/orders", close_order)
            if close_result:
                print(f"   Закрыто: {close_result.get('status')}")

elif result:
    print(f"   ❌ Ошибка: {result}")

print("\n" + "="*60)
print("Если открылся LONG - проблема на стороне Gate.io")
print("Если открылся SHORT - будем использовать прямые HTTP запросы")
print("="*60)
