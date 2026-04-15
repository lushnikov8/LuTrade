# simple_test.py
import gate_api
from gate_api import FuturesApi, FuturesOrder
import config

# Настройка
configuration = gate_api.Configuration()
configuration.host = config.BASE_URL
configuration.key = config.GATE_API_KEY
configuration.secret = config.GATE_API_SECRET

api_client = gate_api.ApiClient(configuration)
futures_api = FuturesApi(api_client)
settle = "usdt"

print("="*60)
print("ПРОСТОЙ ТЕСТ ОТКРЫТИЯ ПОЗИЦИЙ")
print("="*60)

# Получаем цену BTC
contract_info = futures_api.get_futures_contract(settle, "BTC_USDT")
price = float(contract_info.mark_price)
quanto = float(contract_info.quanto_multiplier)
print(f"\n💰 Текущая цена BTC: ${price:.2f}")
print(f"📐 Квантовый множитель: {quanto}")

# Рассчитываем размер для $10
size = 10 / (price * quanto)
size = max(1, round(size))
print(f"📊 Размер ордера: {size} контрактов\n")

# ТЕСТ 1: LONG
print("--- ТЕСТ 1: ОТКРЫТИЕ LONG ---")
order1 = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
order1.side = "buy"  # LONG = BUY

try:
    result1 = futures_api.create_futures_order(settle, order1)
    print(f"✅ LONG открыт! Статус: {result1.status}")
    print(f"   Цена: ${result1.fill_price}")
    print(f"   ID: {result1.id}")
    
    # Сразу закрываем
    print("\n   Закрываем LONG...")
    close_order = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
    close_order.side = "sell"
    close_result = futures_api.create_futures_order(settle, close_order)
    print(f"   Закрыт: {close_result.status}")
    
except Exception as e:
    print(f"❌ Ошибка: {e}")

print("\n" + "-"*60)

# ТЕСТ 2: SHORT
print("\n--- ТЕСТ 2: ОТКРЫТИЕ SHORT ---")
order2 = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
order2.side = "sell"  # SHORT = SELL

try:
    result2 = futures_api.create_futures_order(settle, order2)
    print(f"✅ SHORT открыт! Статус: {result2.status}")
    print(f"   Цена: ${result2.fill_price}")
    print(f"   ID: {result2.id}")
    
    # Сразу закрываем
    print("\n   Закрываем SHORT...")
    close_order = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
    close_order.side = "buy"
    close_result = futures_api.create_futures_order(settle, close_order)
    print(f"   Закрыт: {close_result.status}")
    
except Exception as e:
    print(f"❌ Ошибка: {e}")

print("\n" + "="*60)
print("ТЕСТ ЗАВЕРШЕН")
