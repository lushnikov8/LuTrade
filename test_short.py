# test_short.py
import gate_api
from gate_api import FuturesApi, FuturesOrder, FuturesPriceTriggeredOrder, FuturesPriceTrigger, FuturesInitialOrder
import config

configuration = gate_api.Configuration()
configuration.host = config.BASE_URL
configuration.key = config.GATE_API_KEY
configuration.secret = config.GATE_API_SECRET

api_client = gate_api.ApiClient(configuration)
futures_api = FuturesApi(api_client)
settle = "usdt"

print("=" * 60)
print("🚀 ТЕСТ SHORT С TP/SL 10%")
print("=" * 60)

# ===== НАСТРОЙКИ (меняй под себя) =====
contract = "BTC_USDT"  # можно поменять на APR_USDT, ETH_USDT, SOL_USDT и т.д.
amount_usdt = 10
leverage = 1
tp_percent = 10
sl_percent = 10
# ======================================

# 1. Получаем информацию о контракте
info = futures_api.get_futures_contract(settle, contract)
price = float(info.mark_price)
quanto = float(info.quanto_multiplier)
price_step = float(info.order_price_round) if hasattr(info, 'order_price_round') else 0.1
contract_value = price * quanto

print(f"\n📊 Контракт: {contract}")
print(f"   Цена: ${price:.6f}")
print(f"   Шаг цены: {price_step:.8f}")
print(f"   1 контракт = ${contract_value:.4f} USDT")

# 2. Проверяем баланс
account = futures_api.list_futures_accounts(settle)
balance = float(account.available)
print(f"💰 Доступный баланс: {balance:.2f} USDT")

# 3. Проверяем достаточно ли средств
needed = contract_value * 1
if balance < needed:
    print(f"\n❌ НЕДОСТАТОЧНО СРЕДСТВ!")
    print(f"   1 контракт {contract} = ${contract_value:.4f} USDT")
    print(f"   Нужно минимум: ${needed:.2f} USDT")
    print(f"   У вас доступно: ${balance:.2f} USDT")
    print(f"   Не хватает: ${needed - balance:.2f} USDT")
    exit()

# 4. Рассчитываем размер
size = max(1, round(amount_usdt / (price * quanto)))
print(f"   Размер: {size} контрактов")

# 5. Открываем SHORT (отрицательный size)
print(f"\n📉 Открываем SHORT...")
order = FuturesOrder(contract=contract, size=str(-size), price="0", tif="ioc")
result = futures_api.create_futures_order(settle, order)

if result.status != "finished":
    print(f"❌ Ошибка открытия: {result.status}")
    exit()

entry_price = float(result.fill_price)
print(f"✅ SHORT открыт! Цена: ${entry_price:.6f}")

# 6. Функция округления до шага цены
def round_price(price_value, step):
    if step <= 0:
        return price_value
    rounded = round(price_value / step) * step
    decimals = len(str(step).split('.')[-1]) if '.' in str(step) else 1
    return round(rounded, decimals)

# 7. Рассчитываем TP и SL для SHORT
tp_price_raw = entry_price * (1 - tp_percent / 100)
sl_price_raw = entry_price * (1 + sl_percent / 100)

tp_price = round_price(tp_price_raw, price_step)
sl_price = round_price(sl_price_raw, price_step)

tp_real_percent = (1 - tp_price / entry_price) * 100
sl_real_percent = (sl_price / entry_price - 1) * 100

print(f"\n🎯 Расчет TP/SL для SHORT:")
print(f"   Расчетный TP: ${tp_price_raw:.6f} → Фактический: ${tp_price:.6f} ({tp_real_percent:.2f}%)")
print(f"   Расчетный SL: ${sl_price_raw:.6f} → Фактический: ${sl_price:.6f} ({sl_real_percent:.2f}%)")

# 8. Создаём TP ордер (положительный size)
print("\n📝 Создаём TP ордер...")
tp_order = FuturesPriceTriggeredOrder(
    initial=FuturesInitialOrder(
        contract=contract,
        size=size,
        price="0",
        tif="ioc",
        reduce_only=True,
        close=False
    ),
    trigger=FuturesPriceTrigger(
        strategy_type=0,
        price_type=1,
        price=str(tp_price),
        rule=2
    ),
    order_type="plan-close-short-position"
)

try:
    tp_result = futures_api.create_price_triggered_order(settle, tp_order)
    print(f"   ✅ TP ордер создан! ID: {tp_result.id}")
except Exception as e:
    print(f"   ❌ Ошибка TP: {e}")

# 9. Создаём SL ордер (положительный size)
print("\n📝 Создаём SL ордер...")
sl_order = FuturesPriceTriggeredOrder(
    initial=FuturesInitialOrder(
        contract=contract,
        size=size,
        price="0",
        tif="ioc",
        reduce_only=True,
        close=False
    ),
    trigger=FuturesPriceTrigger(
        strategy_type=0,
        price_type=1,
        price=str(sl_price),
        rule=1
    ),
    order_type="plan-close-short-position"
)

try:
    sl_result = futures_api.create_price_triggered_order(settle, sl_order)
    print(f"   ✅ SL ордер создан! ID: {sl_result.id}")
except Exception as e:
    print(f"   ❌ Ошибка SL: {e}")

print("\n" + "=" * 60)
print("✅ SHORT тест завершён!")
print("=" * 60)

# 10. Спрашиваем, закрыть ли позицию
close_choice = input("\nЗакрыть позицию и отменить TP/SL? (yes/no): ").strip().lower()
if close_choice in ['yes', 'y']:
    print("\n🔒 Закрываем позицию...")
    close_order = FuturesOrder(
        contract=contract,
        size="0",
        price="0",
        tif="ioc",
        reduce_only=True,
        auto_size="close_short"
    )
    close_result = futures_api.create_futures_order(settle, close_order)
    print(f"   Результат закрытия: {close_result.status}")
    
    print("\n🗑️ Отменяем TP/SL ордера...")
    try:
        futures_api.cancel_price_triggered_orders(settle, contract=contract)
        print("   ✅ Ордера отменены")
    except Exception as e:
        print(f"   ❌ Ошибка отмены: {e}")
    
    print("\n✅ Тест завершен, всё очищено")
else:
    print("\n⚠️ Позиция и TP/SL остались открытыми!")
