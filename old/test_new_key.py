# test_new_key.py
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

print("Тест SHORT с новым ключом:")

order = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
order.side = "sell"

result = futures_api.create_futures_order(settle, order)
print(f"Результат: {result.status}")

if result.status == "finished":
    positions = futures_api.list_positions(settle)
    for p in positions:
        if float(p.size) != 0:
            print(f"Открылась позиция: {'LONG' if float(p.size) > 0 else 'SHORT'}")
            # Закрываем
            close_order = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
            close_order.side = "sell" if float(p.size) > 0 else "buy"
            futures_api.create_futures_order(settle, close_order)
