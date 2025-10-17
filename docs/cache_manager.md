# CacheManager Documentation

## Overview

The `CacheManager` class provides a file system-based caching solution with TTL (Time-To-Live) support for GitHub API responses and file content. It helps reduce API calls and improve performance by storing frequently accessed data locally.

## Features

- **TTL-based expiration**: Automatic cache invalidation based on configurable time-to-live
- **File system storage**: Persistent cache stored as JSON files
- **Cache key generation**: Automatic key generation from repository URL and file path
- **Cache management**: Clear specific entries, all entries, or expired entries
- **Statistics**: Get insights into cache usage and performance
- **Unicode support**: Handle content with international characters
- **Error handling**: Graceful handling of corrupted cache files

## Installation

The CacheManager is part of the `src.github` module:

```python
from src.github import CacheManager
```

## Basic Usage

### Initialize Cache Manager

```python
from src.github import CacheManager

# Create cache manager with default settings
cache = CacheManager()

# Or customize cache directory and TTL
cache = CacheManager(
    cache_dir=".cache",      # Cache directory path
    default_ttl=3600         # Default TTL in seconds (1 hour)
)
```

### Generate Cache Key

```python
# Generate key from repository URL and file path
cache_key = cache.generate_cache_key(
    repo_url="https://github.com/owner/repo",
    file_path="path/to/file.cds"
)

# Generate key from repository URL only
cache_key = cache.generate_cache_key(
    repo_url="https://github.com/owner/repo"
)
```

### Store Content in Cache

```python
# Store with default TTL
cache.set_cached_content(
    key=cache_key,
    content="File content here"
)

# Store with custom TTL (2 hours)
cache.set_cached_content(
    key=cache_key,
    content="File content here",
    ttl=7200
)
```

### Retrieve Content from Cache

```python
# Try to get cached content
content = cache.get_cached_content(cache_key)

if content:
    print("Cache hit!")
    # Use cached content
else:
    print("Cache miss")
    # Fetch from source and cache it
```

## Integration with GitHubClient

The CacheManager is designed to work seamlessly with the GitHubClient:

```python
import asyncio
from src.github import CacheManager, GitHubClient

async def fetch_with_cache(repo_url: str, file_path: str):
    cache = CacheManager(cache_dir=".cache", default_ttl=3600)

    # Generate cache key
    cache_key = cache.generate_cache_key(repo_url, file_path)

    # Check cache first
    cached_content = cache.get_cached_content(cache_key)

    if cached_content:
        print("Using cached content")
        return cached_content

    # Cache miss - fetch from GitHub
    async with GitHubClient() as github:
        content = await github.fetch_file_content(repo_url, file_path)

        # Store in cache
        cache.set_cached_content(cache_key, content, ttl=3600)

        return content

# Run
asyncio.run(fetch_with_cache(
    "https://github.com/SAP-samples/abap-platform-rap-workshops",
    "README.md"
))
```

## Cache Management

### Clear Specific Entry

```python
# Clear a specific cache entry
cleared = cache.clear_cache(key=cache_key)
print(f"Cleared {cleared} entry")
```

### Clear All Entries

```python
# Clear all cache entries
cleared = cache.clear_cache()
print(f"Cleared {cleared} entries")
```

### Clear Expired Entries

```python
# Remove only expired entries
cleared = cache.clear_expired_cache()
print(f"Cleared {cleared} expired entries")
```

## Cache Statistics

Get insights into cache usage:

```python
stats = cache.get_cache_stats()

print(f"Total entries: {stats['total_entries']}")
print(f"Valid entries: {stats['valid_entries']}")
print(f"Expired entries: {stats['expired_entries']}")
print(f"Total size: {stats['total_size_bytes']} bytes")
print(f"Cache directory: {stats['cache_dir']}")
```

## Cache Key Generation

The cache key is generated using SHA256 hash of the normalized repository URL and file path:

```python
# These all generate the same key (URL normalization)
key1 = cache.generate_cache_key("https://github.com/owner/repo")
key2 = cache.generate_cache_key("https://github.com/owner/repo/")
key3 = cache.generate_cache_key("https://github.com/owner/repo.git")

assert key1 == key2 == key3
```

## Cache File Format

Cache files are stored as JSON with the following structure:

```json
{
  "content": "File content here",
  "cached_at": 1234567890.123,
  "expires_at": 1234571490.123,
  "ttl": 3600
}
```

## Configuration

### Cache Directory

By default, cache files are stored in `.cache/` directory. You can customize this:

```python
cache = CacheManager(cache_dir="custom/cache/path")
```

### Default TTL

The default TTL is 3600 seconds (1 hour). Customize it during initialization:

```python
# Cache for 2 hours by default
cache = CacheManager(default_ttl=7200)

# Cache for 30 minutes by default
cache = CacheManager(default_ttl=1800)
```

