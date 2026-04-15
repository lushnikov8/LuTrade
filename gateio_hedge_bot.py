# gateio_hedge_bot.py
import gate_api
from gate_api import FuturesApi, FuturesOrder, FuturesPriceTriggeredOrder, FuturesPriceTrigger, FuturesInitialOrder
import config
import time

class GateioHedgeBot:
    """Торговый бот для Gate.io в двустороннем режиме (Hedge Mode)"""
    
    def __init__(self):
        configuration = gate_api.Configuration()
        configuration.host = config.BASE_URL
        configuration.key = config.GATE_API_KEY
        configuration.secret = config.GATE_API_SECRET
        
        self.api_client = gate_api.ApiClient(configuration)
        self.futures_api = FuturesApi(self.api_client)
        self.settle = "usdt"
        
        print("=" * 60)
        print("🚀 GATE.IO HEDGE MODE БОТ")
        print("=" * 60)
    
    def get_contract_info(self, contract: str):
        """Получить информацию о контракте"""
        try:
            return self.futures_api.get_futures_contract(self.settle, contract)
        except Exception as e:
            print(f"❌ Контракт {contract} не найден!")
            return None
    
    def get_balance(self):
        """Получить доступный баланс"""
        account = self.futures_api.list_futures_accounts(self.settle)
        return float(account.available)
    
    def get_price_step(self, contract: str) -> float:
        """Получить шаг цены для контракта"""
        info = self.get_contract_info(contract)
        if info and hasattr(info, 'order_price_round'):
            step = float(info.order_price_round)
            if step < 0.000001:
                return 0.000001
            return step
        return 0.1
    
    def round_price(self, price: float, price_step: float) -> float:
        """Округлить цену до шага цены"""
        if price_step <= 0:
            return price
        rounded = round(price / price_step) * price_step
        step_str = f"{price_step:.10f}".rstrip('0')
        if '.' in step_str:
            decimals = len(step_str.split('.')[1])
        else:
            decimals = 0
        return round(rounded, decimals)
    
    def calculate_size(self, contract: str, amount_usdt: float, leverage: int = 1) -> int:
        """Рассчитать количество контрактов"""
        info = self.get_contract_info(contract)
        if not info:
            return 0
        price = float(info.mark_price)
        quanto = float(info.quanto_multiplier)
        size = amount_usdt * leverage / (price * quanto)
        return max(1, round(size))
    
    def get_contract_value(self, contract: str) -> float:
        """Получить стоимость 1 контракта в USDT"""
        info = self.get_contract_info(contract)
        if not info:
            return 0
        price = float(info.mark_price)
        quanto = float(info.quanto_multiplier)
        return price * quanto
    
    def check_balance_for_trade(self, contract: str, amount_usdt: float = 10, leverage: int = 1) -> tuple:
        """
        Проверить достаточно ли средств для сделки
        Возвращает (достаточно, сообщение, стоимость_1_контракта, нужная_маржа)
        """
        info = self.get_contract_info(contract)
        if not info:
            return False, "❌ Контракт не найден", 0, 0
        
        price = float(info.mark_price)
        quanto = float(info.quanto_multiplier)
        
        # Стоимость 1 контракта в USDT
        contract_value = price * quanto
        
        # Нужно минимум на 1 контракт
        needed = contract_value * 1
        
        # Доступный баланс
        balance = self.get_balance()
        
        if balance < needed:
            msg = (f"❌ НЕДОСТАТОЧНО СРЕДСТВ!\n"
                   f"   1 контракт {contract} = ${contract_value:.4f} USDT\n"
                   f"   Нужно минимум: ${needed:.2f} USDT\n"
                   f"   У вас доступно: ${balance:.2f} USDT\n"
                   f"   Не хватает: ${needed - balance:.2f} USDT")
            return False, msg, contract_value, needed
        else:
            msg = f"✅ Средств достаточно. 1 контракт = ${contract_value:.4f} USDT"
            return True, msg, contract_value, needed
    
    def open_long(self, contract: str, amount_usdt: float = 10, leverage: int = 1,
                  tp_percent: float = 10, sl_percent: float = 10):
        """Открыть LONG позицию с TP/SL"""
        
        # Проверяем достаточно ли средств
        enough, msg, contract_value, needed = self.check_balance_for_trade(contract, amount_usdt, leverage)
        print(f"\n{msg}")
        
        if not enough:
            return None
        
        # Рассчитываем размер
        size = self.calculate_size(contract, amount_usdt, leverage)
        if size == 0:
            return None
        
        # Устанавливаем плечо
        self.futures_api.update_position_leverage(self.settle, contract, leverage)
        
        # Получаем информацию о контракте
        info = self.get_contract_info(contract)
        current_price = float(info.mark_price)
        price_step = self.get_price_step(contract)
        
        print(f"\n📈 ОТКРЫТИЕ LONG {contract}")
        print(f"   Сумма: {amount_usdt} USDT, Плечо: {leverage}x")
        print(f"   Размер: {size} контрактов")
        print(f"   Цена: ${current_price:.6f}")
        
        # Открываем LONG (положительный size)
        order = FuturesOrder(contract=contract, size=str(size), price="0", tif="ioc")
        result = self.futures_api.create_futures_order(self.settle, order)
        
        if result.status != "finished":
            print(f"❌ Ошибка: {result.status}")
            return None
        
        entry_price = float(result.fill_price)
        print(f"✅ LONG открыт! Цена: ${entry_price:.6f}")
        
        # Устанавливаем TP/SL
        self.set_tp_sl_for_long(contract, size, entry_price, price_step, tp_percent, sl_percent)
        
        return result
    
    def open_short(self, contract: str, amount_usdt: float = 10, leverage: int = 1,
                   tp_percent: float = 10, sl_percent: float = 10):
        """Открыть SHORT позицию с TP/SL"""
        
        # Проверяем достаточно ли средств
        enough, msg, contract_value, needed = self.check_balance_for_trade(contract, amount_usdt, leverage)
        print(f"\n{msg}")
        
        if not enough:
            return None
        
        # Рассчитываем размер
        size = self.calculate_size(contract, amount_usdt, leverage)
        if size == 0:
            return None
        
        # Устанавливаем плечо
        self.futures_api.update_position_leverage(self.settle, contract, leverage)
        
        # Получаем информацию о контракте
        info = self.get_contract_info(contract)
        current_price = float(info.mark_price)
        price_step = self.get_price_step(contract)
        
        print(f"\n📉 ОТКРЫТИЕ SHORT {contract}")
        print(f"   Сумма: {amount_usdt} USDT, Плечо: {leverage}x")
        print(f"   Размер: {size} контрактов")
        print(f"   Цена: ${current_price:.6f}")
        
        # Открываем SHORT (отрицательный size)
        order = FuturesOrder(contract=contract, size=str(-size), price="0", tif="ioc")
        result = self.futures_api.create_futures_order(self.settle, order)
        
        if result.status != "finished":
            print(f"❌ Ошибка: {result.status}")
            return None
        
        entry_price = float(result.fill_price)
        print(f"✅ SHORT открыт! Цена: ${entry_price:.6f}")
        
        # Устанавливаем TP/SL
        self.set_tp_sl_for_short(contract, size, entry_price, price_step, tp_percent, sl_percent)
        
        return result
    
    def set_tp_sl_for_long(self, contract: str, size: int, entry_price: float, 
                           price_step: float, tp_percent: float = 10, sl_percent: float = 10):
        """Установить TP/SL для LONG позиции"""
        
        tp_price_raw = entry_price * (1 + tp_percent / 100)
        sl_price_raw = entry_price * (1 - sl_percent / 100)
        
        tp_price = self.round_price(tp_price_raw, price_step)
        sl_price = self.round_price(sl_price_raw, price_step)
        
        tp_real_percent = (tp_price / entry_price - 1) * 100
        sl_real_percent = (1 - sl_price / entry_price) * 100
        
        print(f"\n🎯 Установка TP/SL для LONG:")
        print(f"   TP: ${tp_price:.6f} ({tp_real_percent:.2f}%)")
        print(f"   SL: ${sl_price:.6f} ({sl_real_percent:.2f}%)")
        
        # TP ордер
        tp_order = FuturesPriceTriggeredOrder(
            initial=FuturesInitialOrder(
                contract=contract,
                size=-size,
                price="0",
                tif="ioc",
                reduce_only=True,
                close=False
            ),
            trigger=FuturesPriceTrigger(
                strategy_type=0,
                price_type=1,
                price=str(tp_price),
                rule=1
            ),
            order_type="plan-close-long-position"
        )
        
        try:
            tp_result = self.futures_api.create_price_triggered_order(self.settle, tp_order)
            print(f"   ✅ TP ордер создан! ID: {tp_result.id}")
        except Exception as e:
            print(f"   ❌ Ошибка TP: {e}")
        
        # SL ордер
        sl_order = FuturesPriceTriggeredOrder(
            initial=FuturesInitialOrder(
                contract=contract,
                size=-size,
                price="0",
                tif="ioc",
                reduce_only=True,
                close=False
            ),
            trigger=FuturesPriceTrigger(
                strategy_type=0,
                price_type=1,
                price=str(sl_price),
                rule=2
            ),
            order_type="plan-close-long-position"
        )
        
        try:
            sl_result = self.futures_api.create_price_triggered_order(self.settle, sl_order)
            print(f"   ✅ SL ордер создан! ID: {sl_result.id}")
        except Exception as e:
            print(f"   ❌ Ошибка SL: {e}")
    
    def set_tp_sl_for_short(self, contract: str, size: int, entry_price: float,
                            price_step: float, tp_percent: float = 10, sl_percent: float = 10):
        """Установить TP/SL для SHORT позиции"""
        
        tp_price_raw = entry_price * (1 - tp_percent / 100)
        sl_price_raw = entry_price * (1 + sl_percent / 100)
        
        tp_price = self.round_price(tp_price_raw, price_step)
        sl_price = self.round_price(sl_price_raw, price_step)
        
        tp_real_percent = (1 - tp_price / entry_price) * 100
        sl_real_percent = (sl_price / entry_price - 1) * 100
        
        print(f"\n🎯 Установка TP/SL для SHORT:")
        print(f"   TP: ${tp_price:.6f} ({tp_real_percent:.2f}%)")
        print(f"   SL: ${sl_price:.6f} ({sl_real_percent:.2f}%)")
        
        # TP ордер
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
            tp_result = self.futures_api.create_price_triggered_order(self.settle, tp_order)
            print(f"   ✅ TP ордер создан! ID: {tp_result.id}")
        except Exception as e:
            print(f"   ❌ Ошибка TP: {e}")
        
        # SL ордер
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
            sl_result = self.futures_api.create_price_triggered_order(self.settle, sl_order)
            print(f"   ✅ SL ордер создан! ID: {sl_result.id}")
        except Exception as e:
            print(f"   ❌ Ошибка SL: {e}")
    
    def get_positions(self, contract: str = None):
        """Получить текущие позиции"""
        positions = self.futures_api.list_positions(self.settle)
        result = {"long": 0, "short": 0}
        for p in positions:
            if contract and p.contract != contract:
                continue
            size = float(p.size)
            if size > 0:
                result["long"] = size
            elif size < 0:
                result["short"] = abs(size)
        return result
    
    def close_long(self, contract: str):
        """Закрыть LONG позицию"""
        print(f"\n🔒 Закрываем LONG позицию {contract}")
        order = FuturesOrder(
            contract=contract,
            size="0",
            price="0",
            tif="ioc",
            reduce_only=True,
            auto_size="close_long"
        )
        result = self.futures_api.create_futures_order(self.settle, order)
        if result.status == "finished":
            print(f"   ✅ LONG позиция закрыта!")
        return result
    
    def close_short(self, contract: str):
        """Закрыть SHORT позицию"""
        print(f"\n🔒 Закрываем SHORT позицию {contract}")
        order = FuturesOrder(
            contract=contract,
            size="0",
            price="0",
            tif="ioc",
            reduce_only=True,
            auto_size="close_short"
        )
        result = self.futures_api.create_futures_order(self.settle, order)
        if result.status == "finished":
            print(f"   ✅ SHORT позиция закрыта!")
        return result
    
    def close_all(self, contract: str):
        """Закрыть все позиции по контракту"""
        positions = self.get_positions(contract)
        if positions["long"] > 0:
            self.close_long(contract)
            time.sleep(0.5)
        if positions["short"] > 0:
            self.close_short(contract)
            time.sleep(0.5)
        print("✅ Все позиции закрыты")
    
    def cancel_all_orders(self, contract: str):
        """Отменить все TP/SL ордера"""
        try:
            self.futures_api.cancel_price_triggered_orders(self.settle, contract=contract)
            print("✅ Все TP/SL ордера отменены")
        except Exception as e:
            print(f"❌ Ошибка: {e}")


if __name__ == "__main__":
    print("Модуль GateioHedgeBot загружен")
    print("Используй: from gateio_hedge_bot import GateioHedgeBot")
