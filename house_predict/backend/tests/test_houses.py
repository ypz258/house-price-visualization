"""
Tests for Houses API endpoints.

Tests cover:
- GET /api/houses endpoint with pagination and filtering
- GET /api/houses/regions endpoint
- Parameter validation
- Error handling
"""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


class TestHousesEndpoint:
    """Tests for GET /api/houses endpoint."""

    def test_get_houses_default_params(self, client):
        """Test default pagination returns expected structure."""
        response = client.get("/api/houses")
        assert response.status_code == 200

        data = response.json()
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "data" in data

        assert data["page"] == 1
        assert data["page_size"] == 20
        assert data["total"] > 0
        assert isinstance(data["data"], list)

    def test_get_houses_pagination(self, client):
        """Test pagination parameters work correctly."""
        # Test page 1
        response = client.get("/api/houses?page=1&page_size=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) <= 5

        # Test page 2 should have different results or be empty
        response2 = client.get("/api/houses?page=2&page_size=5")
        assert response2.status_code == 200

    def test_get_houses_filter_by_region(self, client):
        """Test filtering by region."""
        response = client.get("/api/houses?region=朝阳")
        assert response.status_code == 200
        data = response.json()

        # All returned items should be from 朝阳 region
        for house in data["data"]:
            if house.get("region"):
                assert house["region"] == "朝阳"

    def test_get_houses_filter_by_price_range(self, client):
        """Test filtering by price range."""
        response = client.get("/api/houses?min_price=500&max_price=1000")
        assert response.status_code == 200
        data = response.json()

        for house in data["data"]:
            if house.get("total_price"):
                assert 500 <= house["total_price"] <= 1000

    def test_get_houses_filter_by_size_range(self, client):
        """Test filtering by area size range."""
        response = client.get("/api/houses?min_size=60&max_size=100")
        assert response.status_code == 200
        data = response.json()

        for house in data["data"]:
            if house.get("area"):
                assert 60 <= house["area"] <= 100

    def test_get_houses_invalid_price_range(self, client):
        """Test that min_price > max_price returns error."""
        response = client.get("/api/houses?min_price=1000&max_price=500")
        assert response.status_code == 400

    def test_get_houses_invalid_page_size(self, client):
        """Test that page_size > 100 returns error."""
        response = client.get("/api/houses?page_size=200")
        assert response.status_code == 422  # Validation error


class TestRegionsEndpoint:
    """Tests for GET /api/houses/regions endpoint."""

    def test_get_regions_success(self, client):
        """Test that regions endpoint returns list of regions."""
        response = client.get("/api/houses/regions")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        # Should contain expected Beijing districts
        expected_regions = ["朝阳", "海淀", "东城", "西城", "丰台"]
        for region in expected_regions:
            assert region in data, f"Expected region {region} not found"

    def test_regions_are_unique(self, client):
        """Test that returned regions are unique."""
        response = client.get("/api/houses/regions")
        data = response.json()

        # Check no duplicates
        assert len(data) == len(set(data))


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        """Test health endpoint returns healthy status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