### Per-Entry TTL

Override the default TTL for specific entries:

```python
# Cache for 24 hours
cache.set_cached_content(key, content, ttl=86400)

# Cache for 5 minutes
cache.set_cached_content(key, content, ttl=300)
```

## Error Handling

The CacheManager handles errors gracefully:

- **Corrupted cache files**: Automatically deleted and logged
- **Missing cache directory**: Automatically created
- **Expired entries**: Automatically removed on access
- **I/O errors**: Logged but don't crash the application

```python
# Safe to use even if cache operations fail
content = cache.get_cached_content(key)
if content is None:
    # Either cache miss or error - fetch from source
    content = fetch_from_source()
```

## Best Practices

### 1. Use Appropriate TTL Values

```python
# Short-lived data (5 minutes)
cache.set_cached_content(key, content, ttl=300)

# Medium-lived data (1 hour) - default
cache.set_cached_content(key, content, ttl=3600)

# Long-lived data (24 hours)
cache.set_cached_content(key, content, ttl=86400)
```

### 2. Periodic Cache Cleanup

```python
import schedule

def cleanup_cache():
    cache = CacheManager()
    cleared = cache.clear_expired_cache()
    print(f"Cleared {cleared} expired entries")

# Run cleanup daily
schedule.every().day.at("03:00").do(cleanup_cache)
```

### 3. Cache Key Consistency

Always use the same format for generating cache keys:

```python
# Good - consistent format
key = cache.generate_cache_key(repo_url, file_path)

# Avoid - inconsistent format
key = f"{repo_url}:{file_path}"  # Don't do this
```

### 4. Monitor Cache Size

```python
stats = cache.get_cache_stats()

# Alert if cache is too large
if stats['total_size_bytes'] > 100_000_000:  # 100MB
    print("Warning: Cache size exceeds 100MB")
    cache.clear_expired_cache()
```

## Performance Considerations

### Cache Hit Rate

Monitor cache effectiveness:

```python
cache_hits = 0
cache_misses = 0

content = cache.get_cached_content(key)
if content:
    cache_hits += 1
else:
    cache_misses += 1

hit_rate = cache_hits / (cache_hits + cache_misses)
print(f"Cache hit rate: {hit_rate:.2%}")
```

### Memory vs Disk Trade-off

The CacheManager uses disk storage, which:

- ✓ Persists across application restarts
- ✓ Doesn't consume application memory
- ✗ Slower than in-memory cache
- ✗ Requires disk I/O

For high-performance scenarios, consider combining with an in-memory cache:

```python
from functools import lru_cache

# In-memory cache for hot data
@lru_cache(maxsize=100)
def get_hot_content(key: str) -> str:
    # Check disk cache
    return cache.get_cached_content(key)
```

## Examples

See `examples/cache_manager_example.py` for complete working examples:

```bash
python examples/cache_manager_example.py
```

## API Reference

### CacheManager

#### `__init__(cache_dir: str = ".cache", default_ttl: int = 3600)`

Initialize cache manager.

**Parameters:**

- `cache_dir`: Directory to store cache files
- `default_ttl`: Default time-to-live in seconds

#### `generate_cache_key(repo_url: str, file_path: str = "") -> str`

Generate cache key from repository URL and file path.

**Returns:** SHA256 hash as hexadecimal string

#### `get_cached_content(key: str) -> Optional[str]`

Retrieve cached content by key.

**Returns:** Cached content or None if not found/expired

#### `set_cached_content(key: str, content: str, ttl: Optional[int] = None) -> None`

Store content in cache with TTL.

**Parameters:**

- `key`: Cache key
- `content`: Content to cache
- `ttl`: Time-to-live in seconds (uses default_ttl if not specified)

#### `clear_cache(key: Optional[str] = None) -> int`

Clear cache entries.

**Parameters:**

- `key`: Specific cache key to clear, or None to clear all

**Returns:** Number of entries cleared

#### `clear_expired_cache() -> int`

Remove all expired cache entries.

**Returns:** Number of expired entries removed

#### `get_cache_stats() -> dict`

Get cache statistics.

**Returns:** Dictionary with cache statistics

## Troubleshooting

### Cache Not Working

1. Check cache directory permissions
2. Verify TTL is not too short
3. Check disk space availability

### Cache Files Growing Too Large

1. Reduce default TTL
2. Run periodic cleanup: `cache.clear_expired_cache()`
3. Clear all cache: `cache.clear_cache()`

### Corrupted Cache Files

The CacheManager automatically handles corrupted files by:

1. Logging the error
2. Deleting the corrupted file
3. Returning None (cache miss)

## Related Documentation

- [GitHubClient Documentation](./github_client.md)
- [FileContentFetcher Documentation](./file_fetcher.md)
