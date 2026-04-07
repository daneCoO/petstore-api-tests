import pytest

BASE_URL = "http://127.0.0.1:8080/api/v3"

@pytest.fixture
def base_url():
    return BASE_URL