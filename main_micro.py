# main_micro.py
from gateio_hedge_bot import GateioHedgeBot

bot = GateioHedgeBot()

# Пример: открыть LONG позицию на BTC_USDT (10 USDT, 1x плечо, TP/SL 10%)
bot.open_long("BTC_USDT", 10, 1, 10, 10)

# Закрыть LONG позицию
bot.close_long("BTC_USDT")
