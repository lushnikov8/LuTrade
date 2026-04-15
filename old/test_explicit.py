# test_explicit.py
import gate_api
from gate_api import FuturesApi, FuturesOrder
import config

configuration = gate_api.Configuration()
configuration.host = config.BASE_URL
configuration.key = config.GATE_API_KEY
configuration.secret = config.GATE_API_SECRET

api_client = gate_api.ApiClient(configuration)
futures_api = FuturesApi(api_client)
settle = "usdt"

print("="*60)
print("ТЕСТ С ЯВНЫМИ ПАРАМЕТРАМИ")
print("="*60)

# Пробуем открыть SHORT с явными параметрами
order = FuturesOrder(
    contract="BTC_USDT",
    size="1",
    price="0",
    tif="ioc",
    reduce_only=False,  # Явно указываем, что это не закрытие
    close=False
)
order.side = "sell"

print(f"Параметры ордера:")
print(f"  contract: {order.contract}")
print(f"  side: {order.side}")
print(f"  size: {order.size}")
print(f"  reduce_only: {order.reduce_only}")

try:
    result = futures_api.create_futures_order(settle, order)
    print(f"\nРезультат: {result.status}")
    print(f"Цена: ${result.fill_price}")
    
    # Проверяем позиции
    positions = futures_api.list_positions(settle)
    print("\nПозиции после операции:")
    for p in positions:
        size = float(p.size)
        if size != 0:
            print(f"  {p.contract}: {size} ({'LONG' if size > 0 else 'SHORT'})")
            
except Exception as e:
    print(f"Ошибка: {e}")
