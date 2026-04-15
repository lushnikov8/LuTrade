# simple_main.py
from gateio_futures import GateioFuturesTrader

# Создаем экземпляр трейдера
trader = GateioFuturesTrader()

# Открываем LONG позицию
main_order, tp_order, sl_order = trader.open_position(
    contract="BTC_USDT",
    side="long",        # "long" или "short"
    amount_usdt=10,     # 10 USDT
    leverage=1,         # 1x
    tp_roi=10,          # 10% TP
    sl_roi=10           # 10% SL
)

print(f"Ордер ID: {main_order.get('id')}")
print(f"Статус: {main_order.get('status')}")
