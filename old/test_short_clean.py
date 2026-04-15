# test_short_clean.py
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
print("ТЕСТ SHORT НА ЧИСТОМ АККАУНТЕ")
print("="*60)

# 1. Проверяем, что нет позиций
print("\n1. Проверка текущих позиций:")
positions = futures_api.list_positions(settle)
has_positions = False
for p in positions:
    size = float(p.size)
    if size != 0:
        has_positions = True
        print(f"   ⚠️ Есть позиция: {p.contract} - {size} контрактов")
        print(f"   Закройте её и запустите скрипт заново")
        
if has_positions:
    print("\n❌ Есть открытые позиции, тест отменён")
    exit()

print("   ✅ Нет открытых позиций")

# 2. Пробуем открыть SHORT
print("\n2. Открываем SHORT (side='sell'):")
order = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
order.side = "sell"

try:
    result = futures_api.create_futures_order(settle, order)
    print(f"   Статус: {result.status}")
    
    if result.status == "finished":
        print(f"   ID: {result.id}")
        print(f"   Цена: ${result.fill_price}")
        
        # Проверяем, что реально открылось
        time.sleep(1)
        positions_after = futures_api.list_positions(settle)
        
        for p in positions_after:
            size = float(p.size)
            if size != 0:
                print(f"\n📊 РЕЗУЛЬТАТ:")
                print(f"   Контракт: {p.contract}")
                print(f"   Размер: {size}")
                print(f"   Сторона: {'LONG' if size > 0 else 'SHORT'}")
                print(f"   Цена входа: ${float(p.entry_price):.2f}")
                
                if size < 0:
                    print("\n   ✅ УСПЕХ! SHORT открылся корректно!")
                else:
                    print("\n   ❌ ПРОБЛЕМА! Открылся LONG, хотя отправляли SHORT!")
        
        # Закрываем позицию
        print("\n3. Закрываем тестовую позицию:")
        for p in positions_after:
            size = float(p.size)
            if size != 0:
                close_side = "sell" if size > 0 else "buy"
                close_order = FuturesOrder(contract="BTC_USDT", size=str(abs(int(size))), price="0", tif="ioc")
                close_order.side = close_side
                close_result = futures_api.create_futures_order(settle, close_order)
                print(f"   Закрытие: {close_result.status}")
        
    else:
        print(f"   ❌ Ошибка: {result.status}")
        
except Exception as e:
    print(f"   ❌ Исключение: {e}")

print("\n" + "="*60)
