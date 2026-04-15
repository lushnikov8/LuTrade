# test_hedge_mode.py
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
print("ТЕСТ HEDGE MODE ЧЕРЕЗ API")
print("="*60)

# 1. Проверяем текущие позиции
print("\n1. ТЕКУЩИЕ ПОЗИЦИИ:")
positions = futures_api.list_positions(settle)
for p in positions:
    size = float(p.size)
    if size != 0:
        print(f"   {p.contract}: {size} ({'LONG' if size > 0 else 'SHORT'})")

# 2. Пробуем открыть SHORT через API (как в веб-интерфейсе)
print("\n2. ОТКРЫТИЕ SHORT ЧЕРЕЗ API:")
print("   Отправляем: side='sell', size='1'")

order = FuturesOrder(
    contract="BTC_USDT",
    size="1",
    price="0",
    tif="ioc"
)
order.side = "sell"

try:
    result = futures_api.create_futures_order(settle, order)
    print(f"   Статус: {result.status}")
    
    if result.status == "finished":
        print(f"   Цена: ${result.fill_price}")
        
        # Проверяем результат
        time.sleep(1)
        print("\n3. ПОЗИЦИИ ПОСЛЕ ОТКРЫТИЯ SHORT:")
        positions_after = futures_api.list_positions(settle)
        
        long_found = False
        short_found = False
        
        for p in positions_after:
            size = float(p.size)
            if size != 0:
                side = 'LONG' if size > 0 else 'SHORT'
                print(f"   {p.contract}: {size} ({side})")
                if size > 0:
                    long_found = True
                else:
                    short_found = True
        
        if short_found:
            print("\n   ✅ SHORT УСПЕШНО ОТКРЫТ ЧЕРЕЗ API!")
        else:
            print("\n   ❌ SHORT НЕ ОТКРЫЛСЯ через API")
            
        if long_found:
            print("   ⚠️ LONG тоже присутствует (режим хеджирования работает)")
            
except Exception as e:
    print(f"   ❌ Ошибка: {e}")

print("\n" + "="*60)
