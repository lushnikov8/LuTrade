# check_account_settings.py
import requests
import json
import hashlib
import hmac
import time
import config

def gateio_request(method, path, body=None):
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
    
    response = requests.get(url, headers=headers) if method == "GET" else requests.post(url, data=body_json, headers=headers)
    
    if response.status_code in [200, 201]:
        return response.json()
    else:
        print(f"Ошибка: {response.text}")
        return None

print("="*60)
print("ПРОВЕРКА НАСТРОЕК АККАУНТА")
print("="*60)

# Проверяем режим позиционирования
account = gateio_request("GET", "/api/v4/futures/usdt/accounts")
if account:
    print(f"\n📊 Информация об аккаунте:")
    print(f"   Режим хеджирования (dual_mode): {account.get('dual_mode')}")
    print(f"   Тип аккаунта: {account.get('type')}")
    
    if account.get('dual_mode') == False:
        print("\n⚠️ Режим хеджирования ВЫКЛЮЧЕН!")
        print("   Включите его в веб-интерфейсе:")
        print("   Futures → USDT-M → Настройки → Position Mode → Two-Side Position")
