"""
Cache manager for GitHub API responses and file content.

This module provides a file system-based cache with TTL support for:
- GitHub API responses
- File content
- Repository trees
- Analysis results
"""

import hashlib
import json
import time
from pathlib import Path
from typing import Optional

import structlog

logger = structlog.get_logger(__name__)


class CacheManager:
    """
    File system-based cache manager with TTL support.
    
    Features:
    - TTL-based cache expiration
    - File system storage
    - Cache key generation from URL + file path
    - Automatic cache directory creation
    - Cache cleanup
    """
    
    def __init__(self, cache_dir: str = ".cache", default_ttl: int = 3600):
        """
        Initialize cache manager.
        
        Args:
            cache_dir: Directory to store cache files
            default_ttl: Default time-to-live in seconds (default: 1 hour)
        """
        self.cache_dir = Path(cache_dir)
        self.default_ttl = default_ttl
        
        # Create cache directory if it doesn't exist
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(
            "cache_manager_initialized",
            cache_dir=str(self.cache_dir),
            default_ttl=default_ttl,
        )
    
    def generate_cache_key(self, repo_url: str, file_path: str = "") -> str:
        """
        Generate cache key from repository URL and file path.
        
        Args:
            repo_url: GitHub repository URL
            file_path: Optional file path within repository
            
        Returns:
            Cache key as hexadecimal string
            
        Example:
            >>> manager = CacheManager()
            >>> key = manager.generate_cache_key(
            ...     "https://github.com/owner/repo",
            ...     "path/to/file.cds"
            ... )
            >>> print(key)
            'a1b2c3d4e5f6...'
        """
        # Normalize URL (remove trailing slashes, .git suffix)
        normalized_url = repo_url.rstrip("/").removesuffix(".git")
        
        # Combine URL and file path
        cache_input = f"{normalized_url}:{file_path}"
        
        # Generate SHA256 hash
        cache_key = hashlib.sha256(cache_input.encode("utf-8")).hexdigest()
        
        logger.debug(
            "cache_key_generated",
            repo_url=repo_url,
            file_path=file_path,
            cache_key=cache_key,
        )
        
        return cache_key
    
    def _get_cache_file_path(self, cache_key: str) -> Path:
        """
        Get full path to cache file.
        
        Args:
            cache_key: Cache key
            
        Returns:
            Path to cache file
        """
        return self.cache_dir / f"{cache_key}.json"
    
    def _is_cache_valid(self, cache_data: dict) -> bool:
        """
        Check if cache entry is still valid based on TTL.
        
        Args:
            cache_data: Cache data dictionary with 'expires_at' field
            
        Returns:
            True if cache is valid, False if expired
        """
        expires_at = cache_data.get("expires_at", 0)
        current_time = time.time()
        
        is_valid = current_time < expires_at
        
        if not is_valid:
            logger.debug(
                "cache_expired",
                expires_at=expires_at,
                current_time=current_time,
            )
        
        return is_valid
    
    def get_cached_content(self, key: str) -> Optional[str]:
        """
        Retrieve cached content by key.
        
        Args:
            key: Cache key
            
        Returns:
            Cached content as string, or None if not found or expired
            
        Example:
            >>> manager = CacheManager()
            >>> content = manager.get_cached_content("a1b2c3d4...")
            >>> if content:
            ...     print("Cache hit!")
            ... else:
            ...     print("Cache miss")
        """
        cache_file = self._get_cache_file_path(key)
        
        # Check if cache file exists
        if not cache_file.exists():
            logger.debug("cache_miss", key=key, reason="file_not_found")
            return None
        
        try:
            # Read cache file
            with open(cache_file, "r", encoding="utf-8") as f:
                cache_data = json.load(f)
            
            # Check if cache is still valid
            if not self._is_cache_valid(cache_data):
                logger.debug("cache_miss", key=key, reason="expired")
                # Delete expired cache file
                cache_file.unlink(missing_ok=True)
                return None
            
            content = cache_data.get("content")
            
            logger.debug(
                "cache_hit",
                key=key,
                content_size=len(content) if content else 0,
            )
            
            return content
        
        except (json.JSONDecodeError, KeyError, IOError) as e:
            logger.warning(
                "cache_read_error",
                key=key,
                error=str(e),
            )
            # Delete corrupted cache file
            cache_file.unlink(missing_ok=True)
            return None
    
    def set_cached_content(
        self,
        key: str,
        content: str,
        ttl: Optional[int] = None,
    ) -> None:
        """
        Store content in cache with TTL.
        
        Args:
            key: Cache key
            content: Content to cache
            ttl: Time-to-live in seconds (uses default_ttl if not specified)
            
        Example:
            >>> manager = CacheManager()
            >>> manager.set_cached_content(
            ...     "a1b2c3d4...",
            ...     "file content here",
            ...     ttl=7200  # 2 hours
            ... )
        """
        if ttl is None:
            ttl = self.default_ttl
        
        cache_file = self._get_cache_file_path(key)
        
        # Calculate expiration time
        expires_at = time.time() + ttl
        
        # Prepare cache data
        cache_data = {
            "content": content,
            "cached_at": time.time(),
            "expires_at": expires_at,
            "ttl": ttl,
        }
        
        try:
            # Write cache file
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
            
            logger.debug(
                "cache_set",
                key=key,
                content_size=len(content),
                ttl=ttl,
                expires_at=expires_at,
            )
        
        except IOError as e:
            logger.error(
                "cache_write_error",
                key=key,
                error=str(e),
            )
    
    def clear_cache(self, key: Optional[str] = None) -> int:
        """
        Clear cache entries.
        
        Args:
            key: Specific cache key to clear, or None to clear all
            
        Returns:
            Number of cache entries cleared
            
        Example:
            >>> manager = CacheManager()
            >>> # Clear specific entry
            >>> manager.clear_cache("a1b2c3d4...")
            1
            >>> # Clear all entries
            >>> manager.clear_cache()
            42
        """
        if key:
            # Clear specific cache entry
            cache_file = self._get_cache_file_path(key)
            if cache_file.exists():
                cache_file.unlink()
                logger.info("cache_cleared", key=key)
                return 1
            return 0
        else:
            # Clear all cache entries
            count = 0
            for cache_file in self.cache_dir.glob("*.json"):
                cache_file.unlink()
                count += 1
            
            logger.info("cache_cleared_all", count=count)
            return count
    
    def clear_expired_cache(self) -> int:
        """
        Remove all expired cache entries.
        
        Returns:
            Number of expired entries removed
            
        Example:
            >>> manager = CacheManager()
            >>> expired_count = manager.clear_expired_cache()
            >>> print(f"Removed {expired_count} expired entries")
        """
        count = 0
        
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    cache_data = json.load(f)
                
                if not self._is_cache_valid(cache_data):
                    cache_file.unlink()
                    count += 1
            
            except (json.JSONDecodeError, KeyError, IOError):
                # Remove corrupted cache files
                cache_file.unlink(missing_ok=True)
                count += 1
        
        logger.info("expired_cache_cleared", count=count)
        return count
    
    def get_cache_stats(self) -> dict:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache statistics:
            {
                "total_entries": 10,
                "valid_entries": 8,
                "expired_entries": 2,
                "total_size_bytes": 12345,
                "cache_dir": "/path/to/cache"
            }
        """
        total_entries = 0
        valid_entries = 0
        expired_entries = 0
        total_size = 0
        
        for cache_file in self.cache_dir.glob("*.json"):
            total_entries += 1
            total_size += cache_file.stat().st_size
            
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    cache_data = json.load(f)
                
                if self._is_cache_valid(cache_data):
                    valid_entries += 1
                else:
                    expired_entries += 1
            
            except (json.JSONDecodeError, KeyError, IOError):
                expired_entries += 1
        
        stats = {
            "total_entries": total_entries,
            "valid_entries": valid_entries,
            "expired_entries": expired_entries,
            "total_size_bytes": total_size,
            "cache_dir": str(self.cache_dir),
        }
        
        logger.info("cache_stats", **stats)
        return stats
