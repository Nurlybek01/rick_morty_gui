import requests
import random
import json

BASE_URL = "https://rickandmortyapi.com/api"
max_characters = 826


def zapros(endpoint, params=None):
    """Универсальная функция для запросов к API"""
    full_url = f"{BASE_URL}{endpoint}"
    try:
        response = requests.get(full_url, params=params)
        response.raise_for_status()
        data = response.json()
        if 'error' in data:
            return {"error": data['error']}
        return data
    except requests.exceptions.RequestException as err:
        print(f"❌ Ошибка запроса: {err}")
        return None


def character_details(data):
    """Извлечение деталей персонажа"""
    name = data.get("name", "N/A")
    status = data.get('status', 'unknown')
    species = data.get('species', 'N/A')
    location_name = data.get('location', {}).get('name', 'N/A')
    image_url = data.get('image', 'N/A')  # Исправлено: было 'image_url'
    episode_count = len(data.get('episode', []))

    return {
        'name': name,
        'status': status,
        'species': species,
        'location': location_name,
        'image_url': image_url,
        'episode_count': episode_count
    }


def find_character(name):
    """Поиск персонажа по имени"""
    endpoint = "/character"
    params = {"name": name}
    data = zapros(endpoint, params)
    return data


def get_random_character():
    """Получение случайного персонажа"""
    id = random.randint(1, max_characters)
    endpoint = f"/character/{id}"
    data = zapros(endpoint)
    return data


def get_episode(episode_id):
    """Получение информации об эпизоде"""
    data = zapros(f"/episode/{episode_id}")
    return data


def get_location(name):
    """Поиск локации по имени"""
    endpoint = "/location"
    params = {"name": name}
    data = zapros(endpoint, params)
    return data


def get_all_episodes():
    """Получение всех эпизодов"""
    all_episodes = []
    page = 1

    while True:
        endpoint = f"/episode?page={page}"
        data = zapros(endpoint)

        if not data or 'results' not in data:
            break

        all_episodes.extend(data['results'])

        if not data.get('info', {}).get('next'):
            break

        page += 1

    return all_episodes