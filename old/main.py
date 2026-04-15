# main.py
from gateio_futures import GateioFuturesTrader
import config
from datetime import datetime
import json
import sys

def print_separator(char="=", length=60):
    print(char * length)

def print_header(text):
    print_separator()
    print(f"📊 {text}")
    print_separator()

def show_positions(trader):
    """Показать все открытые позиции"""
    positions = trader.get_positions()
    
    if not positions:
        print("Нет открытых позиций")
        return None
    
    total_pnl = 0
    active_positions = []
    
    for pos in positions:
        size = float(pos.get('size', 0))
        if size != 0:
            active_positions.append(pos)
            pnl = float(pos.get('unrealised_pnl', 0))
            total_pnl += pnl
            print(f"\n📌 {pos.get('contract')}")
            print(f"   Сторона: {pos.get('side')}")
            print(f"   Размер: {size}")
            print(f"   Цена входа: ${float(pos.get('entry_price', 0)):.2f}")
            print(f"   Маркировочная цена: ${float(pos.get('mark_price', 0)):.2f}")
            print(f"   Текущий PnL: {pnl:.2f} USDT")
            pnl_pct = float(pos.get('pnl_pct', 0)) if pos.get('pnl_pct') else 0
            print(f"   PnL %: {pnl_pct:.2f}%")
    
    if active_positions:
        print(f"\n📊 Общий не реализованный PnL: {total_pnl:.2f} USDT")
    
    return active_positions

def show_open_orders(trader):
    """Показать все открытые ордера (TP/SL)"""
    try:
        positions = trader.get_positions()
        all_orders = []
        
        for pos in positions:
            contract = pos.get('contract')
            if contract:
                try:
                    orders = trader.futures_api.list_futures_orders(
                        trader.settle, contract, status="open"
                    )
                    for order in orders:
                        all_orders.append({
                            "contract": contract,
                            "id": order.id,
                            "side": order.side,
                            "size": order.size,
                            "price": order.price,
                            "reduce_only": order.reduce_only
                        })
                except:
                    pass
        
        if not all_orders:
            print("Нет открытых ордеров")
            return None
        
        print(f"\n📋 Открытые ордеры ({len(all_orders)}):")
        for order in all_orders:
            print(f"\n   Контракт: {order['contract']}")
            print(f"   ID: {order['id']}")
            print(f"   Сторона: {order['side']}")
            print(f"   Размер: {order['size']}")
            print(f"   Цена: ${order['price']}")
            print(f"   Тип: {'TP/SL' if order['reduce_only'] else 'Лимитный'}")
        
        return all_orders
    except Exception as e:
        print(f"Ошибка получения ордеров: {e}")
        return None

def cancel_all_orders(trader):
    """Отменить все открытые ордера"""
    try:
        positions = trader.get_positions()
        cancelled = 0
        
        for pos in positions:
            contract = pos.get('contract')
            if contract:
                try:
                    trader.futures_api.cancel_futures_orders(trader.settle, contract)
                    print(f"✅ Отменены ордера по {contract}")
                    cancelled += 1
                except:
                    pass
        
        if cancelled > 0:
            print(f"\n✅ Отменено {cancelled} групп ордеров")
        else:
            print("ℹ️ Не найдено ордеров для отмены")
        
        return cancelled > 0
    except Exception as e:
        print(f"❌ Ошибка при отмене ордеров: {e}")
        return False

def close_position_interactive(trader, contract):
    """Интерактивное закрытие позиции"""
    print(f"\n🔄 Закрытие позиции {contract}...")
    
    # Получаем размер позиции
    positions = trader.get_positions(contract)
    if not positions:
        print(f"❌ Позиция {contract} не найдена")
        return False
    
    size = float(positions[0].get('size', 0))
    if size == 0:
        print(f"❌ Позиция {contract} уже закрыта")
        return False
    
    # Спрашиваем процент закрытия
    print(f"\nРазмер позиции: {size}")
    print("1. Закрыть 25%")
    print("2. Закрыть 50%")
    print("3. Закрыть 75%")
    print("4. Закрыть 100%")
    
    choice = input("\nВыберите процент закрытия (1-4): ").strip()
    
    percentage_map = {
        "1": 25,
        "2": 50,
        "3": 75,
        "4": 100
    }
    
    percentage = percentage_map.get(choice, 100)
    
    result = trader.close_position(contract, percentage)
    
    if result:
        print(f"✅ Закрыто {percentage}% позиции {contract}")
        return True
    else:
        print(f"❌ Ошибка при закрытии позиции")
        return False

