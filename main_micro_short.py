# main_micro_short.py
from gateio_hedge_bot import GateioHedgeBot

bot = GateioHedgeBot()

# Пример: открыть SHORT позицию на BTC_USDT
#bot.open_short("BTC_USDT", 10, 1, 10, 10)

bot.open_short("RAVE_USDT", 10, 1, 10, 10)

# Закрыть SHORT позицию
#bot.close_short("BTC_USDT")
