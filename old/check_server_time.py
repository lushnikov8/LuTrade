# check_server_time.py
import requests
import time
from datetime import datetime

# Получаем время с сервера Gate.io
response = requests.get("https://api.gateio.ws/api/v4/spot/time")
server_time_ms = response.json()['server_time']
server_time_sec = server_time_ms / 1000

# Ваше локальное время
local_time = time.time()

print(f"Время на сервере Gate.io: {datetime.fromtimestamp(server_time_sec)}")
print(f"Ваше локальное время:     {datetime.fromtimestamp(local_time)}")
print(f"Разница: {local_time - server_time_sec:.2f} секунд")

if abs(local_time - server_time_sec) > 60:
    print("\n❌ Разница слишком большая! Нужно синхронизировать время.")
    print("\nВыполните команду:")
    print("  sudo timedatectl set-ntp true")
    print("\nИли вручную установите время:")
    print(f"  sudo date -s '{datetime.fromtimestamp(server_time_sec).strftime('%Y-%m-%d %H:%M:%S')}'")
