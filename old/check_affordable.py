# check_affordable.py
from gateio_futures import GateioFuturesTrader

trader = GateioFuturesTrader()

# Получаем баланс
balance = trader.get_available_balance()
print(f"\n💰 Доступный баланс: {balance:.2f} USDT")
print(f"   Рекомендуемая позиция: не более {balance * 0.8:.2f} USDT\n")

# Проверяем популярные контракты
contracts = ["BTC_USDT", "ETH_USDT", "SOL_USDT", "XRP_USDT", "DOGE_USDT", "M_USDT"]

print("📊 Доступные контракты:")
print("-" * 60)

for contract in contracts:
    try:
        info = trader.get_contract_info(contract)
        price = float(info.get("mark_price", 0))
        quanto_multiplier = float(info.get("quanto_multiplier", 1))
        min_size = float(info.get("order_size_min", 0.0001))
        
        # Стоимость 1 контракта
        contract_value = price * quanto_multiplier
        # Минимальная стоимость позиции
        min_position_value = contract_value * min_size
        
        print(f"\n{contract}:")
        print(f"   Цена: ${price:.2f}")
        print(f"   1 контракт = {quanto_multiplier} единиц")
        print(f"   Стоимость 1 контракта: ${contract_value:.4f}")
        print(f"   Мин. контрактов: {min_size}")
        print(f"   Мин. стоимость позиции: ${min_position_value:.2f}")
        
        # Сколько контрактов можно купить
        max_contracts = int(balance / contract_value)
        if max_contracts >= min_size:
            print(f"   ✅ Можно купить: {max_contracts} контрактов (${max_contracts * contract_value:.2f})")
        else:
            print(f"   ❌ Недостаточно средств. Нужно минимум {min_size} контракт")
            
    except Exception as e:
        print(f"\n{contract}: Ошибка - {e}")

print("\n" + "="*60)
print("💡 Рекомендация: Пополните баланс или торгуйте контрактами с меньшей стоимостью")
