"""
Example usage of CacheManager.

This example demonstrates:
- Basic cache operations (set/get)
- Cache key generation
- TTL-based expiration
- Cache statistics
- Integration with GitHubClient
"""

import asyncio
import sys
import time
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.github import CacheManager, GitHubClient


async def basic_cache_example():
    """Demonstrate basic cache operations."""
    print("=== Basic Cache Operations ===\n")
    
    # Initialize cache manager
    cache = CacheManager(cache_dir=".cache", default_ttl=3600)
    
    # Generate cache key
    repo_url = "https://github.com/SAP-samples/abap-platform-rap-workshops"
    file_path = "rap1xx/rap100/exercises/ex01/README.md"
    cache_key = cache.generate_cache_key(repo_url, file_path)
    
    print(f"Repository: {repo_url}")
    print(f"File: {file_path}")
    print(f"Cache Key: {cache_key}\n")
    
    # Store content in cache
    content = "This is sample file content from GitHub"
    cache.set_cached_content(cache_key, content, ttl=3600)
    print("✓ Content cached with 1 hour TTL\n")
    
    # Retrieve from cache
    cached_content = cache.get_cached_content(cache_key)
    if cached_content:
        print(f"✓ Cache hit! Retrieved content: {cached_content[:50]}...\n")
    else:
        print("✗ Cache miss\n")


async def cache_expiration_example():
    """Demonstrate cache expiration."""
    print("=== Cache Expiration ===\n")
    
    cache = CacheManager(cache_dir=".cache")
    
    # Set cache with short TTL
    key = "short_lived_key"
    cache.set_cached_content(key, "Temporary content", ttl=2)
    print("✓ Content cached with 2 second TTL")
    
    # Immediate retrieval
    content = cache.get_cached_content(key)
    print(f"✓ Immediate retrieval: {content}")
    
    # Wait for expiration
    print("⏳ Waiting 3 seconds for expiration...")
    time.sleep(3)
    
    # Try to retrieve expired content
    content = cache.get_cached_content(key)
    if content is None:
        print("✓ Content expired as expected\n")
    else:
        print("✗ Content should have expired\n")


async def cache_with_github_client():
    """Demonstrate cache integration with GitHubClient."""
    print("=== Cache Integration with GitHubClient ===\n")
    
    # Initialize cache and GitHub client
    cache = CacheManager(cache_dir=".cache", default_ttl=3600)
    
    # Note: Set GITHUB_TOKEN environment variable for authentication
    async with GitHubClient() as github:
        repo_url = "https://github.com/SAP-samples/abap-platform-rap-workshops"
        file_path = "README.md"
        
        # Generate cache key
        cache_key = cache.generate_cache_key(repo_url, file_path)
        
        # Check cache first
        print(f"Fetching: {file_path}")
        cached_content = cache.get_cached_content(cache_key)
        
        if cached_content:
            print("✓ Cache hit! Using cached content")
            content = cached_content
        else:
            print("✗ Cache miss. Fetching from GitHub...")
            try:
                content = await github.fetch_file_content(repo_url, file_path)
                
                # Store in cache
                cache.set_cached_content(cache_key, content, ttl=3600)
                print("✓ Content fetched and cached")
            except Exception as e:
                print(f"✗ Error fetching content: {e}")
                return
        
        print(f"\nContent preview (first 200 chars):")
        print(content[:200])
        print("...\n")


async def cache_statistics_example():
    """Demonstrate cache statistics."""
    print("=== Cache Statistics ===\n")
    
    cache = CacheManager(cache_dir=".cache")
    
    # Add some entries
    print("Adding cache entries...")
    for i in range(5):
        cache.set_cached_content(f"key_{i}", f"Content {i}", ttl=3600)
    
    # Add an entry that will expire soon
    cache.set_cached_content("expiring_key", "Expiring content", ttl=1)
    
    print("✓ Added 6 cache entries (5 valid, 1 expiring)\n")
    
    # Wait for one to expire
    time.sleep(1.5)
    
    # Get statistics
    stats = cache.get_cache_stats()
    
    print("Cache Statistics:")
    print(f"  Total entries: {stats['total_entries']}")
    print(f"  Valid entries: {stats['valid_entries']}")
    print(f"  Expired entries: {stats['expired_entries']}")
    print(f"  Total size: {stats['total_size_bytes']:,} bytes")
    print(f"  Cache directory: {stats['cache_dir']}\n")
    
    # Clear expired entries
    cleared = cache.clear_expired_cache()
    print(f"✓ Cleared {cleared} expired entries\n")
    
    # Get updated statistics
    stats = cache.get_cache_stats()
    print("Updated Statistics:")
    print(f"  Total entries: {stats['total_entries']}")
    print(f"  Valid entries: {stats['valid_entries']}")
    print(f"  Expired entries: {stats['expired_entries']}\n")


async def cache_management_example():
    """Demonstrate cache management operations."""
    print("=== Cache Management ===\n")
    
    cache = CacheManager(cache_dir=".cache")
    
    # Add multiple entries
    print("Adding cache entries...")
    cache.set_cached_content("keep_key", "Keep this", ttl=3600)
    cache.set_cached_content("delete_key", "Delete this", ttl=3600)
    print("✓ Added 2 entries\n")
    
    # Clear specific entry
    print("Clearing specific entry...")
    cleared = cache.clear_cache("delete_key")
    print(f"✓ Cleared {cleared} entry\n")
    
    # Verify
    if cache.get_cached_content("keep_key"):
        print("✓ 'keep_key' still exists")
    if not cache.get_cached_content("delete_key"):
        print("✓ 'delete_key' was deleted\n")
    
    # Clear all cache
    print("Clearing all cache...")
    cleared = cache.clear_cache()
    print(f"✓ Cleared {cleared} entries\n")


async def main():
    """Run all examples."""
    print("\n" + "="*60)
    print("CacheManager Examples")
    print("="*60 + "\n")
    
    try:
        await basic_cache_example()
        await cache_expiration_example()
        await cache_statistics_example()
        await cache_management_example()
        
        # Uncomment to test with real GitHub API
        # await cache_with_github_client()
        
        print("="*60)
        print("All examples completed!")
        print("="*60 + "\n")
    
    except Exception as e:
        print(f"\n✗ Error: {e}\n")


if __name__ == "__main__":
    asyncio.run(main())
