# test_short_possible.py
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
print("ПРОВЕРКА ВОЗМОЖНОСТИ SHORT")
print("="*60)

# 1. Проверяем режим торговли
print("\n1. Проверка режима фьючерсного счета:")
account = futures_api.list_futures_accounts(settle)
print(f"   Баланс: {account.total} USDT")
print(f"   Доступно: {account.available} USDT")

# 2. Проверяем, какие стороны вообще доступны
print("\n2. Пробуем открыть LONG через buy:")
order_long = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
order_long.side = "buy"
result_long = futures_api.create_futures_order(settle, order_long)
print(f"   Результат LONG: {result_long.status}")

if result_long.status == "finished":
    print(f"   ✅ LONG открылся!")
    time.sleep(1)

# 3. Проверяем позицию
positions = futures_api.list_positions(settle)
for p in positions:
    size = float(p.size)
    if size != 0:
        print(f"\n   Текущая позиция: {size} ({'LONG' if size > 0 else 'SHORT'})")

# 4. Пробуем закрыть LONG через sell
print("\n3. Пробуем закрыть LONG через sell:")
order_close = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
order_close.side = "sell"
result_close = futures_api.create_futures_order(settle, order_close)
print(f"   Результат закрытия: {result_close.status}")

# 5. Пробуем открыть SHORT через sell (без открытой позиции)
print("\n4. Пробуем открыть SHORT через sell (без позиции):")
# Сначала убедимся, что позиций нет
positions_after = futures_api.list_positions(settle)
for p in positions_after:
    if float(p.size) != 0:
        print(f"   Есть позиция {float(p.size)}, сначала закройте её вручную")
        print("   или запустите скрипт заново после закрытия")
        exit()

# Пробуем SHORT
order_short = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
order_short.side = "sell"
result_short = futures_api.create_futures_order(settle, order_short)
print(f"   Результат SHORT: {result_short.status}")

if result_short.status == "finished":
    # Проверяем, что открылось
    time.sleep(1)
    final_positions = futures_api.list_positions(settle)
    for p in final_positions:
        size = float(p.size)
        if size != 0:
            print(f"\n   ❌ Открылось: {size} ({'LONG' if size > 0 else 'SHORT'})")
            if size > 0:
                print("   ОЖИДАЛИ SHORT, ПОЛУЧИЛИ LONG!")
            else:
                print("   ✅ SHORT открылся!")
    
    # Закрываем всё
    print("\n5. Закрываем тестовые позиции...")
    for p in final_positions:
        size = float(p.size)
        if size != 0:
            close_side = "sell" if size > 0 else "buy"
            close_order = FuturesOrder(contract="BTC_USDT", size=str(abs(int(size))), price="0", tif="ioc")
            close_order.side = close_side
            close_result = futures_api.create_futures_order(settle, close_order)
            print(f"   Закрытие: {close_result.status}")

print("\n" + "="*60)
print("ВЫВОД:")
print("Если при side='sell' открывается LONG - это значит,")
print("что на вашем аккаунте отключена возможность SHORT.")
print("Проверьте настройки аккаунта в веб-интерфейсе Gate.io:")
print("  - Возможно, включен режим 'Только LONG'")
print("  - Или у вас не верифицирован аккаунт для SHORT")
print("  - Или нужно активировать 'Hedge Mode' в настройках фьючерсов")
