# gateio_futures.py
import gate_api
from gate_api import FuturesApi, FuturesOrder
from gate_api.rest import ApiException
import config
from typing import Dict, Optional, Tuple, List
import time

class GateioFuturesTrader:
    """Класс для работы с фьючерсами Gate.io"""
    
    def __init__(self):
        configuration = gate_api.Configuration()
        configuration.host = config.BASE_URL
        configuration.key = config.GATE_API_KEY
        configuration.secret = config.GATE_API_SECRET
        
        self.api_client = gate_api.ApiClient(configuration)
        self.futures_api = FuturesApi(self.api_client)
        self.settle = config.FUTURES_SETTLE
        
        print(f"🚀 Gate.io фьючерсный трейдер инициализирован")
    
    def set_leverage(self, contract: str, leverage: int) -> Dict:
        """Установка плеча"""
        try:
            position = self.futures_api.update_position_leverage(self.settle, contract, leverage)
            print(f"✓ Плечо {leverage}x установлено для {contract}")
            return position.to_dict()
        except ApiException as e:
            print(f"✗ Ошибка установки плеча: {e}")
            raise
    
    def get_contract_info(self, contract: str) -> Dict:
        """Получение информации о контракте"""
        try:
            return self.futures_api.get_futures_contract(self.settle, contract).to_dict()
        except ApiException as e:
            print(f"✗ Ошибка: {e}")
            raise
    
    def calculate_contract_size(self, amount_usdt: float, price: float, leverage: int, quanto_multiplier: float) -> str:
        """Расчет количества контрактов"""
        position_value = amount_usdt * leverage
        contract_value = price * quanto_multiplier
        num_contracts = position_value / contract_value
        num_contracts = max(1, round(num_contracts))
        return str(int(num_contracts))
    
    def place_market_order(self, contract: str, side: str, size: str) -> Dict:
        """
        Размещение рыночного ордера
        side: "buy" - LONG, "sell" - SHORT
        """
        order = FuturesOrder(
            contract=contract,
            size=size,
            price="0",  # 0 = рыночный ордер
            tif="ioc"
        )
        order.side = side  # "buy" или "sell"
        
        print(f"   → Отправка ордера: {side.upper()} {size} {contract}")
        
        try:
            result = self.futures_api.create_futures_order(self.settle, order)
            print(f"   ✓ Ордер исполнен! ID={result.id}")
            return result.to_dict()
        except ApiException as e:
            print(f"   ✗ Ошибка: {e}")
            raise
    
    def open_long(self, contract: str, amount_usdt: float, leverage: int = 1) -> Dict:
        """Открыть LONG позицию (покупка)"""
        print(f"\n📈 ОТКРЫТИЕ LONG ПОЗИЦИИ")
        print(f"   Контракт: {contract}")
        print(f"   Сумма: {amount_usdt} USDT")
        print(f"   Плечо: {leverage}x")
        
        info = self.get_contract_info(contract)
        price = float(info.get("mark_price", 0))
        quanto = float(info.get("quanto_multiplier", 1))
        
        print(f"   Текущая цена: ${price:.2f}")
        
        self.set_leverage(contract, leverage)
        size = self.calculate_contract_size(amount_usdt, price, leverage, quanto)
        print(f"   Размер: {size} контрактов")
        
        # LONG = BUY
        return self.place_market_order(contract, "buy", size)
    
    def open_short(self, contract: str, amount_usdt: float, leverage: int = 1) -> Dict:
        """Открыть SHORT позицию (продажа)"""
        print(f"\n📉 ОТКРЫТИЕ SHORT ПОЗИЦИИ")
        print(f"   Контракт: {contract}")
        print(f"   Сумма: {amount_usdt} USDT")
        print(f"   Плечо: {leverage}x")
        
        info = self.get_contract_info(contract)
        price = float(info.get("mark_price", 0))
        quanto = float(info.get("quanto_multiplier", 1))
        
        print(f"   Текущая цена: ${price:.2f}")
        
        self.set_leverage(contract, leverage)
        size = self.calculate_contract_size(amount_usdt, price, leverage, quanto)
        print(f"   Размер: {size} контрактов")
        
        # SHORT = SELL
        return self.place_market_order(contract, "sell", size)
    
    def get_available_balance(self) -> float:
        """Получение доступного баланса"""
        try:
            account = self.futures_api.list_futures_accounts(self.settle)
            return float(account.available)
        except Exception as e:
            print(f"✗ Ошибка: {e}")
            raise
    
    def get_positions(self) -> List[Dict]:
        """Получение всех позиций"""
        try:
            positions = self.futures_api.list_positions(self.settle)
            result = []
            for p in positions:
                pos = p.to_dict()
                size = float(pos.get("size", 0))
                if size > 0:
                    pos["side"] = "long"
                    pos["display_size"] = size
                elif size < 0:
                    pos["side"] = "short"
                    pos["display_size"] = abs(size)
                else:
                    continue
                result.append(pos)
            return result
        except Exception as e:
            print(f"✗ Ошибка: {e}")
            raise
    
    def close_all_positions(self) -> None:
        """Закрыть все позиции"""
        positions = self.get_positions()
        if not positions:
            print("Нет открытых позиций")
            return
        
        print(f"\n🔄 Закрытие {len(positions)} позиций...")
        for pos in positions:
            contract = pos.get("contract")
            size = pos.get("display_size")
            side = pos.get("side")
            
            close_side = "sell" if side == "long" else "buy"
            size_str = str(int(size))
            
            print(f"   Закрытие {side.upper()} {contract}: {size_str}")
            try:
                self.place_market_order(contract, close_side, size_str)
                time.sleep(0.5)
            except Exception as e:
                print(f"   Ошибка: {e}")
        
        print("✅ Все позиции закрыты")

if __name__ == "__main__":
    print("Модуль Gate.io фьючерсов")
