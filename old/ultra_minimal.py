# ultra_minimal.py
import sys

# Добавляем путь к проекту
sys.path.append('/home/demon/LuTrade')

from gateio_futures import GateioFuturesTrader
import config

def main():
    # Проверяем API ключи
    if config.GATE_API_KEY == "your_api_key_here":
        print("❌ ОШИБКА: Замените API ключи в файле .env!")
        print("\nСоздайте файл .env в папке проекта:")
        print("GATE_API_KEY=ваш_ключ")
        print("GATE_API_SECRET=ваш_секрет")
        print("FUTURES_SETTLE=usdt")
        return
    
    try:
        # Создаем трейдера
        trader = GateioFuturesTrader()
        
        # Проверяем баланс
        balance = trader.get_account_balance()
        print(f"\n💰 Баланс: {balance} USDT")
        
        if balance < 10:
            print("❌ Недостаточно средств для сделки (нужно минимум 10 USDT)")
            return
        
        # Открываем позицию
        print("\n🚀 Открываем позицию...")
        main_order, tp, sl = trader.open_position(
            contract="BTC_USDT",
            side="long",      # long или short
            amount_usdt=10,   # сумма в USDT
            leverage=1,       # плечо
            tp_roi=10,        # take profit 10%
            sl_roi=10         # stop loss 10%
        )
        
        if main_order.get("status") == "finished":
            print(f"\n✅ СДЕЛКА УСПЕШНА!")
            print(f"ID ордера: {main_order.get('id')}")
            print(f"Цена входа: ${main_order.get('fill_price')}")
            print(f"Размер: {main_order.get('size')}")
        else:
            print(f"\n❌ Ошибка: {main_order.get('status')}")
            print(f"Детали: {main_order}")
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    main()
