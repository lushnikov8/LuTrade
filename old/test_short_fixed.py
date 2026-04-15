# test_short_fixed.py
import gate_api
from gate_api import FuturesApi, FuturesOrder
from gate_api.rest import ApiException
import config
import time
import requests

# Получаем актуальное время с Gate.io
def get_server_time():
    try:
        response = requests.get("https://api.gateio.ws/api/v4/spot/time")
        return response.json()['server_time'] / 1000
    except:
        return time.time()

# Настройка конфигурации с правильным временем
configuration = gate_api.Configuration()
configuration.host = config.BASE_URL
configuration.key = config.GATE_API_KEY
configuration.secret = config.GATE_API_SECRET

# Устанавливаем актуальное время
configuration.timestamp = get_server_time()

api_client = gate_api.ApiClient(configuration)
futures_api = FuturesApi(api_client)
settle = "usdt"

print("="*60)
print("ТЕСТ SHORT С ПРАВИЛЬНЫМ ВРЕМЕНЕМ")
print("="*60)

# Проверяем время
server_time = get_server_time()
local_time = time.time()
print(f"\n🕐 Время сервера: {server_time}")
print(f"🕐 Локальное время: {local_time}")
print(f"📊 Разница: {abs(local_time - server_time):.2f} сек")

if abs(local_time - server_time) > 60:
    print("\n❌ СЛИШКОМ БОЛЬШАЯ РАЗНИЦА ВО ВРЕМЕНИ!")
    print("   Синхронизируйте время на компьютере и запустите снова")
    exit()

# 1. Проверяем позиции
print("\n1. Проверка текущих позиций:")
try:
    positions = futures_api.list_positions(settle)
    has_positions = False
    for p in positions:
        size = float(p.size)
        if size != 0:
            has_positions = True
            print(f"   ⚠️ Есть позиция: {p.contract} - {size} контрактов")
    
    if not has_positions:
        print("   ✅ Нет открытых позиций")
        
except ApiException as e:
    print(f"   ❌ Ошибка: {e}")
    print(f"   Тело: {e.body if hasattr(e, 'body') else 'нет'}")
    exit()

# 2. Пробуем открыть SHORT
print("\n2. Открываем SHORT (side='sell'):")

order = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
order.side = "sell"

try:
    result = futures_api.create_futures_order(settle, order)
    print(f"   Статус: {result.status}")
    
    if result.status == "finished":
        print(f"   Цена: ${result.fill_price}")
        
        # Проверяем результат
        time.sleep(2)
        positions_after = futures_api.list_positions(settle)
        
        for p in positions_after:
            size = float(p.size)
            if size != 0:
                print(f"\n📊 РЕЗУЛЬТАТ:")
                print(f"   Размер: {size}")
                print(f"   Сторона: {'LONG' if size > 0 else 'SHORT'}")
                
                if size < 0:
                    print("\n   ✅ SHORT открылся корректно!")
                else:
                    print("\n   ❌ Открылся LONG, хотя отправляли SHORT!")
                
                # Закрываем
                print("\n3. Закрываем позицию...")
                close_side = "sell" if size > 0 else "buy"
                close_order = FuturesOrder(contract="BTC_USDT", size=str(abs(int(size))), price="0", tif="ioc")
                close_order.side = close_side
                close_result = futures_api.create_futures_order(settle, close_order)
                print(f"   Статус закрытия: {close_result.status}")
        
    else:
        print(f"   ❌ Ошибка: {result.status}")
        
except ApiException as e:
    print(f"   ❌ Ошибка API: {e}")
    if hasattr(e, 'body'):
        print(f"   Детали: {e.body}")

print("\n" + "="*60)
