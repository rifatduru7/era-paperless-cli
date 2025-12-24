"""Test configuration and fixtures."""

import pytest
from unittest.mock import AsyncMock, MagicMock


@pytest.fixture
def mock_config():
    """Create mock configuration."""
    config = MagicMock()
    config.api.url = "http://localhost:8000/api/"
    config.api.token = "test-token"
    config.api.timeout = 30
    config.api.verify_ssl = True
    config.cache.enabled = False
    config.cache.ttl = 300
    config.refresh.dashboard = 5
    config.refresh.tasks = 5
    config.refresh.logs = 3
    return config


@pytest.fixture
def mock_client(mock_config):
    """Create mock API client."""
    client = AsyncMock()
    client.config = mock_config.api
    client.get_documents = AsyncMock(return_value={
        "count": 100,
        "results": [
            {
                "id": 1,
                "title": "Test Document",
                "added": "2024-12-24T10:00:00Z",
            }
        ]
    })
    client.get_tags = AsyncMock(return_value=[
        {"id": 1, "name": "Invoice", "document_count": 50}
    ])
    client.get_correspondents = AsyncMock(return_value=[
        {"id": 1, "name": "Test Corp", "document_count": 30}
    ])
    client.get_document_types = AsyncMock(return_value=[
        {"id": 1, "name": "Invoice", "document_count": 40}
    ])
    client.get_tasks = AsyncMock(return_value=[])
    client.get_logs = AsyncMock(return_value=[])
    client.get_statistics = AsyncMock(return_value={
        "total_documents": 100,
        "documents_today": 5,
        "top_tags": [],
        "top_correspondents": [],
        "top_document_types": [],
    })
    client.health_check = AsyncMock(return_value=True)
    return client


@pytest.fixture
def sample_document():
    """Create sample document data."""
    return {
        "id": 1,
        "title": "Test Invoice 2024",
        "content": "This is test content",
        "created": "2024-12-01",
        "modified": "2024-12-24T10:00:00Z",
        "added": "2024-12-24T09:00:00Z",
        "correspondent": 1,
        "document_type": 1,
        "tags": [1, 2],
        "archive_serial_number": "2024-001",
        "original_file_name": "invoice.pdf",
    }


@pytest.fixture
def sample_task():
    """Create sample task data."""
    return {
        "id": "task-123",
        "task_id": "consume-123",
        "task_file_name": "document.pdf",
        "status": "SUCCESS",
        "result": "Document added: #1",
        "date_created": "2024-12-24T10:00:00Z",
        "date_done": "2024-12-24T10:01:00Z",
        "type": "document_consumption",
    }


@pytest.fixture
def sample_log():
    """Create sample log entry data."""
    return {
        "id": 1,
        "created": "2024-12-24T10:00:00Z",
        "level": "INFO",
        "message": "Document consumed successfully",
        "group": "document_consumer",
    }
