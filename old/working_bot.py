# working_bot.py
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
    """Получить текущую позицию"""
    positions = futures_api.list_positions(settle)
    for p in positions:
        size = float(p.size)
        if size != 0:
            return {"size": size, "side": "long" if size > 0 else "short"}
    return {"size": 0, "side": None}

def open_long():
    """Открыть LONG"""
    if get_position()["size"] != 0:
        print("❌ Есть открытая позиция! Сначала закройте её в веб-интерфейсе")
        return False
    
    info = futures_api.get_futures_contract(settle, "BTC_USDT")
    price = float(info.mark_price)
    quanto = float(info.quanto_multiplier)
    
    size = 1  # Всегда 1 контракт для простоты
    required = price * quanto * size
    
    print(f"\n📈 ОТКРЫТИЕ LONG")
    print(f"   Цена BTC: ${price:.2f}")
    print(f"   Нужно маржи: ${required:.2f}")
    print(f"   Размер: {size} контракт")
    
    order = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
    order.side = "buy"
    
    result = futures_api.create_futures_order(settle, order)
    if result.status == "finished":
        print(f"✅ LONG открыт! Цена: ${result.fill_price}")
        return True
    else:
        print(f"❌ Ошибка: {result.status}")
        return False

def open_short():
    """Открыть SHORT"""
    if get_position()["size"] != 0:
        print("❌ Есть открытая позиция! Сначала закройте её в веб-интерфейсе")
        return False
    
    info = futures_api.get_futures_contract(settle, "BTC_USDT")
    price = float(info.mark_price)
    quanto = float(info.quanto_multiplier)
    
    size = 1
    required = price * quanto * size
    
    print(f"\n📉 ОТКРЫТИЕ SHORT")
    print(f"   Цена BTC: ${price:.2f}")
    print(f"   Нужно маржи: ${required:.2f}")
    print(f"   Размер: {size} контракт")
    
    order = FuturesOrder(contract="BTC_USDT", size=str(size), price="0", tif="ioc")
    order.side = "sell"
    
    result = futures_api.create_futures_order(settle, order)
    if result.status == "finished":
        print(f"✅ SHORT открыт! Цена: ${result.fill_price}")
        return True
    else:
        print(f"❌ Ошибка: {result.status}")
        return False

def main():
    print("="*60)
    print("ПРОСТОЙ ТОРГОВЫЙ БОТ (РАБОЧАЯ ВЕРСИЯ)")
    print("="*60)
    print("\n⚠️ ВНИМАНИЕ: Позиции закрывайте ТОЛЬКО через веб-интерфейс!")
    
    while True:
        pos = get_position()
        status = f"{pos['side'].upper()} {abs(pos['size'])}" if pos['size'] != 0 else "НЕТ ПОЗИЦИИ"
        print(f"\n💰 Статус: {status}")
        
        print("\n1. LONG")
        print("2. SHORT")
        print("3. Выход")
        
        choice = input("\nВыбор: ").strip()
        
        if choice == "1":
            open_long()
        elif choice == "2":
            open_short()
        elif choice == "3":
            break
        
        input("\nНажмите Enter...")

if __name__ == "__main__":
    main()
