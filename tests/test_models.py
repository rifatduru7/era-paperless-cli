"""Tests for Pydantic models."""

import pytest
from datetime import datetime

from ecm.models.document import Document, DocumentList
from ecm.models.task import Task, TaskStatus, TaskList
from ecm.models.log import LogEntry, LogLevel, LogList
from ecm.models.tag import Tag, TagList
from ecm.models.correspondent import Correspondent, CorrespondentList
from ecm.models.statistics import SystemStatistics, DocumentStatistics


class TestDocumentModel:
    """Tests for Document model."""

    def test_document_from_api(self, sample_document):
        """Test creating document from API response."""
        doc = Document.from_api(sample_document)

        assert doc.id == 1
        assert doc.title == "Test Invoice 2024"
        assert doc.correspondent == 1
        assert doc.document_type == 1
        assert len(doc.tags) == 2

    def test_document_list_from_api(self, sample_document):
        """Test creating document list from API response."""
        data = {
            "count": 1,
            "next": None,
            "previous": None,
            "results": [sample_document],
        }
        doc_list = DocumentList.from_api(data)

        assert doc_list.count == 1
        assert len(doc_list.results) == 1
        assert doc_list.results[0].title == "Test Invoice 2024"


class TestTaskModel:
    """Tests for Task model."""

    def test_task_from_api(self, sample_task):
        """Test creating task from API response."""
        task = Task.from_api(sample_task)

        assert task.id == "task-123"
        assert task.status == TaskStatus.SUCCESS
        assert task.is_success
        assert not task.is_active
        assert task.status_emoji == "✅"

    def test_task_duration(self, sample_task):
        """Test task duration calculation."""
        task = Task.from_api(sample_task)
        # Duration should be approximately 60 seconds
        assert task.duration_seconds is not None
        assert task.duration_seconds >= 0

    def test_task_list(self, sample_task):
        """Test task list operations."""
        task_list = TaskList.from_api([sample_task])

        assert len(task_list.tasks) == 1
        assert len(task_list.succeeded) == 1
        assert len(task_list.failed) == 0
        assert len(task_list.pending) == 0


class TestLogModel:
    """Tests for LogEntry model."""

    def test_log_from_api(self, sample_log):
        """Test creating log entry from API response."""
        log = LogEntry.from_api(sample_log)

        assert log.id == 1
        assert log.level == LogLevel.INFO
        assert log.message == "Document consumed successfully"
        assert log.level_emoji == "ℹ️"
        assert log.level_color == "green"

    def test_log_list_filtering(self, sample_log):
        """Test log list filtering."""
        error_log = sample_log.copy()
        error_log["level"] = "ERROR"
        error_log["id"] = 2

        log_list = LogList.from_api([sample_log, error_log])

        assert len(log_list.entries) == 2
        assert len(log_list.errors) == 1
        assert len(log_list.filter_by_level(LogLevel.INFO)) == 1


class TestTagModel:
    """Tests for Tag model."""

    def test_tag_from_api(self):
        """Test creating tag from API response."""
        data = {
            "id": 1,
            "name": "Invoice",
            "color": "#a6cee3",
            "document_count": 50,
        }
        tag = Tag.from_api(data)

        assert tag.id == 1
        assert tag.name == "Invoice"
        assert tag.document_count == 50
        assert tag.color_emoji == "🔵"

    def test_tag_list_sorting(self):
        """Test tag list sorting by document count."""
        tags_data = [
            {"id": 1, "name": "A", "document_count": 10},
            {"id": 2, "name": "B", "document_count": 50},
            {"id": 3, "name": "C", "document_count": 30},
        ]
        tag_list = TagList.from_api(tags_data)

        sorted_tags = tag_list.by_document_count
        assert sorted_tags[0].name == "B"
        assert sorted_tags[1].name == "C"
        assert sorted_tags[2].name == "A"


class TestCorrespondentModel:
    """Tests for Correspondent model."""

    def test_correspondent_from_api(self):
        """Test creating correspondent from API response."""
        data = {
            "id": 1,
            "name": "Test Corp",
            "document_count": 30,
        }
        corr = Correspondent.from_api(data)

        assert corr.id == 1
        assert corr.name == "Test Corp"
        assert corr.document_count == 30


class TestStatisticsModel:
    """Tests for Statistics models."""

    def test_system_statistics_from_api(self):
        """Test creating statistics from API response."""
        data = {
            "total_documents": 100,
            "documents_today": 5,
            "top_tags": [{"id": 1, "name": "Invoice", "document_count": 50}],
        }
        stats = SystemStatistics.from_api(data)

        assert stats.documents.total == 100
        assert stats.documents.today == 5
        assert len(stats.top_tags) == 1

    def test_health_emoji(self):
        """Test health status emoji."""
        stats = SystemStatistics(system_health="healthy")
        assert stats.health_emoji == "🟢"

        stats.system_health = "degraded"
        assert stats.health_emoji == "🟡"

        stats.system_health = "down"
        assert stats.health_emoji == "🔴"
