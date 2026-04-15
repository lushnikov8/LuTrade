# config.py
import os
from dotenv import load_dotenv
from pathlib import Path

# Находим корневую директорию
BASE_DIR = Path(__file__).parent

# Загружаем .env файл
load_dotenv(BASE_DIR / '.env')

# API ключи
GATE_API_KEY = os.getenv('GATE_API_KEY')
GATE_API_SECRET = os.getenv('GATE_API_SECRET')
FUTURES_SETTLE = os.getenv('FUTURES_SETTLE', 'usdt')

# Параметры торговли по умолчанию
DEFAULT_CONTRACT = os.getenv('DEFAULT_CONTRACT', 'BTC_USDT')
DEFAULT_AMOUNT_USDT = float(os.getenv('DEFAULT_AMOUNT_USDT', 10))
DEFAULT_LEVERAGE = int(os.getenv('DEFAULT_LEVERAGE', 1))
DEFAULT_TP_ROI = float(os.getenv('DEFAULT_TP_ROI', 10))
DEFAULT_SL_ROI = float(os.getenv('DEFAULT_SL_ROI', 10))

# Технические настройки
ENVIRONMENT = os.getenv('ENVIRONMENT', 'production')
BASE_URL = "https://api.gateio.ws/api/v4"

# Проверка наличия ключей
if not GATE_API_KEY or GATE_API_KEY == 'your_api_key_here':
    print("⚠️  ВНИМАНИЕ: API ключи не настроены!")
    print("Создайте файл .env с переменными:")
    print("GATE_API_KEY=ваш_ключ")
    print("GATE_API_SECRET=ваш_секрет")
