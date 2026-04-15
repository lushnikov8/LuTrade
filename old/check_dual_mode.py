# check_dual_mode.py
import gate_api
from gate_api import FuturesApi
import config

configuration = gate_api.Configuration()
configuration.host = config.BASE_URL
configuration.key = config.GATE_API_KEY
configuration.secret = config.GATE_API_SECRET

api_client = gate_api.ApiClient(configuration)
futures_api = FuturesApi(api_client)
settle = "usdt"

print("="*60)
print("ПРОВЕРКА РЕЖИМА АККАУНТА")
print("="*60)

try:
    # Получаем информацию об аккаунте
    account = futures_api.list_futures_accounts(settle)
    print(f"\n📊 Информация об аккаунте:")
    print(f"   Баланс: {account.total} USDT")
    print(f"   Доступно: {account.available} USDT")
    
    # Проверяем наличие dual_mode
    if hasattr(account, 'dual_mode'):
        print(f"   Режим хеджирования: {account.dual_mode}")
        if account.dual_mode:
            print("   ✅ Двусторонний режим ВКЛЮЧЕН")
        else:
            print("   ❌ Двусторонний режим ВЫКЛЮЧЕН")
            print("\n   Включите в веб-интерфейсе:")
            print("   Futures → USDT-M → Настройки → Two-Side Position")
    else:
        print("   ⚠️ Поле dual_mode не найдено в ответе")
        
except Exception as e:
    print(f"Ошибка: {e}")

print("\n" + "="*60)
print("ТЕСТ ОТКРЫТИЯ SHORT ЧЕРЕЗ LIBRARY")
print("="*60)

# Теперь тестируем открытие SHORT через библиотеку
try:
    print("\nОткрываем SHORT (side='sell'):")
    
    order = gate_api.FuturesOrder(
        contract="BTC_USDT",
        size="1",
        price="0",
        tif="ioc"
    )
    order.side = "sell"
    
    result = futures_api.create_futures_order(settle, order)
    print(f"Статус: {result.status}")
    
    if result.status == "finished":
        print(f"✅ Ордер исполнен! Цена: ${result.fill_price}")
        
        # Проверяем, что открылось
        import time
        time.sleep(1)
        
        positions = futures_api.list_positions(settle)
        for p in positions:
            size = float(p.size)
            if size != 0:
                print(f"\n📊 Открытая позиция:")
                print(f"   Размер: {size}")
                print(f"   Сторона: {'LONG' if size > 0 else 'SHORT'}")
                
                if size < 0:
                    print("\n   ✅ SHORT открылся корректно!")
                else:
                    print("\n   ❌ Открылся LONG вместо SHORT!")
                    print("   Это баг на стороне Gate.io или в настройках аккаунта")
                
                # Закрываем позицию
                print("\nЗакрываем позицию...")
                close_side = "sell" if size > 0 else "buy"
                close_order = gate_api.FuturesOrder(contract="BTC_USDT", size=str(abs(int(size))), price="0", tif="ioc")
                close_order.side = close_side
                close_result = futures_api.create_futures_order(settle, close_order)
                print(f"Закрытие: {close_result.status}")
        
except Exception as e:
    print(f"Ошибка: {e}")

print("\n" + "="*60)
print("ВЫВОД:")
print("  Если открылся SHORT - всё работает")
print("  Если открылся LONG - проблема на стороне Gate.io")
print("  Обратитесь в поддержку Gate.io с этим скриптом")
print("="*60)
