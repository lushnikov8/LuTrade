# test_one_way.py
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
print("ТЕСТ В ОДНОСТОРОННЕМ РЕЖИМЕ (ONE-WAY MODE)")
print("="*60)

# 1. Проверяем текущие позиции
print("\n1. ТЕКУЩИЕ ПОЗИЦИИ:")
positions = futures_api.list_positions(settle)
for p in positions:
    size = float(p.size)
    if size != 0:
        print(f"   {p.contract}: {size} ({'LONG' if size > 0 else 'SHORT'})")
    else:
        print("   Нет позиций")

# 2. Проверяем баланс
account = futures_api.list_futures_accounts(settle)
print(f"\n💰 Баланс: {float(account.available):.2f} USDT")

# 3. Тест 1: Открываем LONG
print("\n" + "="*40)
print("ТЕСТ 1: ОТКРЫТИЕ LONG (buy)")
print("="*40)

order_long = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
order_long.side = "buy"

try:
    result_long = futures_api.create_futures_order(settle, order_long)
    print(f"Статус: {result_long.status}")
    
    if result_long.status == "finished":
        print(f"✅ LONG открыт! Цена: ${result_long.fill_price}")
        time.sleep(1)
        
        # Проверяем позицию
        positions_after = futures_api.list_positions(settle)
        for p in positions_after:
            size = float(p.size)
            if size != 0:
                print(f"   Позиция: {size} ({'LONG' if size > 0 else 'SHORT'})")
except Exception as e:
    print(f"Ошибка: {e}")

# 4. Тест 2: Закрываем LONG через sell
print("\n" + "="*40)
print("ТЕСТ 2: ЗАКРЫТИЕ LONG (sell)")
print("="*40)

order_close = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
order_close.side = "sell"

try:
    result_close = futures_api.create_futures_order(settle, order_close)
    print(f"Статус: {result_close.status}")
    
    if result_close.status == "finished":
        print(f"✅ LONG закрыт! Цена: ${result_close.fill_price}")
        time.sleep(1)
        
        # Проверяем позицию
        positions_after = futures_api.list_positions(settle)
        has_position = False
        for p in positions_after:
            if float(p.size) != 0:
                has_position = True
                print(f"   ❌ Осталась позиция: {p.size}")
        if not has_position:
            print("   ✅ Позиций нет")
except Exception as e:
    print(f"Ошибка: {e}")

# 5. Тест 3: Открываем SHORT (в одностороннем режиме это должно работать!)
print("\n" + "="*40)
print("ТЕСТ 3: ОТКРЫТИЕ SHORT (sell)")
print("="*40)

order_short = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
order_short.side = "sell"

try:
    result_short = futures_api.create_futures_order(settle, order_short)
    print(f"Статус: {result_short.status}")
    
    if result_short.status == "finished":
        print(f"✅ SHORT открыт! Цена: ${result_short.fill_price}")
        time.sleep(1)
        
        # Проверяем позицию
        positions_after = futures_api.list_positions(settle)
        for p in positions_after:
            size = float(p.size)
            if size != 0:
                print(f"   Позиция: {size} ({'LONG' if size > 0 else 'SHORT'})")
                if size < 0:
                    print("   ✅ Это SHORT позиция!")
                else:
                    print("   ❌ Это LONG позиция!")
        
        # Закрываем SHORT
        print("\nЗакрываем SHORT...")
        order_close_short = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
        order_close_short.side = "buy"
        result_close_short = futures_api.create_futures_order(settle, order_close_short)
        print(f"Закрытие SHORT: {result_close_short.status}")
        
except Exception as e:
    print(f"Ошибка: {e}")

print("\n" + "="*60)
print("ВЫВОД:")
print("  Если в Тесте 3 открылся SHORT - проблема в настройках Hedge Mode")
print("  Если открылся LONG - проблема в API ключе или аккаунте")
print("="*60)
