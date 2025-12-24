"""Base API client for Paperless-ngx."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel

from ecm.config import get_config


class APIError(Exception):
    """Base API error."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class AuthenticationError(APIError):
    """Authentication failed."""

    pass


class NotFoundError(APIError):
    """Resource not found."""

    pass


class RateLimitError(APIError):
    """Rate limit exceeded."""

    pass


T = TypeVar("T", bound=BaseModel)


class CacheEntry:
    """Cache entry with TTL."""

    def __init__(self, data: Any, ttl: int) -> None:
        self.data = data
        self.expires_at = datetime.now() + timedelta(seconds=ttl)

    @property
    def is_expired(self) -> bool:
        return datetime.now() > self.expires_at


class PaperlessClient:
    """Async client for Paperless-ngx API."""

    def __init__(self) -> None:
        """Initialize the API client."""
        self._config = get_config()
        self._client: httpx.AsyncClient | None = None
        self._cache: dict[str, CacheEntry] = {}
        self._rate_limit_remaining: int = 100
        self._rate_limit_reset: datetime | None = None

    @property
    def config(self) -> Any:
        """Get API configuration."""
        return self._config.api

    @property
    def base_url(self) -> str:
        """Get base API URL."""
        url = self.config.url
        if not url.endswith("/"):
            url += "/"
        return url

    @property
    def headers(self) -> dict[str, str]:
        """Get request headers."""
        return {
            "Authorization": f"Token {self.config.token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=self.headers,
                timeout=self.config.timeout,
                verify=self.config.verify_ssl,
            )
        return self._client

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    def _get_cache(self, key: str) -> Any | None:
        """Get cached data if not expired."""
        if not self._config.cache.enabled:
            return None
        entry = self._cache.get(key)
        if entry is None or entry.is_expired:
            return None
        return entry.data

    def _set_cache(self, key: str, data: Any) -> None:
        """Cache data with TTL."""
        if not self._config.cache.enabled:
            return
        self._cache[key] = CacheEntry(data, self._config.cache.ttl)

    def _clear_cache(self) -> None:
        """Clear the cache."""
        self._cache.clear()

    async def _check_rate_limit(self) -> None:
        """Check and handle rate limiting."""
        if self._rate_limit_remaining <= 0 and self._rate_limit_reset:
            wait_time = (self._rate_limit_reset - datetime.now()).total_seconds()
            if wait_time > 0:
                await asyncio.sleep(min(wait_time, 60))

    def _update_rate_limit(self, response: httpx.Response) -> None:
        """Update rate limit info from response headers."""
        remaining = response.headers.get("X-RateLimit-Remaining")
        reset = response.headers.get("X-RateLimit-Reset")
        if remaining:
            self._rate_limit_remaining = int(remaining)
        if reset:
            self._rate_limit_reset = datetime.fromtimestamp(float(reset))

    async def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        """Handle API response and errors."""
        self._update_rate_limit(response)

        if response.status_code == 401:
            raise AuthenticationError("Authentication failed", 401)
        elif response.status_code == 404:
            raise NotFoundError("Resource not found", 404)
        elif response.status_code == 429:
            raise RateLimitError("Rate limit exceeded", 429)
        elif response.status_code >= 400:
            raise APIError(f"API error: {response.text}", response.status_code)

        return response.json()

    async def get(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
        use_cache: bool = True,
    ) -> dict[str, Any]:
        """Make a GET request.

        Args:
            endpoint: API endpoint path (without base URL).
            params: Query parameters.
            use_cache: Whether to use caching.

        Returns:
            Response data as dictionary.
        """
        # Generate cache key
        cache_key = f"GET:{endpoint}:{params}"

        # Check cache
        if use_cache:
            cached = self._get_cache(cache_key)
            if cached is not None:
                return cached

        # Rate limit check
        await self._check_rate_limit()

        # Make request
        client = await self._get_client()
        response = await client.get(endpoint, params=params)
        data = await self._handle_response(response)

        # Cache response
        if use_cache:
            self._set_cache(cache_key, data)

        return data

    async def get_list(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
        page_size: int = 50,
        max_pages: int | None = None,
    ) -> list[dict[str, Any]]:
        """Get all items from a paginated endpoint.

        Args:
            endpoint: API endpoint path.
            params: Query parameters.
            page_size: Items per page.
            max_pages: Maximum pages to fetch.

        Returns:
            List of all items.
        """
        params = params or {}
        params["page_size"] = page_size
        params["page"] = 1

        all_items: list[dict[str, Any]] = []
        pages_fetched = 0

        while True:
            data = await self.get(endpoint, params, use_cache=False)
            results = data.get("results", [])
            all_items.extend(results)
            pages_fetched += 1

            # Check if we should continue
            next_url = data.get("next")
            if not next_url:
                break
            if max_pages and pages_fetched >= max_pages:
                break

            params["page"] += 1

        return all_items

    async def post(
        self,
        endpoint: str,
        data: dict[str, Any],
    ) -> dict[str, Any]:
        """Make a POST request.

        Args:
            endpoint: API endpoint path.
            data: Request body data.

        Returns:
            Response data as dictionary.
        """
        await self._check_rate_limit()
        client = await self._get_client()
        response = await client.post(endpoint, json=data)
        return await self._handle_response(response)

    # Document endpoints
    async def download_document(self, doc_id: int) -> bytes:
        """Download document content.

        Args:
            doc_id: Document ID.

        Returns:
            bytes: File content.
        """
        await self._check_rate_limit()
        client = await self._get_client()
        response = await client.get(f"documents/{doc_id}/download/")
        if response.status_code != 200:
            raise APIError(f"Failed to download document: {response.text}", response.status_code)
        self._update_rate_limit(response)
        return response.content

    async def get_document_preview_url(self, doc_id: int) -> str:
        """Get document preview URL.

        Args:
            doc_id: Document ID.

        Returns:
            str: Preview URL.
        """
        return f"{self.base_url}documents/{doc_id}/preview/"

    # Document endpoints
    async def get_documents(
        self,
        page: int = 1,
        page_size: int = 50,
        ordering: str = "-added",
        query: str | None = None,
        document_type: int | None = None,
        correspondent: int | None = None,
        tags: list[int] | None = None,
        created_after: str | None = None,
        created_before: str | None = None,
    ) -> dict[str, Any]:
        """Get documents list."""
        params: dict[str, Any] = {
            "page": page,
            "page_size": page_size,
            "ordering": ordering,
        }
        if query:
            params["query"] = query
        if document_type:
            params["document_type"] = document_type
        if correspondent:
            params["correspondent"] = correspondent
        if tags:
            params["tags__id__in"] = ",".join(str(t) for t in tags)
        if created_after:
            params["created__gte"] = created_after
        if created_before:
            params["created__lte"] = created_before

        return await self.get("documents/", params)

    async def get_document(self, doc_id: int) -> dict[str, Any]:
        """Get a single document."""
        return await self.get(f"documents/{doc_id}/")

    async def get_document_count(self) -> int:
        """Get total document count."""
        data = await self.get("documents/", {"page_size": 1})
        return data.get("count", 0)

    # Tags endpoints
    async def get_tags(
        self,
        ordering: str = "-document_count",
        page_size: int = 100,
    ) -> list[dict[str, Any]]:
        """Get all tags."""
        data = await self.get("tags/", {"ordering": ordering, "page_size": page_size})
        return data.get("results", [])

    # Correspondents endpoints
    async def get_correspondents(
        self,
        ordering: str = "-document_count",
        page_size: int = 100,
    ) -> list[dict[str, Any]]:
        """Get all correspondents."""
        data = await self.get(
            "correspondents/", {"ordering": ordering, "page_size": page_size}
        )
        return data.get("results", [])

    # Document types endpoints
    async def get_document_types(
        self,
        ordering: str = "-document_count",
        page_size: int = 100,
    ) -> list[dict[str, Any]]:
        """Get all document types."""
        data = await self.get(
            "document_types/", {"ordering": ordering, "page_size": page_size}
        )
        return data.get("results", [])

    # Tasks endpoints
    async def get_tasks(
        self,
        status: str | None = None,
        page_size: int = 50,
    ) -> list[dict[str, Any]]:
        """Get tasks."""
        params: dict[str, Any] = {"page_size": page_size}
        if status:
            params["status"] = status
        try:
            data = await self.get("tasks/", params, use_cache=False)
            if data is None:
                return []
            if isinstance(data, list):
                return data
            elif isinstance(data, dict):
                return data.get("results", [])
            else:
                return []
        except Exception:
            # Tasks endpoint might not exist or return unexpected format
            return []

    # Logs endpoints
    async def get_logs(
        self,
        level: str | None = None,
        page_size: int = 100,
        ordering: str = "-created",
    ) -> list[dict[str, Any]]:
        """Get logs."""
        params: dict[str, Any] = {"page_size": page_size, "ordering": ordering}
        if level:
            params["level"] = level
        try:
            data = await self.get("logs/", params, use_cache=False)
            # Handle various response formats
            if isinstance(data, list):
                return data
            elif isinstance(data, dict):
                return data.get("results", [])
            else:
                return []
        except Exception:
            # Logs endpoint might not exist in all Paperless-ngx versions
            return []

    # Statistics (calculated)
    async def get_statistics(self) -> dict[str, Any]:
        """Get aggregated statistics."""
        from datetime import date

        today = date.today()

        # Parallel requests for statistics
        docs_total = await self.get("documents/", {"page_size": 1})
        docs_today = await self.get(
            "documents/",
            {"page_size": 1, "added__date": today.isoformat()},
            use_cache=False,
        )
        tags = await self.get_tags(page_size=10)
        correspondents = await self.get_correspondents(page_size=10)
        doc_types = await self.get_document_types(page_size=10)

        return {
            "total_documents": docs_total.get("count", 0),
            "documents_today": docs_today.get("count", 0),
            "top_tags": tags[:5],
            "top_correspondents": correspondents[:5],
            "top_document_types": doc_types[:5],
        }

    # Health check
    async def health_check(self) -> bool:
        """Check if API is accessible."""
        try:
            await self.get("documents/", {"page_size": 1})
            return True
        except Exception:
            return False
