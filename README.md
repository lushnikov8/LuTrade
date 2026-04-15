# Gate.io Futures Trading Bot

Торговый бот для фьючерсов Gate.io в двустороннем режиме (Hedge Mode) на Python.

## Возможности

- 📈 Открытие LONG и SHORT позиций
- 🎯 Автоматическая установка Take Profit и Stop Loss (по умолчанию 10%)
- 🔒 Закрытие позиций одной командой
- 📊 Просмотр открытых позиций
- 🗑️ Отмена TP/SL ордеров
- ⚡ Проверка баланса перед сделкой
- 🔄 Поддержка любых фьючерсных контрактов (BTC_USDT, ETH_USDT, SOL_USDT, и т.д.)
- 🛡️ Проверка достаточности средств перед открытием позиции

## Структура проекта
LuTrade/
├── config.py # Конфигурация API ключей
├── gateio_hedge_bot.py # Основной класс бота
├── main.py # Интерактивная версия (меню)
├── main_micro.py # Минимальный пример LONG
├── main_micro_short.py # Минимальный пример SHORT
├── test_long.py # Тест LONG позиции
├── test_short.py # Тест SHORT позиции
├── requirements.txt # Зависимости
├── .env # Переменные окружения (API ключи)
├── .gitignore # Игнорируемые файлы
└── README.md # Документация


## Установка

### 1. Клонирование репозитория

```bash
git clone <your-repo-url>
cd LuTrade

### 2. Создание виртуального окружения

python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows

### 3. Установка зависимостей
pip install -r requirements.txt

4. Настройка API ключей
Зайдите на Gate.io

Перейдите в Account → API Management

Создайте новый API ключ с правами:

✅ Futures trading → Read and Write

✅ Wallet → Read Only

Скопируйте ключ и секрет

Создайте файл .env в корне проекта:

env
GATE_API_KEY=ваш_api_ключ
GATE_API_SECRET=ваш_api_секрет
FUTURES_SETTLE=usdt
Быстрый старт
Интерактивный режим (с меню)
bash
python main.py
Минимальный пример (LONG)
python
from gateio_hedge_bot import GateioHedgeBot

bot = GateioHedgeBot()
bot.open_long("BTC_USDT", 10, 1, 10, 10)  # открыть LONG
bot.close_long("BTC_USDT")                 # закрыть LONG
Минимальный пример (SHORT)
python
from gateio_hedge_bot import GateioHedgeBot

bot = GateioHedgeBot()
bot.open_short("BTC_USDT", 10, 1, 10, 10)  # открыть SHORT
bot.close_short("BTC_USDT")                # закрыть SHORT
API Методы класса GateioHedgeBot
Основные методы
Метод	Описание	Параметры
open_long()	Открыть LONG позицию	contract, amount_usdt, leverage, tp_percent, sl_percent
open_short()	Открыть SHORT позицию	contract, amount_usdt, leverage, tp_percent, sl_percent
close_long()	Закрыть LONG позицию	contract
close_short()	Закрыть SHORT позицию	contract
close_all()	Закрыть все позиции	contract
get_positions()	Получить текущие позиции	contract (опционально)
get_balance()	Получить доступный баланс	-
cancel_all_orders()	Отменить TP/SL ордера	contract
Вспомогательные методы
Метод	Описание
get_contract_info()	Информация о контракте
get_contract_value()	Стоимость 1 контракта в USDT
check_balance_for_trade()	Проверка достаточности средств
Примеры использования
1. Открытие LONG позиции с кастомными параметрами
python
from gateio_hedge_bot import GateioHedgeBot

bot = GateioHedgeBot()
bot.open_long(
    contract="ETH_USDT",
    amount_usdt=20,
    leverage=2,
    tp_percent=15,
    sl_percent=8
)
2. Открытие SHORT позиции
python
bot.open_short("SOL_USDT", 10, 1, 10, 10)
3. Проверка баланса перед сделкой
python
balance = bot.get_balance()
print(f"Доступно: {balance} USDT")

if balance >= 10:
    bot.open_long("BTC_USDT", 10, 1, 10, 10)
else:
    print("Недостаточно средств")
4. Получение информации о позициях
python
positions = bot.get_positions()
print(f"LONG: {positions['long']} контрактов")
print(f"SHORT: {positions['short']} контрактов")
5. Закрытие всех позиций
python
bot.close_all("BTC_USDT")
Доступные контракты
Контракт	Стоимость 1 контракта	Минимальная маржа
BTC_USDT	~7 USDT	~7 USDT
ETH_USDT	~4 USDT	~4 USDT
SOL_USDT	~1 USDT	~1 USDT
XRP_USDT	~0.5 USDT	~0.5 USDT
DOGE_USDT	~0.1 USDT	~0.1 USDT
Требования
Python 3.8+

Аккаунт Gate.io с активированными фьючерсами

API ключ с правами на фьючерсную торговлю

Режим хеджирования (Hedge Mode) включён в настройках

Настройка режима хеджирования
Зайдите в Futures → USDT-M

Нажмите на иконку шестерёнки (⚙️) в правом верхнем углу

Выберите Position Mode → Two-Side Position (Hedge Mode)

Подтвердите переключение

Важные замечания
⚠️ Перед открытием позиции бот проверяет достаточность средств

🎯 TP/SL устанавливаются как рыночные ордера

🔄 При доливе позиции TP/SL нужно переустанавливать вручную

📊 Для контрактов с маленькой ценой шаг цены может быть 0.0001

💰 Минимальная сумма для открытия зависит от контракта

Устранение неполадок
Ошибка: INSUFFICIENT_AVAILABLE
Причина: Недостаточно средств на фьючерсном счете.

Решение: Пополните баланс или уменьшите сумму позиции.

Ошибка: Контракт не найден
Причина: Неправильное название контракта.

Решение: Используйте правильный формат, например BTC_USDT, ETH_USDT.

Ошибка: AUTO_INVALID_PARAM_PRICE
Причина: Цена не кратна шагу цены контракта.

Решение: Бот автоматически округляет цены, но если ошибка persists — проверьте шаг цены.
