"""
Basic API tests
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_get_page_not_found():
    """Test getting a page that doesn't exist (will trigger scraping)"""
    # Note: This will actually try to scrape, so it might take time
    # In a real scenario, you'd mock the scraper
    response = client.get("/api/v1/pages/nonexistent-page")
    # Should return 404 or 500 depending on scraper behavior
    assert response.status_code in [404, 500]


def test_search_pages():
    """Test searching pages"""
    response = client.get("/api/v1/pages/?page=1&page_size=10")
    assert response.status_code == 200
    assert "items" in response.json()
    assert "total" in response.json()


def test_search_pages_with_filters():
    """Test searching pages with filters"""
    response = client.get(
        "/api/v1/pages/?name=tech&min_followers=1000&max_followers=100000&page=1&page_size=10"
    )
    assert response.status_code == 200
    assert "items" in response.json()


