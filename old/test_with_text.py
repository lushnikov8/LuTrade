# test_with_text.py
import gate_api
from gate_api import FuturesApi, FuturesOrder
import config
import time

configuration = gate_api.Configuration()
configuration.host = config.BASE_URL
configuration.key = config.GATE_API_KEY
configuration.secret = config.GATE_API_SECRET

api_client = gate_api.ApiClient(configuration)
futures_api = FuturesApi(api_client)
settle = "usdt"

print("="*60)
print("ТЕСТ С ДОБАВЛЕНИЕМ ПАРАМЕТРА text")
print("="*60)

# Пробуем открыть SHORT с дополнительным параметром
print("\nОткрываем SHORT с параметром text='api-short'")

order = FuturesOrder(
    contract="BTC_USDT",
    size="1",
    price="0",
    tif="ioc",
    text="api-short"  # Добавляем идентификатор
)
order.side = "sell"

try:
    result = futures_api.create_futures_order(settle, order)
    print(f"Статус: {result.status}")
    print(f"Цена: ${result.fill_price}")
    
    # Проверяем
    time.sleep(1)
    positions = futures_api.list_positions(settle)
    
    print("\nРезультат:")
    for p in positions:
        size = float(p.size)
        if size != 0:
            print(f"  {p.contract}: {size} ({'LONG' if size > 0 else 'SHORT'})")
            
except Exception as e:
    print(f"Ошибка: {e}")
