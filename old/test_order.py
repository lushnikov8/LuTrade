# test_order.py
from gateio_futures import GateioFuturesTrader
import gate_api
from gate_api import FuturesOrder

trader = GateioFuturesTrader()

# Получаем информацию о контракте
contract = "BTC_USDT"
info = trader.get_contract_info(contract)

print("\n=== ИНФОРМАЦИЯ О КОНТРАКТЕ ===")
print(f"Марк цена: {info.get('mark_price')}")
print(f"Мин размер: {info.get('order_size_min')}")
print(f"Шаг размера: {info.get('order_size_step')}")
print(f"Квантовый множитель: {info.get('quanto_multiplier')}")

# Пробуем разные размеры
test_sizes = ["1", "1.0", "2", "3"]

for test_size in test_sizes:
    print(f"\n--- Пробуем размер: {test_size} ---")
    try:
        # Правильный способ создания ордера
        order = FuturesOrder(
            contract=contract,
            size=test_size,
            price="0",
            tif="ioc",
            reduce_only=False,
            close=False
        )
        order.side = "sell"  # Устанавливаем side через свойство
        
        result = trader.futures_api.create_futures_order(trader.settle, order)
        print(f"✅ УСПЕХ! ID: {result.id}")
        # Отменяем ордер
        trader.futures_api.cancel_futures_order(trader.settle, result.id)
        print(f"   Ордер отменен")
        break
    except Exception as e:
        print(f"❌ Ошибка: {e}")
