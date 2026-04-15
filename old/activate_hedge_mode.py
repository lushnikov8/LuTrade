# activate_hedge_mode.py
import gate_api
from gate_api import FuturesApi
import config
import requests
import json
import hashlib
import hmac
import time

configuration = gate_api.Configuration()
configuration.host = config.BASE_URL
configuration.key = config.GATE_API_KEY
configuration.secret = config.GATE_API_SECRET

api_client = gate_api.ApiClient(configuration)
futures_api = FuturesApi(api_client)
settle = "usdt"

def sign_request(method, path, body=''):
    """Подпись запроса"""
    timestamp = str(int(time.time()))
    hashed_body = hashlib.sha512(body.encode()).hexdigest()
    sign_str = f"{method}\n{path}\n{hashed_body}\n{timestamp}"
    signature = hmac.new(config.GATE_API_SECRET.encode(), sign_str.encode(), hashlib.sha512).hexdigest()
    
    return {
        "KEY": config.GATE_API_KEY,
        "Timestamp": timestamp,
        "SIGN": signature,
        "Content-Type": "application/json"
    }

def get_dual_positions_safe():
    """Безопасное получение позиций в режиме хеджирования"""
    path = f"/api/v4/futures/{settle}/dual_comp/positions"
    url = f"{config.BASE_URL}{path}"
    headers = sign_request("GET", path)
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Статус ответа: {response.status_code}")
        
        if response.status_code == 200:
            if response.text:
                return response.json()
            else:
                print("Пустой ответ от сервера")
                return []
        else:
            print(f"Ошибка: {response.status_code}")
            print(f"Тело: {response.text}")
            return []
    except Exception as e:
        print(f"Ошибка запроса: {e}")
        return []

def check_dual_mode_status():
    """Проверка статуса двустороннего режима"""
    path = f"/api/v4/futures/{settle}/accounts"
    url = f"{config.BASE_URL}{path}"
    headers = sign_request("GET", path)
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        account_info = response.json()
        in_dual_mode = account_info.get('in_dual_mode', False)
        print(f"Режим хеджирования активен: {in_dual_mode}")
        return in_dual_mode
    return False

def enable_dual_mode():
    """Включение двустороннего режима через API (если поддерживается)"""
    # Сначала нужно закрыть все позиции
    print("\n1. Проверяем текущие позиции...")
    positions = futures_api.list_positions(settle)
    has_positions = False
    
    for p in positions:
        size = float(p.size)
        if size != 0:
            has_positions = True
            print(f"   Открыта позиция: {p.contract} - {size}")
            # Закрываем позицию
            close_side = "sell" if size > 0 else "buy"
            order = gate_api.FuturesOrder(contract=p.contract, size=str(abs(int(size))), price="0", tif="ioc")
            order.side = close_side
            result = futures_api.create_futures_order(settle, order)
            print(f"   Закрытие: {result.status}")
            time.sleep(1)
    
    if has_positions:
        print("\n   Все позиции закрыты. Подождите 5 секунд...")
        time.sleep(5)
    
    # Проверяем, нужно ли включать режим
    print("\n2. Проверка текущего статуса...")
    in_dual_mode = check_dual_mode_status()
    
    if in_dual_mode:
        print("   Режим хеджирования уже активен!")
        return True
    
    # Пытаемся включить через настройки аккаунта
    print("\n3. Пытаемся активировать режим хеджирования...")
    print("   ВНИМАНИЕ: Переключение возможно только при отсутствии позиций и ордеров")
    
    # Некоторые версии API поддерживают переключение через update_position_leverage с special параметром
    try:
        # Пробуем установить dual mode через специальный вызов
        result = futures_api.update_position_leverage(settle, "BTC_USDT", 1, {"dual_mode": True})
        print(f"   Результат: {result}")
    except Exception as e:
        print(f"   Через API не удалось включить: {e}")
        print("\n   Включите режим вручную в веб-интерфейсе:")
        print("   1. Закройте ВСЕ позиции и отмените ВСЕ ордера")
        print("   2. Futures → USDT-M → Настройки (шестеренка)")
        print("   3. Position Mode → Two-Side Position")
        print("   4. Нажмите Confirm")
        print("\n   После этого запустите скрипт заново")
        return False

