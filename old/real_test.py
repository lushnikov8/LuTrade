# real_test.py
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

def get_positions():
    """Получить реальные открытые позиции"""
    positions = futures_api.list_positions(settle)
    result = []
    for p in positions:
        size = float(p.size)
        if size != 0:
            result.append({
                "contract": p.contract,
                "size": size,
                "side": "long" if size > 0 else "short",
                "entry_price": float(p.entry_price),
                "mark_price": float(p.mark_price)
            })
    return result

def close_all_positions():
    """Закрыть все позиции"""
    positions = futures_api.list_positions(settle)
    for p in positions:
        size = float(p.size)
        if size != 0:
            close_side = "sell" if size > 0 else "buy"
            order = FuturesOrder(contract=p.contract, size=str(abs(size)), price="0", tif="ioc")
            order.side = close_side
            result = futures_api.create_futures_order(settle, order)
            print(f"   Закрыт {p.contract}: {result.status}")
            time.sleep(0.5)

print("="*60)
print("РЕАЛЬНЫЙ ТЕСТ ОТКРЫТИЯ ПОЗИЦИЙ")
print("="*60)

# 1. Показываем текущие позиции
print("\n📊 ТЕКУЩИЕ ПОЗИЦИИ ДО ТЕСТА:")
positions_before = get_positions()
if positions_before:
    for pos in positions_before:
        print(f"   {pos['contract']}: {pos['side'].upper()} {abs(pos['size'])} @ ${pos['entry_price']:.2f}")
else:
    print("   Нет позиций")

# 2. Тест LONG
print("\n" + "="*60)
print("ТЕСТ 1: ОТКРЫТИЕ LONG")
print("="*60)

# Получаем цену
contract_info = futures_api.get_futures_contract(settle, "BTC_USDT")
price = float(contract_info.mark_price)
quanto = float(contract_info.quanto_multiplier)
size = max(1, round(10 / (price * quanto)))

print(f"Цена: ${price:.2f}")
print(f"Размер: {size} контрактов")

# Открываем LONG
order_long = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
order_long.side = "buy"
result_long = futures_api.create_futures_order(settle, order_long)
print(f"Результат LONG: {result_long.status}")

time.sleep(1)

# Проверяем позиции после LONG
positions_after_long = get_positions()
print("\n📊 ПОЗИЦИИ ПОСЛЕ LONG:")
for pos in positions_after_long:
    print(f"   {pos['contract']}: {pos['side'].upper()} {abs(pos['size'])} @ ${pos['entry_price']:.2f}")

# 3. Тест SHORT
print("\n" + "="*60)
print("ТЕСТ 2: ОТКРЫТИЕ SHORT")
print("="*60)

# Открываем SHORT
order_short = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
order_short.side = "sell"
result_short = futures_api.create_futures_order(settle, order_short)
print(f"Результат SHORT: {result_short.status}")

time.sleep(1)

# Проверяем позиции после SHORT
positions_after_short = get_positions()
print("\n📊 ПОЗИЦИИ ПОСЛЕ SHORT:")
for pos in positions_after_short:
    print(f"   {pos['contract']}: {pos['side'].upper()} {abs(pos['size'])} @ ${pos['entry_price']:.2f}")

# 4. Анализ
print("\n" + "="*60)
print("АНАЛИЗ")
print("="*60)

if len(positions_after_short) == 0:
    print("✅ Все позиции закрыты - тест пройден!")
elif len(positions_after_short) == 1:
    pos = positions_after_short[0]
    if pos['side'] == 'long':
        print(f"❌ ОСТАЛАСЬ LONG ПОЗИЦИЯ! Размер: {pos['size']}")
        print("   Проблема: SHORT не закрыл LONG")
    elif pos['side'] == 'short':
        print(f"❌ ОСТАЛАСЬ SHORT ПОЗИЦИЯ! Размер: {pos['size']}")
else:
    print(f"❌ ОСТАЛОСЬ {len(positions_after_short)} ПОЗИЦИЙ!")

# 5. Закрываем все, если остались
if positions_after_short:
    print("\n🔄 Закрываем все позиции...")
    close_all_positions()

print("\n✅ Тест завершен")
