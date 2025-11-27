from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_create_short_url():
    long_url = "https://example.com"
    response = client.post("/urls/", params={"long_url": long_url})
    assert response.status_code in (200, 201)
    data = response.json()
    assert "short_url" in data


def test_redirect_to_long_url():
    # Create short URL first
    long_url = "https://google.com"
    response = client.post("/urls/", params={"long_url": long_url})
    short_url: str = response.json()["short_url"]

    short_id = short_url.rsplit("/", 1)[-1]

    # Test redirect
    redirect = client.get(f"/{short_id}", follow_redirects=False)
    assert redirect.status_code == 307
    assert redirect.headers["location"] == long_url


def test_invalid_url():
    response = client.post("/urls/", params={"long_url": "notformmatedcorrectly.com"})
    assert response.status_code == 400
