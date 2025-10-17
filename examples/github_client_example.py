"""
Example usage of GitHubClient for fetching repository content.

This script demonstrates how to use the GitHubClient to:
1. Fetch repository tree
2. Fetch single file content
3. Fetch multiple files concurrently
4. Check rate limit status
"""

import asyncio
import os
from src.github.client import GitHubClient
from src.github.exceptions import GitHubAccessError, RateLimitError


async def main():
    """Main example function."""
    
    # Get GitHub token from environment (optional)
    token = os.getenv("GITHUB_TOKEN")
    
    # Example repository
    repo_url = "https://github.com/SAP-samples/abap-platform-rap-workshops"
    branch = "main"
    
    # Create client (use context manager for automatic cleanup)
    async with GitHubClient(token=token) as client:
        print("=" * 70)
        print("GitHub Client Example")
        print("=" * 70)
        
        try:
            # 1. Check rate limit status
            print("\n1. Checking rate limit status...")
            rate_limit = await client.get_rate_limit_status()
            print(f"   Rate limit: {rate_limit.get('remaining')}/{rate_limit.get('limit')}")
            print(f"   Resets at: {rate_limit.get('reset')}")
            
            # 2. Fetch repository tree
            print(f"\n2. Fetching repository tree from {repo_url}...")
            tree = await client.fetch_repository_tree(repo_url, branch=branch)
            print(f"   Found {len(tree)} files/directories")
            
            # Filter for CDS files
            cds_files = [f for f in tree if f.get("path", "").endswith(".cds")]
            print(f"   Found {len(cds_files)} CDS files")
            
            if cds_files:
                # Show first few CDS files
                print("\n   Sample CDS files:")
                for f in cds_files[:5]:
                    print(f"   - {f['path']}")
            
            # 3. Fetch single file content
            if cds_files:
                print(f"\n3. Fetching content of first CDS file...")
                first_file = cds_files[0]["path"]
                content = await client.fetch_file_content(
                    repo_url, 
                    first_file, 
                    branch=branch
                )
                print(f"   File: {first_file}")
                print(f"   Size: {len(content)} bytes")
                print(f"   First 200 characters:")
                print(f"   {content[:200]}...")
            
            # 4. Fetch multiple files concurrently
            if len(cds_files) > 1:
                print(f"\n4. Fetching multiple files concurrently...")
                file_paths = [f["path"] for f in cds_files[:3]]
                contents = await client.fetch_multiple_files(
                    repo_url,
                    file_paths,
                    branch=branch,
                    max_concurrent=3
                )
                print(f"   Successfully fetched {len(contents)} files:")
                for path in contents.keys():
                    print(f"   - {path} ({len(contents[path])} bytes)")
            
            print("\n" + "=" * 70)
            print("Example completed successfully!")
            print("=" * 70)
        
        except RateLimitError as e:
            print(f"\n❌ Rate limit exceeded!")
            print(f"   Message: {e.message}")
            print(f"   Retry after: {e.retry_after} seconds")
            print(f"   Tip: Set GITHUB_TOKEN environment variable for higher limits")
        
        except GitHubAccessError as e:
            print(f"\n❌ GitHub access error!")
            print(f"   Message: {e.message}")
            print(f"   Status code: {e.status_code}")
        
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
