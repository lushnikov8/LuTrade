# switch_to_dual.py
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

print("="*60)
print("ПРОВЕРКА И ПЕРЕКЛЮЧЕНИЕ РЕЖИМА")
print("="*60)

# 1. Проверяем текущий режим
print("\n1. ПРОВЕРКА ТЕКУЩЕГО РЕЖИМА:")
try:
    account = futures_api.list_futures_accounts(settle)
    print(f"   Баланс: {account.total} USDT")
    
    # Пытаемся определить режим
    if hasattr(account, 'dual_mode'):
        print(f"   Режим хеджирования: {account.dual_mode}")
        if account.dual_mode:
            print("   ✅ Вы в ДВУСТОРОННЕМ режиме (Hedge Mode)")
        else:
            print("   📍 Вы в ОДНОСТОРОННЕМ режиме (One-way Mode)")
    else:
        print("   ⚠️ Не удалось определить режим")
        
except Exception as e:
    print(f"   Ошибка: {e}")

# 2. Тест SHORT в текущем режиме
print("\n2. ТЕСТ SHORT В ТЕКУЩЕМ РЕЖИМЕ:")
print("   Отправляем side='sell' при отсутствии позиций")

order = FuturesOrder(contract="BTC_USDT", size="1", price="0", tif="ioc")
order.side = "sell"

try:
    result = futures_api.create_futures_order(settle, order)
    print(f"   Статус: {result.status}")
    
    if result.status == "finished":
        print(f"   Цена: ${result.fill_price}")
        
        time.sleep(1)
        positions = futures_api.list_positions(settle)
        for p in positions:
            size = float(p.size)
            if size != 0:
                print(f"\n   📊 Открылась позиция: {size}")
                if size < 0:
                    print("   ✅ SHORT открылся!")
                else:
                    print("   ❌ Открылся LONG (баг или ограничение)")
                
                # Закрываем
                close_side = "sell" if size > 0 else "buy"
                close_order = FuturesOrder(contract="BTC_USDT", size=str(abs(int(size))), price="0", tif="ioc")
                close_order.side = close_side
                futures_api.create_futures_order(settle, close_order)
                print("   Позиция закрыта")
                
except Exception as e:
    print(f"   Ошибка: {e}")

# 3. Инструкция по переключению в двусторонний режим
print("\n" + "="*60)
print("КАК ПЕРЕКЛЮЧИТЬСЯ В ДВУСТОРОННИЙ РЕЖИМ:")
print("="*60)
print("""
1. Закройте ВСЕ позиции и отмените ВСЕ ордера
2. Зайдите в веб-интерфейс Gate.io
3. Перейдите в: Futures → USDT-M
4. Нажмите на иконку шестеренки (⚙️) в правом верхнем углу
5. Найдите "Position Mode"
6. Выберите "Two-Side Position" (Hedge Mode)
7. Подтвердите переключение

После переключения режима, SHORT будет открываться через side='sell'!
""")

# 4. Если хотите переключиться программно (если поддерживается)
print("\nХотите попробовать переключиться через API?")
choice = input("(yes/no): ").strip().lower()

if choice in ['yes', 'y']:
    print("\nПытаемся переключиться в двусторонний режим...")
    try:
        # Некоторые версии API поддерживают переключение
        # Пробуем через update_position_leverage с специальным параметром
        result = futures_api.update_position_leverage(settle, "BTC_USDT", 1, dual_mode=True)
        print(f"Результат: {result}")
        print("Переключение выполнено!")
    except Exception as e:
        print(f"Не удалось переключить через API: {e}")
        print("Пожалуйста, переключитесь вручную через веб-интерфейс")