def get_account_info_safe(trader):
    """Безопасное получение информации об аккаунте"""
    try:
        # Пробуем получить детальную информацию
        account_details = trader.get_account_details()
        return account_details
    except Exception as e:
        # Если не получается, используем базовые методы
        print(f"⚠️  Не удалось получить детальную информацию: {e}")
        try:
            total_balance = trader.get_account_balance()
            available_balance = trader.get_available_balance()
            return {
                "total": total_balance,
                "available": available_balance,
                "position": total_balance - available_balance,
                "unrealized_pnl": 0
            }
        except:
            return {
                "total": 0,
                "available": 0,
                "position": 0,
                "unrealized_pnl": 0
            }

def get_valid_contract(trader, prompt="Введите символ контракта (например, BTC_USDT, ETH_USDT): "):
    """Получение и проверка валидного контракта"""
    while True:
        contract = input(prompt).strip().upper()
        
        # Проверяем базовый формат
        if not contract or "_" not in contract:
            print("❌ Неверный формат. Используйте формат: BTC_USDT, ETH_USDT и т.д.")
            continue
        
        # Проверяем существование контракта
        try:
            info = trader.get_contract_info(contract)
            print(f"✅ Контракт {contract} найден")
            print(f"   Текущая цена: ${float(info.get('mark_price', 0)):.2f}")
            print(f"   Шаг размера: {info.get('order_size_min')}")
            return contract
        except Exception as e:
            print(f"❌ Контракт {contract} не найден. Попробуйте снова.")
            print("   Доступные контракты: BTC_USDT, ETH_USDT, SOL_USDT, XRP_USDT и др.")
            continue

def get_valid_amount(available_balance, default_amount):
    """Получение и проверка валидной суммы"""
    max_amount = available_balance * 0.8  # Максимум 80% доступных средств
    
    while True:
        amount_input = input(f"\nСумма в USDT (доступно: {available_balance:.2f} USDT, Enter для {default_amount}): ").strip()
        
        if not amount_input:
            amount = min(default_amount, max_amount)
            print(f"Использовано значение по умолчанию: {amount:.2f} USDT")
            return amount
        
        try:
            amount = float(amount_input)
            if amount <= 0:
                print("❌ Сумма должна быть больше 0")
                continue
            if amount > available_balance:
                print(f"❌ Недостаточно средств! Доступно: {available_balance:.2f} USDT")
                continue
            if amount > max_amount:
                print(f"⚠️  Рекомендуется использовать не более 80% средств ({max_amount:.2f} USDT)")
                confirm = input("Продолжить? (yes/no): ").strip().lower()
                if confirm != "yes":
                    continue
            return amount
        except ValueError:
            print("❌ Введите корректное число")
            continue

def get_valid_leverage(default_leverage):
    """Получение и проверка валидного плеча"""
    while True:
        lev_input = input(f"\nПлечо (1-100, Enter для {default_leverage}x): ").strip()
        
        if not lev_input:
            print(f"Использовано значение по умолчанию: {default_leverage}x")
            return default_leverage
        
        try:
            leverage = int(lev_input)
            if 1 <= leverage <= 100:
                return leverage
            else:
                print("❌ Плечо должно быть от 1 до 100")
        except ValueError:
            print("❌ Введите целое число")
            continue

def get_valid_percentage(prompt, default_value):
    """Получение и проверка валидного процента"""
    while True:
        pct_input = input(f"{prompt} (Enter для {default_value}%): ").strip()
        
        if not pct_input:
            print(f"Использовано значение по умолчанию: {default_value}%")
            return default_value
        
        try:
            pct = float(pct_input)
            if 0.1 <= pct <= 100:
                return pct
            else:
                print("❌ Процент должен быть от 0.1 до 100")
        except ValueError:
            print("❌ Введите корректное число")
            continue

