# simple_bot.py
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

def get_position():
    """Получить текущую позицию по BTC"""
    positions = futures_api.list_positions(settle)
    for p in positions:
        if p.contract == "BTC_USDT":
            size = float(p.size)
            if size != 0:
                return {"size": size, "side": "long" if size > 0 else "short"}
    return {"size": 0, "side": None}

def close_position():
    """Закрыть позицию"""
    pos = get_position()
    if pos["size"] == 0:
        print("Нет позиции для закрытия")
        return False
    
    close_side = "sell" if pos["side"] == "long" else "buy"
    size = abs(int(pos["size"]))
    
    print(f"Закрываем {pos['side']} позицию: {size} контрактов")
    
    order = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
    order.side = close_side
    
    result = futures_api.create_futures_order(settle, order)
    print(f"Результат: {result.status}")
    return result.status == "finished"

def open_long(amount_usdt=10):
    """Открыть LONG"""
    pos = get_position()
    if pos["size"] != 0:
        print(f"Есть открытая позиция {pos['side']} {pos['size']}. Сначала закройте её!")
        return False
    
    info = futures_api.get_futures_contract(settle, "BTC_USDT")
    price = float(info.mark_price)
    quanto = float(info.quanto_multiplier)
    
    size = max(1, round(amount_usdt / (price * quanto)))
    
    print(f"Открываем LONG: {size} контрактов")
    
    order = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
    order.side = "buy"
    
    result = futures_api.create_futures_order(settle, order)
    print(f"Результат: {result.status}")
    if result.status == "finished":
        print(f"Цена: ${result.fill_price}")
    return result.status == "finished"

def open_short(amount_usdt=10):
    """Открыть SHORT"""
    pos = get_position()
    if pos["size"] != 0:
        print(f"Есть открытая позиция {pos['side']} {pos['size']}. Сначала закройте её!")
        return False
    
    info = futures_api.get_futures_contract(settle, "BTC_USDT")
    price = float(info.mark_price)
    quanto = float(info.quanto_multiplier)
    
    size = max(1, round(amount_usdt / (price * quanto)))
    
    print(f"Открываем SHORT: {size} контрактов")
    
    order = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
    order.side = "sell"
    
    result = futures_api.create_futures_order(settle, order)
    print(f"Результат: {result.status}")
    if result.status == "finished":
        print(f"Цена: ${result.fill_price}")
    return result.status == "finished"

def main():
    print("="*60)
    print("ПРОСТЕЙШИЙ ТОРГОВЫЙ БОТ")
    print("="*60)
    
    while True:
        pos = get_position()
        print(f"\n💰 Статус: {pos['side'].upper() if pos['size'] != 0 else 'НЕТ ПОЗИЦИИ'} {abs(pos['size']) if pos['size'] != 0 else ''}")
        
        print("\n1. LONG")
        print("2. SHORT")
        print("3. ЗАКРЫТЬ")
        print("4. Выход")
        
        choice = input("\nВыбор: ").strip()
        
        if choice == "1":
            open_long()
        elif choice == "2":
            open_short()
        elif choice == "3":
            close_position()
        elif choice == "4":
            break
        
        input("\nНажмите Enter...")

if __name__ == "__main__":
    main()
