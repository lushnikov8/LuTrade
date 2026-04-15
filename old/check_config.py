# check_config.py
import config
import os

def check_environment():
    """Проверка окружения и переменных"""
    print("\n🔍 ПРОВЕРКА ОКРУЖЕНИЯ")
    print("=" * 40)
    
    # Проверяем существование .env файла
    env_path = config.BASE_DIR / '.env'
    if env_path.exists():
        print("✅ .env файл найден")
        print(f"   Путь: {env_path}")
    else:
        print("❌ .env файл НЕ найден!")
        print("   Создайте .env файл из .env.example")
        return False
    
    # Проверяем права доступа
    if os.access(env_path, os.R_OK):
        print("✅ Права на чтение .env: OK")
    else:
        print("❌ Нет прав на чтение .env")
        return False
    
    # Проверяем наличие ключей
    if config.GATE_API_KEY and config.GATE_API_KEY != 'your_api_key_here':
        print("✅ API KEY: установлен")
        print(f"   Длина: {len(config.GATE_API_KEY)} символов")
    else:
        print("❌ API KEY: не установлен или используется шаблон")
        return False
    
    if config.GATE_API_SECRET and config.GATE_API_SECRET != 'your_api_secret_here':
        print("✅ API SECRET: установлен")
        print(f"   Длина: {len(config.GATE_API_SECRET)} символов")
    else:
        print("❌ API SECRET: не установлен или используется шаблон")
        return False
    
    print("\n✅ Конфигурация корректна!")
    return True

if __name__ == "__main__":
    check_environment()
