"""
Tests for FileContentFetcher.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from src.github import FileContentFetcher, GitHubClient


class TestFileContentFetcher:
    """Test suite for FileContentFetcher class."""
    
    @pytest.fixture
    def mock_github_client(self):
        """Create a mock GitHub client."""
        client = MagicMock(spec=GitHubClient)
        client.fetch_repository_tree = AsyncMock()
        client.fetch_multiple_files = AsyncMock()
        return client
    
    @pytest.fixture
    def fetcher(self, mock_github_client):
        """Create a FileContentFetcher instance with mock client."""
        return FileContentFetcher(
            github_client=mock_github_client,
            max_file_size=1024 * 1024,
            max_concurrent=10,
        )
    
    def test_filter_by_extension_basic(self, fetcher):
        """Test basic extension filtering."""
        files = [
            {"path": "src/view.cds", "type": "blob", "size": 1000},
            {"path": "src/code.abap", "type": "blob", "size": 2000},
            {"path": "src/data.json", "type": "blob", "size": 500},
            {"path": "docs/README.md", "type": "blob", "size": 300},
        ]
        
        result = fetcher.filter_by_extension(files, [".cds", ".abap"])
        
        assert len(result) == 2
        assert result[0]["path"] == "src/view.cds"
        assert result[1]["path"] == "src/code.abap"
    
    def test_filter_by_extension_case_insensitive(self, fetcher):
        """Test that extension filtering is case-insensitive."""
        files = [
            {"path": "src/VIEW.CDS", "type": "blob", "size": 1000},
            {"path": "src/Code.ABAP", "type": "blob", "size": 2000},
        ]
        
        result = fetcher.filter_by_extension(files, [".cds", ".abap"])
        
        assert len(result) == 2
    
    def test_filter_by_extension_without_dot(self, fetcher):
        """Test extension filtering with extensions without leading dot."""
        files = [
            {"path": "src/view.cds", "type": "blob", "size": 1000},
            {"path": "src/code.abap", "type": "blob", "size": 2000},
        ]
        
        result = fetcher.filter_by_extension(files, ["cds", "abap"])
        
        assert len(result) == 2
    
    def test_filter_by_extension_excludes_directories(self, fetcher):
        """Test that directories are excluded from filtering."""
        files = [
            {"path": "src/view.cds", "type": "blob", "size": 1000},
            {"path": "src/folder", "type": "tree", "size": 0},
        ]
        
        result = fetcher.filter_by_extension(files, [".cds"])
        
        assert len(result) == 1
        assert result[0]["type"] == "blob"
    
    def test_filter_by_extension_respects_size_limit(self, fetcher):
        """Test that files exceeding size limit are excluded."""
        files = [
            {"path": "small.cds", "type": "blob", "size": 1000},
            {"path": "large.cds", "type": "blob", "size": 2 * 1024 * 1024},  # 2MB
        ]
        
        result = fetcher.filter_by_extension(files, [".cds"])
        
        assert len(result) == 1
        assert result[0]["path"] == "small.cds"
    
    @pytest.mark.asyncio
    async def test_fetch_rap_files_without_content(self, fetcher, mock_github_client):
        """Test fetching RAP files without content."""
        # Mock repository tree
        mock_github_client.fetch_repository_tree.return_value = [
            {"path": "src/view.cds", "type": "blob", "size": 1000, "sha": "abc123"},
            {"path": "src/behavior.asddbdef", "type": "blob", "size": 2000, "sha": "def456"},
            {"path": "src/service.asdsrvd", "type": "blob", "size": 1500, "sha": "ghi789"},
            {"path": "src/code.abap", "type": "blob", "size": 3000, "sha": "jkl012"},
            {"path": "README.md", "type": "blob", "size": 500, "sha": "mno345"},
            {"path": "data.json", "type": "blob", "size": 800, "sha": "pqr678"},
        ]
        
        result = await fetcher.fetch_rap_files(
            repo_url="https://github.com/test/repo",
            branch="main",
            include_content=False,
        )
        
        # Verify categories
        assert "cds_files" in result
        assert "behavior_files" in result
        assert "service_files" in result
        assert "abap_files" in result
        assert "documentation" in result
        
        # Verify counts
        assert len(result["cds_files"]) == 1
        assert len(result["behavior_files"]) == 1
        assert len(result["service_files"]) == 1
        assert len(result["abap_files"]) == 1
        assert len(result["documentation"]) == 1
        
        # Verify content was not fetched
        mock_github_client.fetch_multiple_files.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_fetch_rap_files_with_content(self, fetcher, mock_github_client):
        """Test fetching RAP files with content."""
        # Mock repository tree
        mock_github_client.fetch_repository_tree.return_value = [
            {"path": "src/view.cds", "type": "blob", "size": 1000, "sha": "abc123"},
            {"path": "src/code.abap", "type": "blob", "size": 2000, "sha": "def456"},
        ]
        
        # Mock file contents
        mock_github_client.fetch_multiple_files.return_value = {
            "src/view.cds": "define view ZI_View as select from table { }",
            "src/code.abap": "CLASS zcl_test DEFINITION PUBLIC.",
        }
        
        result = await fetcher.fetch_rap_files(
            repo_url="https://github.com/test/repo",
            branch="main",
            include_content=True,
        )
        
        # Verify content was fetched
        mock_github_client.fetch_multiple_files.assert_called_once()
        
        # Verify content is included
        assert "content" in result["cds_files"][0]
        assert result["cds_files"][0]["content"] == "define view ZI_View as select from table { }"
        assert "content" in result["abap_files"][0]
        assert result["abap_files"][0]["content"] == "CLASS zcl_test DEFINITION PUBLIC."
    
    def test_categorize_files(self, fetcher):
        """Test file categorization."""
        files = [
            {"path": "src/view.cds", "type": "blob", "size": 1000},
            {"path": "src/view2.asddls", "type": "blob", "size": 1000},
            {"path": "src/behavior.asddbdef", "type": "blob", "size": 2000},
            {"path": "src/service.asdsrvd", "type": "blob", "size": 1500},
            {"path": "src/metadata.asdmex", "type": "blob", "size": 800},
            {"path": "src/code.abap", "type": "blob", "size": 3000},
            {"path": "README.md", "type": "blob", "size": 500},
        ]
        
        result = fetcher._categorize_files(files)
        
        assert len(result["cds_files"]) == 2  # .cds and .asddls
        assert len(result["behavior_files"]) == 1
        assert len(result["service_files"]) == 1
        assert len(result["metadata_files"]) == 1
        assert len(result["abap_files"]) == 1
        assert len(result["documentation"]) == 1