def main():
    """Главная функция для торговли"""
    
    print_header("GATE.IO ФЬЮЧЕРСНЫЙ ТРЕЙДИНГ БОТ")
    
    # Проверка API ключей
    if config.GATE_API_KEY == "your_api_key_here" or not config.GATE_API_KEY:
        print("\n❌ ОШИБКА: API ключи не настроены!")
        print("\n📝 Инструкция:")
        print("1. Создайте файл .env в папке проекта")
        print("2. Добавьте в него:")
        print("   GATE_API_KEY=ваш_ключ")
        print("   GATE_API_SECRET=ваш_секрет")
        print("   FUTURES_SETTLE=usdt")
        return
    
    try:
        # Инициализируем трейдера
        trader = GateioFuturesTrader()
        
        # Получаем информацию об аккаунте
        print("\n📈 СОСТОЯНИЕ АККАУНТА")
        print_separator("-")
        
        account_details = get_account_info_safe(trader)
        
        print(f"💰 Общий баланс: {account_details['total']:.2f} USDT")
        print(f"✅ Доступно для торговли: {account_details['available']:.2f} USDT")
        print(f"🔒 В открытых позициях: {account_details['position']:.2f} USDT")
        
        if account_details['unrealized_pnl'] != 0:
            pnl_color = "📈" if account_details['unrealized_pnl'] > 0 else "📉"
            print(f"{pnl_color} Не реализованный PnL: {account_details['unrealized_pnl']:.2f} USDT")
        
        available = account_details['available']
        
        # Показываем открытые позиции
        print_header("ОТКРЫТЫЕ ПОЗИЦИИ")
        active_positions = show_positions(trader)
        
        # Показываем открытые ордера
        print_header("ОТКРЫТЫЕ ОРДЕРА (TP/SL)")
        show_open_orders(trader)
        
        # Главное меню
        while True:
            print_header("ГЛАВНОЕ МЕНЮ")
            print("1. 📈 Открыть LONG позицию (рост)")
            print("2. 📉 Открыть SHORT позицию (падение)")
            print("3. 🔄 Закрыть позицию")
            print("4. 🔒 Закрыть ВСЕ позиции")
            print("5. 🗑️ Отменить ВСЕ ордера (TP/SL)")
            print("6. 📊 Обновить информацию")
            print("7. 💰 Показать детали баланса")
            print("8. 🚪 Выход")
            
            print(f"\n💰 Доступно средств: {available:.2f} USDT")
            
            choice = input("\nВаш выбор (1-8): ").strip()
            
            if choice == "1":  # LONG
                if available < 1:
                    print(f"\n❌ Недостаточно свободных средств!")
                    continue
                
                print_header("ОТКРЫТИЕ LONG ПОЗИЦИИ")
                
                # Вводим параметры
                contract = get_valid_contract(trader)
                amount = get_valid_amount(available, config.DEFAULT_AMOUNT_USDT)
                leverage = get_valid_leverage(config.DEFAULT_LEVERAGE)
                tp_roi = get_valid_percentage("Take Profit %", config.DEFAULT_TP_ROI)
                sl_roi = get_valid_percentage("Stop Loss %", config.DEFAULT_SL_ROI)
                
                # Подтверждение сделки
                print(f"\n📝 ПОДТВЕРЖДЕНИЕ СДЕЛКИ")
                print_separator("-")
                print(f"Контракт: {contract}")
                print(f"Направление: LONG (рост)")
                print(f"Сумма: {amount:.2f} USDT")
                print(f"Плечо: {leverage}x")
                print(f"Take Profit: {tp_roi}%")
                print(f"Stop Loss: {sl_roi}%")
                
                confirm = input("\nПодтвердить сделку? (yes/no): ").strip().lower()
                
                if confirm != "yes":
                    print("❌ Сделка отменена")
                    continue
                
                # Открываем позицию
                print("\n🚀 ОТКРЫТИЕ ПОЗИЦИИ")
                print_separator("-")
                
                try:
                    main_order, tp_order, sl_order = trader.open_position(
                        contract=contract,
                        side="long",
                        amount_usdt=amount,
                        leverage=leverage,
                        tp_roi=tp_roi,
                        sl_roi=sl_roi
                    )
                    
                    if main_order.get("status") == "finished":
                        print_header("РЕЗУЛЬТАТ СДЕЛКИ")
                        print("✅ СДЕЛКА УСПЕШНО ВЫПОЛНЕНА!\n")
                        print(f"📋 ID ордера: {main_order.get('id')}")
                        print(f"💰 Цена входа: ${main_order.get('fill_price')}")
                        print(f"📊 Размер позиции: {main_order.get('size')}")
                        
                        # Обновляем баланс
                        account_details = get_account_info_safe(trader)
                        available = account_details['available']
                        print(f"\n💰 Обновленный баланс:")
                        print(f"   Доступно: {available:.2f} USDT")
                        
                        # Сохраняем результат
                        result = {
                            "timestamp": datetime.now().isoformat(),
                            "contract": contract,
                            "side": "long",
                            "amount_usdt": amount,
                            "leverage": leverage,
                            "tp_roi": tp_roi,
                            "sl_roi": sl_roi,
                            "entry_price": main_order.get('fill_price'),
                            "order_id": main_order.get('id')
                        }
                        
                        with open("last_trade.json", "w") as f:
                            json.dump(result, f, indent=2)
                        
                        print(f"\n💾 Результат сохранен в last_trade.json")
                        
                        # Обновляем список позиций
                        print_header("ОБНОВЛЕННЫЕ ПОЗИЦИИ")
                        active_positions = show_positions(trader)
                        
                    else:
                        print(f"❌ ОШИБКА: {main_order.get('status')}")
                        
                except Exception as e:
                    print(f"❌ Ошибка при открытии позиции: {e}")
                
                input("\nНажмите Enter для продолжения...")
                
            elif choice == "2":  # SHORT
                if available < 1:
                    print(f"\n❌ Недостаточно свободных средств!")
                    continue
                
                print_header("ОТКРЫТИЕ SHORT ПОЗИЦИИ")
                
                # Вводим параметры
                contract = get_valid_contract(trader)
                amount = get_valid_amount(available, config.DEFAULT_AMOUNT_USDT)
                leverage = get_valid_leverage(config.DEFAULT_LEVERAGE)
                tp_roi = get_valid_percentage("Take Profit %", config.DEFAULT_TP_ROI)
                sl_roi = get_valid_percentage("Stop Loss %", config.DEFAULT_SL_ROI)
                
                # Подтверждение сделки
                print(f"\n📝 ПОДТВЕРЖДЕНИЕ СДЕЛКИ")
                print_separator("-")
                print(f"Контракт: {contract}")
                print(f"Направление: SHORT (падение)")
                print(f"Сумма: {amount:.2f} USDT")
                print(f"Плечо: {leverage}x")
                print(f"Take Profit: {tp_roi}%")
                print(f"Stop Loss: {sl_roi}%")
                
                confirm = input("\nПодтвердить сделку? (yes/no): ").strip().lower()
                
                if confirm != "yes":
                    print("❌ Сделка отменена")
                    continue
                
                # Открываем позицию
                print("\n🚀 ОТКРЫТИЕ ПОЗИЦИИ")
                print_separator("-")
                
                try:
                    main_order, tp_order, sl_order = trader.open_position(
                        contract=contract,
                        side="short",
                        amount_usdt=amount,
                        leverage=leverage,
                        tp_roi=tp_roi,
                        sl_roi=sl_roi
                    )
                    
                    if main_order.get("status") == "finished":
                        print_header("РЕЗУЛЬТАТ СДЕЛКИ")
                        print("✅ СДЕЛКА УСПЕШНО ВЫПОЛНЕНА!\n")
                        print(f"📋 ID ордера: {main_order.get('id')}")
                        print(f"💰 Цена входа: ${main_order.get('fill_price')}")
                        print(f"📊 Размер позиции: {main_order.get('size')}")
                        
                        account_details = get_account_info_safe(trader)
                        available = account_details['available']
                        print(f"\n💰 Обновленный баланс:")
                        print(f"   Доступно: {available:.2f} USDT")
                        
                        print_header("ОБНОВЛЕННЫЕ ПОЗИЦИИ")
                        active_positions = show_positions(trader)
                    else:
                        print(f"❌ ОШИБКА: {main_order.get('status')}")
                        
                except Exception as e:
                    print(f"❌ Ошибка при открытии позиции: {e}")
                
                input("\nНажмите Enter для продолжения...")
                
            elif choice == "3":  # Закрыть позицию
                if not active_positions:
                    print("\n❌ Нет открытых позиций для закрытия")
                    input("\nНажмите Enter для продолжения...")
                    continue
                
                print("\n📋 Выберите позицию для закрытия:")
                for i, pos in enumerate(active_positions, 1):
                    contract = pos.get('contract')
                    side = pos.get('side')
                    size = float(pos.get('size', 0))
                    pnl = float(pos.get('unrealised_pnl', 0))
                    print(f"{i}. {contract} - {side} - Размер: {size} - PnL: {pnl:.2f} USDT")
                
                pos_choice = input("\nВыберите номер позиции (0 для отмены): ").strip()
                
                if pos_choice == "0" or not pos_choice:
                    continue
                
                try:
                    idx = int(pos_choice) - 1
                    if 0 <= idx < len(active_positions):
                        contract = active_positions[idx].get('contract')
                        close_position_interactive(trader, contract)
                        # Обновляем список позиций
                        account_details = get_account_info_safe(trader)
                        available = account_details['available']
                        active_positions = show_positions(trader)
                    else:
                        print("❌ Неверный выбор")
                except ValueError:
                    print("❌ Неверный ввод")
                
                input("\nНажмите Enter для продолжения...")
                
            elif choice == "4":  # Закрыть все позиции
                if not active_positions:
                    print("\n❌ Нет открытых позиций")
                else:
                    confirm = input("\n⚠️  Вы уверены, что хотите закрыть ВСЕ позиции? (yes/no): ").strip().lower()
                    if confirm == "yes":
                        print("\n🔄 Закрытие всех позиций...")
                        trader.close_all_positions()
                        print("✅ Все позиции закрыты")
                        active_positions = []
                        
                        # Обновляем баланс
                        account_details = get_account_info_safe(trader)
                        available = account_details['available']
                        print(f"\n💰 Доступно средств: {available:.2f} USDT")
                
                input("\nНажмите Enter для продолжения...")
                
            elif choice == "5":  # Отменить все ордера
                print("\n🔄 Отмена всех открытых ордеров...")
                if cancel_all_orders(trader):
                    # Обновляем баланс
                    account_details = get_account_info_safe(trader)
                    available = account_details['available']
                    print(f"\n💰 Обновленный баланс:")
                    print(f"   Доступно: {available:.2f} USDT")
                    print(f"   Заблокировано: {account_details['total'] - available:.2f} USDT")
                else:
                    print("ℹ️ Не найдено ордеров для отмены")
                
                input("\nНажмите Enter для продолжения...")
                
            elif choice == "6":  # Обновить информацию
                print_header("ОБНОВЛЕНИЕ ИНФОРМАЦИИ")
                account_details = get_account_info_safe(trader)
                available = account_details['available']
                print(f"💰 Общий баланс: {account_details['total']:.2f} USDT")
                print(f"✅ Доступно для торговли: {available:.2f} USDT")
                print(f"🔒 В открытых позициях: {account_details['position']:.2f} USDT")
                
                print_header("ТЕКУЩИЕ ПОЗИЦИИ")
                active_positions = show_positions(trader)
                
                print_header("ОТКРЫТЫЕ ОРДЕРА")
                show_open_orders(trader)
                
                input("\nНажмите Enter для продолжения...")
                
            elif choice == "7":  # Показать детали баланса
                print_header("ДЕТАЛИ БАЛАНСА")
                try:
                    account = trader.futures_api.list_futures_accounts(config.FUTURES_SETTLE)
                    print("\n📋 Все доступные данные аккаунта:")
                    for attr in dir(account):
                        if not attr.startswith('_') and not callable(getattr(account, attr)):
                            try:
                                value = getattr(account, attr)
                                print(f"   {attr}: {value}")
                            except:
                                pass
                except Exception as e:
                    print(f"Ошибка получения деталей: {e}")
                
                input("\nНажмите Enter для продолжения...")
                
            elif choice == "8":  # Выход
                print("\n👋 До свидания!")
                break
                
            else:
                print("\n❌ Неверный выбор. Пожалуйста, выберите 1-8")
                input("\nНажмите Enter для продолжения...")
        
    except KeyboardInterrupt:
        print("\n\n👋 Программа прервана пользователем")
    except Exception as e:
        print(f"\n❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        input("\nНажмите Enter для выхода...")

if __name__ == "__main__":
    main()
