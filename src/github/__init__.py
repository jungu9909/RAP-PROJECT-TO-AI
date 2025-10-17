"""
GitHub integration module for SAP RAP Pattern Analyzer.

This module provides GitHub API client functionality for fetching
repository content, handling authentication, and managing rate limits.
"""

from .cache import CacheManager
from .client import GitHubClient
from .fetcher import FileContentFetcher
from .exceptions import (
    GitHubAccessError,
    RateLimitError,
    RepositoryNotFoundError,
    AuthenticationError,
    FileNotFoundError,
)

__all__ = [
    "CacheManager",
    "GitHubClient",
    "FileContentFetcher",
    "GitHubAccessError",
    "RateLimitError",
    "RepositoryNotFoundError",
    "AuthenticationError",
    "FileNotFoundError",
]
