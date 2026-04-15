# close_all_positions.py
import gate_api
from gate_api import FuturesApi, FuturesOrder
from gate_api.rest import ApiException
import config

def main():
    print("="*60)
    print("ЗАКРЫТИЕ ВСЕХ ФЬЮЧЕРСНЫХ ПОЗИЦИЙ")
    print("="*60)
    
    # Настройка подключения
    configuration = gate_api.Configuration()
    configuration.host = config.BASE_URL
    configuration.key = config.GATE_API_KEY
    configuration.secret = config.GATE_API_SECRET
    
    api_client = gate_api.ApiClient(configuration)
    futures_api = FuturesApi(api_client)
    settle = "usdt"
    
    try:
        # Получаем все позиции
        print("\n📊 Получение списка позиций...")
        positions = futures_api.list_positions(settle)
        
        # Проверяем, есть ли открытые позиции
        open_positions = []
        for p in positions:
            size = float(p.size)
            if size != 0:
                open_positions.append({
                    "contract": p.contract,
                    "size": size,
                    "side": "LONG" if size > 0 else "SHORT",
                    "entry_price": float(p.entry_price),
                    "mark_price": float(p.mark_price)
                })
        
        if not open_positions:
            print("\n✅ Нет открытых позиций для закрытия")
            return
        
        # Показываем открытые позиции
        print(f"\n📋 Найдено {len(open_positions)} открытых позиций:")
        for pos in open_positions:
            print(f"\n   Контракт: {pos['contract']}")
            print(f"   Сторона: {pos['side']}")
            print(f"   Размер: {abs(pos['size'])} контрактов")
            print(f"   Цена входа: ${pos['entry_price']:.2f}")
            print(f"   Текущая цена: ${pos['mark_price']:.2f}")
        
        # Подтверждение
        print("\n" + "="*60)
        confirm = input("Закрыть ВСЕ эти позиции? (yes/no): ").strip().lower()
        
        if confirm not in ['yes', 'y']:
            print("❌ Отменено")
            return
        
        # Закрываем каждую позицию
        print("\n🔄 Закрытие позиций...")
        print("-" * 40)
        
        for pos in open_positions:
            contract = pos['contract']
            size = abs(pos['size'])
            side = pos['side']
            
            # Определяем сторону для закрытия
            close_side = "sell" if side == "LONG" else "buy"
            
            print(f"\n   Закрытие {side} {contract}: {size} контрактов")
            
            try:
                # Создаем ордер на закрытие
                order = FuturesOrder(
                    contract=contract,
                    size=str(int(size)),
                    price="0",  # рыночный ордер
                    tif="ioc"   # Immediate or Cancel
                )
                order.side = close_side
                
                result = futures_api.create_futures_order(settle, order)
                
                if result.status == "finished":
                    print(f"   ✅ {contract} закрыт! Цена: ${result.fill_price}")
                else:
                    print(f"   ❌ Ошибка: {result.status}")
                    
            except ApiException as e:
                print(f"   ❌ Ошибка API: {e}")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
        
        # Проверяем результат
        print("\n" + "="*40)
        print("📊 ПРОВЕРКА РЕЗУЛЬТАТА")
        
        positions_after = futures_api.list_positions(settle)
        still_open = []
        for p in positions_after:
            if float(p.size) != 0:
                still_open.append(p.contract)
        
        if still_open:
            print(f"⚠️ Всё ещё открыты: {still_open}")
        else:
            print("✅ ВСЕ ПОЗИЦИИ УСПЕШНО ЗАКРЫТЫ!")
            
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
