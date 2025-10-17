"""
Tests for CacheManager.
"""

import json
import time
from pathlib import Path

import pytest

from src.github.cache import CacheManager


@pytest.fixture
def temp_cache_dir(tmp_path):
    """Create temporary cache directory."""
    cache_dir = tmp_path / "test_cache"
    return str(cache_dir)


@pytest.fixture
def cache_manager(temp_cache_dir):
    """Create CacheManager instance with temporary directory."""
    return CacheManager(cache_dir=temp_cache_dir, default_ttl=3600)


def test_cache_manager_initialization(temp_cache_dir):
    """Test CacheManager initialization."""
    manager = CacheManager(cache_dir=temp_cache_dir, default_ttl=7200)
    
    assert manager.cache_dir == Path(temp_cache_dir)
    assert manager.default_ttl == 7200
    assert manager.cache_dir.exists()


def test_generate_cache_key(cache_manager):
    """Test cache key generation."""
    # Test with URL only
    key1 = cache_manager.generate_cache_key("https://github.com/owner/repo")
    assert isinstance(key1, str)
    assert len(key1) == 64  # SHA256 hex length
    
    # Test with URL and file path
    key2 = cache_manager.generate_cache_key(
        "https://github.com/owner/repo",
        "path/to/file.cds"
    )
    assert isinstance(key2, str)
    assert len(key2) == 64
    assert key1 != key2  # Different inputs should produce different keys
    
    # Test consistency
    key3 = cache_manager.generate_cache_key(
        "https://github.com/owner/repo",
        "path/to/file.cds"
    )
    assert key2 == key3  # Same inputs should produce same key
    
    # Test URL normalization
    key4 = cache_manager.generate_cache_key("https://github.com/owner/repo/")
    key5 = cache_manager.generate_cache_key("https://github.com/owner/repo.git")
    assert key1 == key4 == key5  # Normalized URLs should produce same key


def test_set_and_get_cached_content(cache_manager):
    """Test setting and getting cached content."""
    key = "test_key_123"
    content = "This is test content"
    
    # Set cache
    cache_manager.set_cached_content(key, content, ttl=3600)
    
    # Get cache
    retrieved_content = cache_manager.get_cached_content(key)
    assert retrieved_content == content


def test_cache_miss(cache_manager):
    """Test cache miss scenarios."""
    # Non-existent key
    content = cache_manager.get_cached_content("non_existent_key")
    assert content is None


def test_cache_expiration(cache_manager):
    """Test cache expiration based on TTL."""
    key = "expiring_key"
    content = "Expiring content"
    
    # Set cache with 1 second TTL
    cache_manager.set_cached_content(key, content, ttl=1)
    
    # Should be available immediately
    retrieved = cache_manager.get_cached_content(key)
    assert retrieved == content
    
    # Wait for expiration
    time.sleep(1.1)
    
    # Should be expired now
    retrieved = cache_manager.get_cached_content(key)
    assert retrieved is None


def test_cache_with_default_ttl(cache_manager):
    """Test cache using default TTL."""
    key = "default_ttl_key"
    content = "Content with default TTL"
    
    # Set cache without specifying TTL
    cache_manager.set_cached_content(key, content)
    
    # Should be available
    retrieved = cache_manager.get_cached_content(key)
    assert retrieved == content
    
    # Check cache file has correct TTL
    cache_file = cache_manager._get_cache_file_path(key)
    with open(cache_file, "r") as f:
        cache_data = json.load(f)
    
    assert cache_data["ttl"] == cache_manager.default_ttl


def test_clear_specific_cache(cache_manager):
    """Test clearing specific cache entry."""
    key1 = "key1"
    key2 = "key2"
    
    cache_manager.set_cached_content(key1, "content1")
    cache_manager.set_cached_content(key2, "content2")
    
    # Clear specific entry
    cleared = cache_manager.clear_cache(key1)
    assert cleared == 1
    
    # key1 should be gone
    assert cache_manager.get_cached_content(key1) is None
    
    # key2 should still exist
    assert cache_manager.get_cached_content(key2) == "content2"


def test_clear_all_cache(cache_manager):
    """Test clearing all cache entries."""
    # Add multiple entries
    for i in range(5):
        cache_manager.set_cached_content(f"key{i}", f"content{i}")
    
    # Clear all
    cleared = cache_manager.clear_cache()
    assert cleared == 5
    
    # All should be gone
    for i in range(5):
        assert cache_manager.get_cached_content(f"key{i}") is None


def test_clear_expired_cache(cache_manager):
    """Test clearing only expired cache entries."""
    # Add valid entry
    cache_manager.set_cached_content("valid_key", "valid content", ttl=3600)
    
    # Add expired entry
    cache_manager.set_cached_content("expired_key", "expired content", ttl=1)
    time.sleep(1.1)
    
    # Clear expired
    cleared = cache_manager.clear_expired_cache()
    assert cleared == 1
    
    # Valid entry should still exist
    assert cache_manager.get_cached_content("valid_key") == "valid content"
    
    # Expired entry should be gone
    assert cache_manager.get_cached_content("expired_key") is None


def test_get_cache_stats(cache_manager):
    """Test getting cache statistics."""
    # Add some entries
    cache_manager.set_cached_content("key1", "content1", ttl=3600)
    cache_manager.set_cached_content("key2", "content2", ttl=1)
    
    # Wait for one to expire
    time.sleep(1.1)
    
    # Get stats
    stats = cache_manager.get_cache_stats()
    
    assert stats["total_entries"] == 2
    assert stats["valid_entries"] == 1
    assert stats["expired_entries"] == 1
    assert stats["total_size_bytes"] > 0
    assert stats["cache_dir"] == str(cache_manager.cache_dir)


def test_corrupted_cache_file(cache_manager, temp_cache_dir):
    """Test handling of corrupted cache files."""
    key = "corrupted_key"
    cache_file = cache_manager._get_cache_file_path(key)
    
    # Create corrupted cache file
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    with open(cache_file, "w") as f:
        f.write("invalid json {{{")
    
    # Should return None and delete corrupted file
    content = cache_manager.get_cached_content(key)
    assert content is None
    assert not cache_file.exists()


def test_cache_with_unicode_content(cache_manager):
    """Test caching content with unicode characters."""
    key = "unicode_key"
    content = "Unicode content: 한글, 日本語, 中文, Ελληνικά"
    
    cache_manager.set_cached_content(key, content)
    retrieved = cache_manager.get_cached_content(key)
    
    assert retrieved == content


def test_cache_with_large_content(cache_manager):
    """Test caching large content."""
    key = "large_key"
    content = "x" * 1000000  # 1MB of content
    
    cache_manager.set_cached_content(key, content)
    retrieved = cache_manager.get_cached_content(key)
    
    assert retrieved == content
    assert len(retrieved) == 1000000


def test_generate_cache_key_integration(cache_manager):
    """Test cache key generation with real-world examples."""
    # Test with SAP RAP repository
    key1 = cache_manager.generate_cache_key(
        "https://github.com/SAP-samples/abap-platform-rap-workshops",
        "rap1xx/rap100/exercises/ex01/README.md"
    )
    
    # Test with Fiori showcase
    key2 = cache_manager.generate_cache_key(
        "https://github.com/SAP-samples/fiori-elements-feature-showcase",
        "docs/features/list-report.md"
    )
    
    assert key1 != key2
    assert len(key1) == 64
    assert len(key2) == 64
