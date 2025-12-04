import json
from pathlib import Path
import time


def save_to_json(data, filename):
    """Сохранение данных в JSON файл"""
    try:
        with open(filename, 'w', encoding='utf-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"❌ Ошибка сохранения: {e}")
        return False


def load_from_json(filename):
    """Загрузка данных из JSON файла"""
    if Path(filename).exists():
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                return json.load(file)
        except Exception as e:
            print(f"❌ Ошибка загрузки: {e}")
    return {}


def add_to_history(action, details):
    """Добавление записи в историю"""
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    record = f"{timestamp} - {action}: {details}\n"

    try:
        with open("history.txt", "a", encoding="utf-8") as file:
            file.write(record)
        return True
    except Exception as e:
        print(f"❌ Ошибка записи истории: {e}")
        return False


def load_encyclopedia():
    """Загрузка энциклопедии персонажей"""
    return load_from_json("encyclopedia.json")


def save_encyclopedia(data):
    """Сохранение энциклопедии персонажей"""
    return save_to_json(data, "encyclopedia.json")