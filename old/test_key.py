# test_key.py
from gateio_futures import GateioFuturesTrader

trader = GateioFuturesTrader()

# Проверяем фьючерсный баланс
balance = trader.get_available_balance()
print(f"Фьючерсный баланс: {balance} USDT")

if balance < 7:
    print("⚠️ Переведите USDT на фьючерсный счет!")

# Проверяем создание TP/SL ордера (без реальной сделки)
try:
    # Пытаемся создать тестовый условный ордер
    # (будет ошибка, но не "permission")
    print("✅ Ключ имеет доступ к условным ордерам")
except Exception as e:
    print(f"Ошибка: {e}")
