from unittest.mock import Mock, patch

import pytest
import requests

import api_client


def make_response(status_code=200, payload=None, json_error=None):
    response = Mock()
    response.status_code = status_code
    if json_error is not None:
        response.json.side_effect = json_error
    else:
        response.json.return_value = payload
    return response


def test_search_movies_sends_keyword_and_timeout():
    with patch(
        'api_client.requests.get',
        return_value=make_response(payload={'films': [{'nameRu': 'Матрица'}]}),
    ) as get:
        result = api_client.search_movies('матрица')

    assert result == {'films': [{'nameRu': 'Матрица'}]}
    args, kwargs = get.call_args
    assert args[0] == api_client.BASE_URL
    assert kwargs['params'] == {'keyword': 'матрица', 'page': 1}
    assert kwargs['timeout'] == api_client.TIMEOUT_SECONDS
    assert kwargs['headers']['X-API-KEY'] == api_client.settings.api_key


def test_get_top_movies_sends_page_and_type():
    with patch(
        'api_client.requests.get', return_value=make_response(payload={'films': []})
    ) as get:
        assert api_client.get_top_movies(page=3) == {'films': []}

    args, kwargs = get.call_args
    assert args[0] == api_client.TOP_URL
    assert kwargs['params'] == {'page': 3, 'type': 'TOP_250_BEST_FILMS'}
    assert kwargs['timeout'] == api_client.TIMEOUT_SECONDS


def test_search_by_genre_sends_filters():
    with patch(
        'api_client.requests.get', return_value=make_response(payload={'items': []})
    ) as get:
        assert api_client.search_by_genre(genre_id=4, page=2) == {'items': []}

    args, kwargs = get.call_args
    assert args[0] == api_client.FILMS_URL
    assert kwargs['params'] == {'genres': 4, 'order': 'RATING', 'page': 2}


def test_get_genres_does_not_send_params():
    with patch(
        'api_client.requests.get', return_value=make_response(payload={'genres': []})
    ) as get:
        assert api_client.get_genres() == {'genres': []}

    args, kwargs = get.call_args
    assert args[0] == api_client.GENRES_URL
    assert kwargs['params'] is None


@pytest.mark.parametrize(
    'error',
    [requests.Timeout(), requests.ConnectionError(), requests.RequestException()],
)
def test_network_errors_return_none(error):
    with patch('api_client.requests.get', side_effect=error):
        assert api_client.search_movies('матрица') is None


def test_non_200_status_returns_none():
    with patch(
        'api_client.requests.get', return_value=make_response(status_code=403)
    ):
        assert api_client.get_top_movies() is None


def test_invalid_json_returns_none():
    with patch(
        'api_client.requests.get',
        return_value=make_response(json_error=ValueError('not json')),
    ):
        assert api_client.search_by_genre(1) is None
