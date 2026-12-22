import requests

from settings import settings

BASE_URL = 'https://kinopoiskapiunofficial.tech/api/v2.1/films/search-by-keyword'
TOP_URL = 'https://kinopoiskapiunofficial.tech/api/v2.2/films/top'
GENRES_URL = 'https://kinopoiskapiunofficial.tech/api/v2.2/films/filters'
FILMS_URL = 'https://kinopoiskapiunofficial.tech/api/v2.2/films'

TIMEOUT_SECONDS = 15


def _get(url: str, params: dict | None = None) -> dict | None:
    """Выполняет GET-запрос к API и возвращает JSON или None при любой ошибке."""
    headers = {
        'X-API-KEY': settings.api_key,
        'Content-Type': 'application/json',
    }
    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=TIMEOUT_SECONDS,
        )
    except requests.RequestException:
        return None

    if response.status_code != 200:
        return None

    try:
        return response.json()
    except ValueError:
        return None


def search_movies(keyword: str) -> dict | None:
    """Ищет фильмы по ключевому слову."""
    return _get(BASE_URL, {'keyword': keyword, 'page': 1})


def get_top_movies(page: int = 1) -> dict | None:
    """Возвращает страницу подборки топ-250."""
    return _get(TOP_URL, {'page': page, 'type': 'TOP_250_BEST_FILMS'})


def get_genres() -> dict | None:
    """Возвращает список жанров."""
    return _get(GENRES_URL)


def search_by_genre(genre_id: int, page: int = 1) -> dict | None:
    """Ищет фильмы по жанру в порядке рейтинга."""
    return _get(
        FILMS_URL,
        {'genres': genre_id, 'order': 'RATING', 'page': page},
    )
