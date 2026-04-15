# main_simple.py
from gateio_futures import GateioFuturesTrader
import config

def main():
    print("="*60)
    print("GATE.IO ФЬЮЧЕРСНЫЙ ТРЕЙДИНГ БОТ")
    print("="*60)
    
    if config.GATE_API_KEY == "your_api_key_here" or not config.GATE_API_KEY:
        print("\n❌ API ключи не настроены!")
        return
    
    trader = GateioFuturesTrader()
    balance = trader.get_available_balance()
    print(f"\n💰 Доступный баланс: {balance:.2f} USDT")
    
    if balance < 7:
        print(f"\n⚠️ Баланс меньше 7 USDT, торговля BTC_USDT невозможна")
        print(f"   Переведите USDT на фьючерсный счет")
        return
    
    while True:
        print("\n" + "="*60)
        print("1. 📈 LONG (купить, ставка на рост)")
        print("2. 📉 SHORT (продать, ставка на падение)")
        print("3. 📊 Показать позиции")
        print("4. 🔄 Закрыть все позиции")
        print("5. 🚪 Выход")
        
        choice = input("\nВыбор (1-5): ").strip()
        
        if choice == "1":
            contract = input("Контракт (BTC_USDT): ").strip().upper() or "BTC_USDT"
            amount = float(input("Сумма USDT (10): ") or "10")
            leverage = int(input("Плечо (1): ") or "1")
            
            print(f"\n📝 ПОДТВЕРЖДЕНИЕ: LONG {contract} на {amount} USDT, плечо {leverage}x")
            confirm = input("Подтвердить? (yes/no): ").strip().lower()
            
            if confirm in ['yes', 'y']:
                result = trader.open_long(contract, amount, leverage)
                if result.get("status") == "finished":
                    print(f"\n✅ LONG открыт! Цена: ${result.get('fill_price')}")
                else:
                    print(f"\n❌ Ошибка: {result}")
            else:
                print("❌ Отменено")
        
        elif choice == "2":
            contract = input("Контракт (BTC_USDT): ").strip().upper() or "BTC_USDT"
            amount = float(input("Сумма USDT (10): ") or "10")
            leverage = int(input("Плечо (1): ") or "1")
            
            print(f"\n📝 ПОДТВЕРЖДЕНИЕ: SHORT {contract} на {amount} USDT, плечо {leverage}x")
            confirm = input("Подтвердить? (yes/no): ").strip().lower()
            
            if confirm in ['yes', 'y']:
                result = trader.open_short(contract, amount, leverage)
                if result.get("status") == "finished":
                    print(f"\n✅ SHORT открыт! Цена: ${result.get('fill_price')}")
                else:
                    print(f"\n❌ Ошибка: {result}")
            else:
                print("❌ Отменено")
        
        elif choice == "3":
            positions = trader.get_positions()
            if positions:
                print("\n📊 ОТКРЫТЫЕ ПОЗИЦИИ:")
                for pos in positions:
                    print(f"\n  {pos.get('contract')}")
                    print(f"    Сторона: {pos.get('side').upper()}")
                    print(f"    Размер: {pos.get('display_size')} контрактов")
                    print(f"    Цена входа: ${float(pos.get('entry_price', 0)):.2f}")
                    pnl = float(pos.get('unrealised_pnl', 0))
                    print(f"    PnL: {pnl:.2f} USDT")
            else:
                print("\n📊 Нет открытых позиций")
        
        elif choice == "4":
            confirm = input("\nЗакрыть ВСЕ позиции? (yes/no): ").strip().lower()
            if confirm in ['yes', 'y']:
                trader.close_all_positions()
            else:
                print("❌ Отменено")
        
        elif choice == "5":
            print("\n👋 До свидания!")
            break
        
        else:
            print("\n❌ Неверный выбор")
        
        input("\nНажмите Enter...")

if __name__ == "__main__":
    main()
