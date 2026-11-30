import pytest
import requests
from unittest.mock import Mock
from api import get_iss_data, URL


@pytest.fixture
def valid_iss_data():

    return {
        "latitude": 45.5,
        "longitude": -100.2,
        "altitude": 420.5,
        "velocity": 27500.0,
        "visibility": "daylight",
        "footprint": 4500.0,
        "id": 25544,
        "timestamp": 1796000000
    }


def test_successful_api_response(monkeypatch, valid_iss_data):

    response = Mock()
    response.json.return_value = valid_iss_data

    mock_get = Mock(return_value=response)

    monkeypatch.setattr("api.requests.get", mock_get)

    result = get_iss_data()

    assert result == valid_iss_data

    mock_get.assert_called_once_with(URL, timeout=10)


def test_missing_required_field(monkeypatch, valid_iss_data):

    del valid_iss_data["latitude"]

    response = Mock()
    response.json.return_value = valid_iss_data

    monkeypatch.setattr(
        "api.requests.get",
        Mock(return_value=response)
    )

    assert get_iss_data() is None


def test_invalid_response_format(monkeypatch):

    response = Mock()
    response.json.return_value = []

    monkeypatch.setattr(
        "api.requests.get",
        Mock(return_value=response)
    )

    assert get_iss_data() is None


def test_api_timeout(monkeypatch):

    monkeypatch.setattr(
        "api.requests.get",
        Mock(side_effect=requests.exceptions.Timeout)
    )

    assert get_iss_data() is None


def test_api_connection_error(monkeypatch):

    monkeypatch.setattr(
        "api.requests.get",
        Mock(side_effect=requests.exceptions.ConnectionError)
    )

    assert get_iss_data() is None


def test_api_http_error(monkeypatch):

    response = Mock()

    response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError
    )

    monkeypatch.setattr(
        "api.requests.get",
        Mock(return_value=response)
    )

    assert get_iss_data() is None


def test_invalid_json(monkeypatch):

    response = Mock()
    response.json.side_effect = ValueError

    monkeypatch.setattr(
        "api.requests.get",
        Mock(return_value=response)
    )

    assert get_iss_data() is None


def test_general_request_exception(monkeypatch):

    monkeypatch.setattr(
        "api.requests.get",
        Mock(side_effect=requests.exceptions.RequestException)
    )

    assert get_iss_data() is None