def test_dual_trade():
    """Тест торговли в двустороннем режиме"""
    print("\n" + "="*60)
    print("ТЕСТ ТОРГОВЛИ В ДВУСТОРОННЕМ РЕЖИМЕ")
    print("="*60)
    
    # Проверяем статус
    in_dual_mode = check_dual_mode_status()
    
    if not in_dual_mode:
        print("\n❌ Двусторонний режим не активен!")
        print("   Включите его вручную в веб-интерфейсе Gate.io")
        print("   (Futures → USDT-M → Настройки → Two-Side Position)")
        return
    
    # Получаем текущие позиции через dual endpoint
    print("\n1. ТЕКУЩИЕ ПОЗИЦИИ (dual_comp):")
    positions = get_dual_positions_safe()
    
    if positions:
        for pos in positions:
            size = float(pos.get('size', 0))
            if size != 0:
                print(f"   {pos.get('contract')}: {size} ({'LONG' if size > 0 else 'SHORT'})")
    else:
        print("   Нет позиций или dual endpoint недоступен")
    
    # Теперь используем стандартный API для торговли
    # В режиме хеджирования стандартные ордера должны работать правильно
    print("\n2. ПРОВЕРКА ОТКРЫТИЯ SHORT:")
    
    order = gate_api.FuturesOrder(
        contract="BTC_USDT",
        size="1",
        price="0",
        tif="ioc"
    )
    order.side = "sell"
    
    try:
        result = futures_api.create_futures_order(settle, order)
        print(f"   Статус: {result.status}")
        
        if result.status == "finished":
            print(f"   Цена: ${result.fill_price}")
            
            # Проверяем результат через dual endpoint
            time.sleep(1)
            positions_after = get_dual_positions_safe()
            
            print("\n3. ПОЗИЦИИ ПОСЛЕ ОПЕРАЦИИ:")
            for pos in positions_after:
                size = float(pos.get('size', 0))
                if size != 0:
                    side = 'LONG' if size > 0 else 'SHORT'
                    print(f"   {pos.get('contract')}: {size} ({side})")
                    
                    if size < 0:
                        print("\n   ✅ SHORT УСПЕШНО ОТКРЫТ!")
                    else:
                        print("\n   ❌ ОТКРЫЛСЯ LONG, а не SHORT")
            
            # Закрываем позицию
            if positions_after:
                for pos in positions_after:
                    size = float(pos.get('size', 0))
                    if size != 0:
                        close_side = "sell" if size > 0 else "buy"
                        close_order = gate_api.FuturesOrder(
                            contract="BTC_USDT",
                            size=str(abs(int(size))),
                            price="0",
                            tif="ioc"
                        )
                        close_order.side = close_side
                        close_result = futures_api.create_futures_order(settle, close_order)
                        print(f"\n   Закрытие позиции: {close_result.status}")
        else:
            print(f"   Ошибка: {result.status}")
            
    except Exception as e:
        print(f"   Ошибка: {e}")

def main():
    print("="*60)
    print("АКТИВАЦИЯ ДВУСТОРОННЕГО РЕЖИМА")
    print("="*60)
    
    print("\nДля работы с двусторонними позициями (Hedge Mode) необходимо:")
    print("1. Закрыть все открытые позиции")
    print("2. Отменить все открытые ордера")
    print("3. Включить режим 'Two-Side Position' в настройках")
    
    choice = input("\nПродолжить? (yes/no): ").strip().lower()
    if choice not in ['yes', 'y']:
        print("Выход")
        return
    
    # Проверяем и включаем режим
    enable_dual_mode()
    
    # Тестируем торговлю
    test_dual_trade()

if __name__ == "__main__":
    main()
