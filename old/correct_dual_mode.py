# correct_dual_mode.py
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
print("ПРАВИЛЬНЫЙ СПОСОБ ДЛЯ DUAL MODE")
print("="*60)

# 1. Проверяем режим
print("\n1. ПРОВЕРКА РЕЖИМА:")
try:
    account = futures_api.list_futures_accounts(settle)
    if hasattr(account, 'dual_mode'):
        print(f"   Dual mode: {account.dual_mode}")
        if not account.dual_mode:
            print("\n⚠️ Вы в одностороннем режиме!")
            print("   Переключитесь в двусторонний режим в веб-интерфейсе")
            print("   Futures → USDT-M → Настройки → Two-Side Position")
            exit()
except Exception as e:
    print(f"   Ошибка: {e}")

# 2. Открываем LONG в DUAL MODE (положительный size)
print("\n2. ОТКРЫТИЕ LONG в DUAL MODE:")
print("   size = '1' (положительный)")

order_long = FuturesOrder(
    contract="BTC_USDT",
    size="1",  # положительный = LONG
    price="0",
    tif="ioc"
)
# В DUAL MODE side не нужен? Попробуем без side

try:
    result_long = futures_api.create_futures_order(settle, order_long)
    print(f"   Статус: {result_long.status}")
    if result_long.status == "finished":
        print(f"   ✅ LONG открыт! Цена: ${result_long.fill_price}")
except Exception as e:
    print(f"   Ошибка: {e}")

# 3. Открываем SHORT в DUAL MODE (отрицательный size)
print("\n3. ОТКРЫТИЕ SHORT в DUAL MODE:")
print("   size = '-1' (отрицательный)")

order_short = FuturesOrder(
    contract="BTC_USDT",
    size="-1",  # отрицательный = SHORT
    price="0",
    tif="ioc"
)

try:
    result_short = futures_api.create_futures_order(settle, order_short)
    print(f"   Статус: {result_short.status}")
    if result_short.status == "finished":
        print(f"   ✅ SHORT открыт! Цена: ${result_short.fill_price}")
except Exception as e:
    print(f"   Ошибка: {e}")

# 4. Проверяем позиции
print("\n4. ПРОВЕРКА ПОЗИЦИЙ:")
positions = futures_api.list_positions(settle)
for p in positions:
    size = float(p.size)
    if size != 0:
        print(f"   {p.contract}: size={size} ({'LONG' if size > 0 else 'SHORT'})")

# 5. Закрываем все позиции
print("\n5. ЗАКРЫТИЕ ПОЗИЦИЙ:")
for p in positions:
    size = float(p.size)
    if size != 0:
        close_size = str(-int(size))  # противоположный знак
        print(f"   Закрываем {p.contract}: size={close_size}")
        close_order = FuturesOrder(
            contract=p.contract,
            size=close_size,
            price="0",
            tif="ioc"
        )
        try:
            result = futures_api.create_futures_order(settle, close_order)
            print(f"   Статус: {result.status}")
        except Exception as e:
            print(f"   Ошибка: {e}")

print("\n" + "="*60)
print("ВАЖНО:")
print("  В DUAL MODE направление задается ЗНАКОМ size:")
print("    size > 0 → LONG")
print("    size < 0 → SHORT")
print("  side в DUAL MODE не используется (или игнорируется)")
print("="*60)
