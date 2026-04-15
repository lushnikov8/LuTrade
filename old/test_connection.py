# test_connection.py
from gateio_futures import GateioFuturesTrader
import config

print("1. Проверка API ключей...")
print(f"API Key: {config.GATE_API_KEY[:10]}... (скрыто)")
print(f"API Secret: {config.GATE_API_SECRET[:10]}... (скрыто)")

print("\n2. Создание трейдера...")
try:
    trader = GateioFuturesTrader()
    print("✅ Трейдер создан")
except Exception as e:
    print(f"❌ Ошибка: {e}")
    exit()

print("\n3. Попытка получить баланс...")
try:
    balance = trader.get_account_balance()
    print(f"✅ Баланс: {balance} USDT")
except Exception as e:
    print(f"❌ Ошибка: {e}")

print("\n4. Попытка получить детали аккаунта...")
try:
    details = trader.get_account_details()
    print(f"✅ Детали: {details}")
except Exception as e:
    print(f"❌ Ошибка: {e}")

print("\n5. Попытка получить контракт...")
try:
    contract = trader.get_contract_info("BTC_USDT")
    print(f"✅ Цена BTC: ${contract.get('mark_price')}")
except Exception as e:
    print(f"❌ Ошибка: {e}")

print("\n✅ Тест завершен")
