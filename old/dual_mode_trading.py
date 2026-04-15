# dual_mode_trading.py
import gate_api
from gate_api import FuturesApi, FuturesOrder
import config
import time

configuration = gate_api.Configuration()
configuration.host = config.BASE_URL
configuration.key = config.GATE_API_KEY
configuration.secret = config.GATE_API_SECRET

api_client = gate_api.ApiClient(configuration)
futures_api = FuturesApi(api_client)
settle = "usdt"

def get_positions():
    """Получить текущие позиции"""
    positions = futures_api.list_positions(settle)
    result = {"long": 0, "short": 0}
    for p in positions:
        size = float(p.size)
        if size > 0:
            result["long"] = size
        elif size < 0:
            result["short"] = abs(size)
    return result

def open_long(contract, amount_usdt=10, leverage=1):
    """Открыть LONG позицию"""
    info = futures_api.get_futures_contract(settle, contract)
    price = float(info.mark_price)
    quanto = float(info.quanto_multiplier)
    size = max(1, round(amount_usdt / (price * quanto)))
    
    futures_api.update_position_leverage(settle, contract, leverage)
    
    order = FuturesOrder(contract=contract, size=str(size), price="0", tif="ioc")
    result = futures_api.create_futures_order(settle, order)
    
    if result.status == "finished":
        print(f"✅ LONG открыт! {size} контрактов @ ${result.fill_price}")
    return result

def open_short(contract, amount_usdt=10, leverage=1):
    """Открыть SHORT позицию"""
    info = futures_api.get_futures_contract(settle, contract)
    price = float(info.mark_price)
    quanto = float(info.quanto_multiplier)
    size = max(1, round(amount_usdt / (price * quanto)))
    
    futures_api.update_position_leverage(settle, contract, leverage)
    
    # SHORT = отрицательный size
    order = FuturesOrder(contract=contract, size=str(-size), price="0", tif="ioc")
    result = futures_api.create_futures_order(settle, order)
    
    if result.status == "finished":
        print(f"✅ SHORT открыт! {size} контрактов @ ${result.fill_price}")
    return result

def close_long(contract, size=None):
    """Закрыть LONG позицию (отправить SHORT того же размера)"""
    if size is None:
        positions = get_positions()
        size = positions["long"]
    
    if size == 0:
        print("Нет LONG позиции для закрытия")
        return None
    
    # Закрываем LONG = отправляем SHORT (отрицательный size)
    order = FuturesOrder(contract=contract, size=str(-int(size)), price="0", tif="ioc")
    result = futures_api.create_futures_order(settle, order)
    
    if result.status == "finished":
        print(f"✅ LONG закрыт! {size} контрактов")
    return result

def close_short(contract, size=None):
    """Закрыть SHORT позицию (отправить LONG того же размера)"""
    if size is None:
        positions = get_positions()
        size = positions["short"]
    
    if size == 0:
        print("Нет SHORT позиции для закрытия")
        return None
    
    # Закрываем SHORT = отправляем LONG (положительный size)
    order = FuturesOrder(contract=contract, size=str(int(size)), price="0", tif="ioc")
    result = futures_api.create_futures_order(settle, order)
    
    if result.status == "finished":
        print(f"✅ SHORT закрыт! {size} контрактов")
    return result

def close_all(contract):
    """Закрыть все позиции по контракту"""
    positions = get_positions()
    
    if positions["long"] > 0:
        print(f"\n🔄 Закрываем LONG: {positions['long']} контрактов")
        close_long(contract, positions["long"])
        time.sleep(0.5)
    
    if positions["short"] > 0:
        print(f"🔄 Закрываем SHORT: {positions['short']} контрактов")
        close_short(contract, positions["short"])
        time.sleep(0.5)
    
    print("✅ Все позиции закрыты")

def main():
    print("="*60)
    print("DUAL MODE ТОРГОВЛЯ")
    print("="*60)
    
    contract = "BTC_USDT"
    
    while True:
        positions = get_positions()
        print(f"\n📊 ТЕКУЩИЕ ПОЗИЦИИ:")
        print(f"   LONG:  {positions['long']} контрактов")
        print(f"   SHORT: {positions['short']} контрактов")
        
        print("\n" + "="*40)
        print("1. 📈 ОТКРЫТЬ LONG")
        print("2. 📉 ОТКРЫТЬ SHORT")
        print("3. 🔒 ЗАКРЫТЬ LONG")
        print("4. 🔓 ЗАКРЫТЬ SHORT")
        print("5. 🔄 ЗАКРЫТЬ ВСЁ")
        print("6. 🚪 ВЫХОД")
        
        choice = input("\nВыбор: ").strip()
        
        if choice == "1":
            amount = float(input("Сумма USDT (10): ") or "10")
            leverage = int(input("Плечо (1): ") or "1")
            open_long(contract, amount, leverage)
            
        elif choice == "2":
            amount = float(input("Сумма USDT (10): ") or "10")
            leverage = int(input("Плечо (1): ") or "1")
            open_short(contract, amount, leverage)
            
        elif choice == "3":
            if positions["long"] > 0:
                close_long(contract)
            else:
                print("❌ Нет LONG позиции для закрытия")
                
        elif choice == "4":
            if positions["short"] > 0:
                close_short(contract)
            else:
                print("❌ Нет SHORT позиции для закрытия")
                
        elif choice == "5":
            if positions["long"] > 0 or positions["short"] > 0:
                confirm = input("Закрыть ВСЕ позиции? (yes/no): ").strip().lower()
                if confirm in ['yes', 'y']:
                    close_all(contract)
            else:
                print("❌ Нет открытых позиций")
                
        elif choice == "6":
            print("👋 До свидания!")
            break
        
        input("\nНажмите Enter...")

if __name__ == "__main__":
    main()
