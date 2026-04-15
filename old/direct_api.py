# direct_api.py
import gate_api
from gate_api import FuturesApi, FuturesOrder
from gate_api.rest import ApiException
import config

# Настройка клиента
configuration = gate_api.Configuration()
configuration.host = config.BASE_URL
configuration.key = config.GATE_API_KEY
configuration.secret = config.GATE_API_SECRET

api_client = gate_api.ApiClient(configuration)
futures_api = FuturesApi(api_client)
settle = "usdt"

def open_long(contract: str, amount_usdt: float, leverage: int = 1):
    """
    Открыть LONG позицию (покупка)
    """
    print(f"\n📈 LONG {contract}")
    
    try:
        # 1. Получаем цену
        contract_info = futures_api.get_futures_contract(settle, contract)
        price = float(contract_info.mark_price)
        quanto = float(contract_info.quanto_multiplier)
        
        # 2. Рассчитываем размер
        position_value = amount_usdt * leverage
        contract_value = price * quanto
        size = position_value / contract_value
        size = max(1, round(size))
        
        print(f"   Цена: ${price:.2f}")
        print(f"   Размер: {size} контрактов")
        
        # 3. Устанавливаем плечо
        futures_api.update_position_leverage(settle, contract, leverage)
        
        # 4. Открываем LONG (BUY)
        order = FuturesOrder(
            contract=contract,
            size=str(size),
            price="0",  # рыночный
            tif="ioc"
        )
        order.side = "buy"  # КЛЮЧЕВОЙ МОМЕНТ: для LONG это "buy"
        
        result = futures_api.create_futures_order(settle, order)
        print(f"   Результат: {result.status}")
        if result.status == "finished":
            print(f"   Цена исполнения: ${result.fill_price}")
        return result
        
    except ApiException as e:
        print(f"   Ошибка: {e}")
        return None

def open_short(contract: str, amount_usdt: float, leverage: int = 1):
    """
    Открыть SHORT позицию (продажа)
    """
    print(f"\n📉 SHORT {contract}")
    
    try:
        # 1. Получаем цену
        contract_info = futures_api.get_futures_contract(settle, contract)
        price = float(contract_info.mark_price)
        quanto = float(contract_info.quanto_multiplier)
        
        # 2. Рассчитываем размер
        position_value = amount_usdt * leverage
        contract_value = price * quanto
        size = position_value / contract_value
        size = max(1, round(size))
        
        print(f"   Цена: ${price:.2f}")
        print(f"   Размер: {size} контрактов")
        
        # 3. Устанавливаем плечо
        futures_api.update_position_leverage(settle, contract, leverage)
        
        # 4. Открываем SHORT (SELL)
        order = FuturesOrder(
            contract=contract,
            size=str(size),
            price="0",  # рыночный
            tif="ioc"
        )
        order.side = "sell"  # КЛЮЧЕВОЙ МОМЕНТ: для SHORT это "sell"
        
        result = futures_api.create_futures_order(settle, order)
        print(f"   Результат: {result.status}")
        if result.status == "finished":
            print(f"   Цена исполнения: ${result.fill_price}")
        return result
        
    except ApiException as e:
        print(f"   Ошибка: {e}")
        return None

def get_positions():
    """Получить открытые позиции"""
    try:
        positions = futures_api.list_positions(settle)
        result = []
        for p in positions:
            size = float(p.size)
            if size != 0:
                result.append({
                    "contract": p.contract,
                    "side": "long" if size > 0 else "short",
                    "size": abs(size),
                    "entry_price": float(p.entry_price),
                    "mark_price": float(p.mark_price),
                    "pnl": float(p.unrealised_pnl)
                })
        return result
    except Exception as e:
        print(f"Ошибка: {e}")
        return []

def close_all_positions():
    """Закрыть все позиции"""
    try:
        positions = futures_api.list_positions(settle)
        for p in positions:
            size = float(p.size)
            if size != 0:
                close_side = "sell" if size > 0 else "buy"
                order = FuturesOrder(
                    contract=p.contract,
                    size=str(abs(size)),
                    price="0",
                    tif="ioc"
                )
                order.side = close_side
                result = futures_api.create_futures_order(settle, order)
                print(f"   Закрыт {p.contract}: {result.status}")
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    print("="*60)
    print("ТЕСТ ОТКРЫТИЯ ПОЗИЦИЙ")
    print("="*60)
    
    # Сначала показываем текущие позиции
    print("\n📊 ТЕКУЩИЕ ПОЗИЦИИ:")
    positions = get_positions()
    if positions:
        for pos in positions:
            print(f"   {pos['contract']}: {pos['side'].upper()} {pos['size']} @ ${pos['entry_price']:.2f} (PnL: {pos['pnl']:.2f})")
    else:
        print("   Нет открытых позиций")
    
    # Спрашиваем что делать
    print("\n" + "="*60)
    print("1. Открыть LONG (тест)")
    print("2. Открыть SHORT (тест)")
    print("3. Закрыть все позиции")
    print("4. Выход")
    
    choice = input("\nВыбор: ").strip()
    
    if choice == "1":
        result = open_long("BTC_USDT", 10, 1)
        if result and result.status == "finished":
            print("\n✅ LONG успешно открыт!")
    elif choice == "2":
        result = open_short("BTC_USDT", 10, 1)
        if result and result.status == "finished":
            print("\n✅ SHORT успешно открыт!")
    elif choice == "3":
        close_all_positions()
        print("\n✅ Все позиции закрыты")
    else:
        print("Выход")
