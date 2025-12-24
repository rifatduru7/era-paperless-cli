"""Tests for API client."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from ecm.api.client import (
    PaperlessClient,
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
)


class TestPaperlessClient:
    """Tests for PaperlessClient."""

    @pytest.fixture
    def client(self, mock_config):
        """Create client with mocked config."""
        with patch("ecm.api.client.get_config", return_value=mock_config):
            return PaperlessClient()

    def test_base_url_normalization(self, client):
        """Test base URL normalization."""
        assert client.base_url.endswith("/")

    def test_headers_include_auth(self, client):
        """Test authorization header is included."""
        headers = client.headers
        assert "Authorization" in headers
        assert headers["Authorization"].startswith("Token ")

    @pytest.mark.asyncio
    async def test_get_with_cache(self, client):
        """Test GET request with caching."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"count": 10, "results": []}
        mock_response.headers = {}

        with patch.object(client, "_get_client") as mock_get_client:
            mock_client = AsyncMock()
            mock_client.get.return_value = mock_response
            mock_get_client.return_value = mock_client

            # Enable cache for this test
            client._config.cache.enabled = True

            result = await client.get("documents/")
            assert result["count"] == 10

    @pytest.mark.asyncio
    async def test_authentication_error(self, client):
        """Test authentication error handling."""
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"
        mock_response.headers = {}

        with patch.object(client, "_get_client") as mock_get_client:
            mock_client = AsyncMock()
            mock_client.get.return_value = mock_response
            mock_get_client.return_value = mock_client

            with pytest.raises(AuthenticationError):
                await client.get("documents/")

    @pytest.mark.asyncio
    async def test_not_found_error(self, client):
        """Test not found error handling."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.text = "Not Found"
        mock_response.headers = {}

        with patch.object(client, "_get_client") as mock_get_client:
            mock_client = AsyncMock()
            mock_client.get.return_value = mock_response
            mock_get_client.return_value = mock_client

            with pytest.raises(NotFoundError):
                await client.get("documents/999/")

    @pytest.mark.asyncio
    async def test_rate_limit_error(self, client):
        """Test rate limit error handling."""
        mock_response = MagicMock()
        mock_response.status_code = 429
        mock_response.text = "Rate limit exceeded"
        mock_response.headers = {}

        with patch.object(client, "_get_client") as mock_get_client:
            mock_client = AsyncMock()
            mock_client.get.return_value = mock_response
            mock_get_client.return_value = mock_client

            with pytest.raises(RateLimitError):
                await client.get("documents/")

    @pytest.mark.asyncio
    async def test_get_documents(self, client):
        """Test get_documents method."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "count": 100,
            "next": None,
            "previous": None,
            "results": [{"id": 1, "title": "Test"}],
        }
        mock_response.headers = {}

        with patch.object(client, "_get_client") as mock_get_client:
            mock_client = AsyncMock()
            mock_client.get.return_value = mock_response
            mock_get_client.return_value = mock_client

            result = await client.get_documents(page=1, page_size=50)

            assert result["count"] == 100
            assert len(result["results"]) == 1

    @pytest.mark.asyncio
    async def test_get_document_count(self, client):
        """Test get_document_count method."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"count": 2345, "results": []}
        mock_response.headers = {}

        with patch.object(client, "_get_client") as mock_get_client:
            mock_client = AsyncMock()
            mock_client.get.return_value = mock_response
            mock_get_client.return_value = mock_client

            count = await client.get_document_count()
            assert count == 2345

    @pytest.mark.asyncio
    async def test_health_check_success(self, client):
        """Test health check success."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"count": 0, "results": []}
        mock_response.headers = {}

        with patch.object(client, "_get_client") as mock_get_client:
            mock_client = AsyncMock()
            mock_client.get.return_value = mock_response
            mock_get_client.return_value = mock_client

            result = await client.health_check()
            assert result is True

    @pytest.mark.asyncio
    async def test_health_check_failure(self, client):
        """Test health check failure."""
        with patch.object(client, "_get_client") as mock_get_client:
            mock_client = AsyncMock()
            mock_client.get.side_effect = Exception("Connection failed")
            mock_get_client.return_value = mock_client

            result = await client.health_check()
            assert result is False

    @pytest.mark.asyncio
    async def test_close_client(self, client):
        """Test closing the client."""
        mock_async_client = AsyncMock()
        mock_async_client.is_closed = False
        client._client = mock_async_client

        await client.close()

        mock_async_client.aclose.assert_called_once()
        assert client._client is None
