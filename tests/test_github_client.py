"""
Tests for GitHub client functionality.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import httpx

from src.github.client import GitHubClient
from src.github.exceptions import (
    AuthenticationError,
    FileNotFoundError,
    GitHubAccessError,
    RateLimitError,
    RepositoryNotFoundError,
)


class TestGitHubClient:
    """Test suite for GitHubClient."""
    
    @pytest.fixture
    def client(self):
        """Create a test client instance."""
        return GitHubClient(token="test_token")
    
    def test_init_with_token(self):
        """Test client initialization with token."""
        client = GitHubClient(token="test_token")
        assert client.token == "test_token"
        assert "Authorization" in client.client.headers
        assert client.client.headers["Authorization"] == "Bearer test_token"
    
    def test_init_without_token(self):
        """Test client initialization without token."""
        client = GitHubClient()
        assert client.token is None
        assert "Authorization" not in client.client.headers
    
    @pytest.mark.parametrize("repo_url,expected", [
        ("https://github.com/owner/repo", ("owner", "repo")),
        ("https://github.com/owner/repo.git", ("owner", "repo")),
        ("git@github.com:owner/repo.git", ("owner", "repo")),
        ("owner/repo", ("owner", "repo")),
        ("https://github.com/owner/repo/", ("owner", "repo")),
    ])
    def test_parse_repo_url(self, client, repo_url, expected):
        """Test repository URL parsing."""
        owner, repo = client._parse_repo_url(repo_url)
        assert (owner, repo) == expected
    
    def test_parse_repo_url_invalid(self, client):
        """Test parsing invalid repository URL."""
        with pytest.raises(ValueError):
            client._parse_repo_url("invalid")
    
    @pytest.mark.asyncio
    async def test_close(self, client):
        """Test client close."""
        await client.close()
        # Verify client is closed (httpx client should be closed)
        assert client.client.is_closed
    
    @pytest.mark.asyncio
    async def test_context_manager(self):
        """Test async context manager."""
        async with GitHubClient(token="test") as client:
            assert client is not None
        # Client should be closed after context
        assert client.client.is_closed


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
