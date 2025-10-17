"""
Example usage of FileContentFetcher for SAP RAP repositories.

This example demonstrates how to:
1. Initialize the GitHub client and file fetcher
2. Fetch RAP-related files from a repository
3. Filter files by extension
4. Access categorized file content
"""

import asyncio
import os
from dotenv import load_dotenv

from src.github import GitHubClient, FileContentFetcher

# Load environment variables
load_dotenv()


async def main():
    """Main example function."""
    
    # Get GitHub token from environment
    github_token = os.getenv("GITHUB_TOKEN")
    
    # Example repository (SAP RAP workshop)
    repo_url = "https://github.com/SAP-samples/abap-platform-rap-workshops"
    branch = "main"
    
    print("=" * 80)
    print("SAP RAP File Content Fetcher Example")
    print("=" * 80)
    print()
    
    # Initialize GitHub client
    async with GitHubClient(token=github_token) as client:
        # Initialize file fetcher
        fetcher = FileContentFetcher(
            github_client=client,
            max_file_size=1024 * 1024,  # 1MB
            max_concurrent=10,
        )
        
        print(f"Repository: {repo_url}")
        print(f"Branch: {branch}")
        print()
        
        # Example 1: Fetch RAP files without content (faster, metadata only)
        print("Example 1: Fetching RAP file metadata (without content)")
        print("-" * 80)
        
        rap_files = await fetcher.fetch_rap_files(
            repo_url=repo_url,
            branch=branch,
            include_content=False,
        )
        
        # Display statistics
        print("\nFile Statistics:")
        for category, files in rap_files.items():
            print(f"  {category}: {len(files)} files")
        
        # Show some file paths
        if rap_files["cds_files"]:
            print("\nSample CDS files:")
            for file_obj in rap_files["cds_files"][:5]:
                print(f"  - {file_obj['path']} ({file_obj['size']} bytes)")
        
        print()
        
        # Example 2: Fetch RAP files with content
        print("Example 2: Fetching RAP files with content")
        print("-" * 80)
        
        rap_files_with_content = await fetcher.fetch_rap_files(
            repo_url=repo_url,
            branch=branch,
            include_content=True,
        )
        
        # Display first CDS file content
        if rap_files_with_content["cds_files"]:
            first_cds = rap_files_with_content["cds_files"][0]
            print(f"\nFirst CDS file: {first_cds['path']}")
            print(f"Size: {first_cds['size']} bytes")
            
            if "content" in first_cds:
                content_preview = first_cds["content"][:500]
                print(f"\nContent preview (first 500 chars):")
                print("-" * 80)
                print(content_preview)
                if len(first_cds["content"]) > 500:
                    print("...")
        
        print()
        
        # Example 3: Custom extension filtering
        print("Example 3: Custom extension filtering")
        print("-" * 80)
        
        # Fetch all files from repository
        all_files = await client.fetch_repository_tree(
            repo_url=repo_url,
            branch=branch,
            recursive=True,
        )
        
        print(f"\nTotal files in repository: {len(all_files)}")
        
        # Filter only markdown files
        md_files = fetcher.filter_by_extension(all_files, [".md"])
        print(f"Markdown files: {len(md_files)}")
        
        if md_files:
            print("\nMarkdown files found:")
            for file_obj in md_files[:10]:
                print(f"  - {file_obj['path']}")
        
        # Filter only CDS and behavior definition files
        cds_and_behavior = fetcher.filter_by_extension(
            all_files,
            [".cds", ".asddls", ".asddbdef"]
        )
        print(f"\nCDS and Behavior files: {len(cds_and_behavior)}")
        
        print()
        print("=" * 80)
        print("Example completed successfully!")
        print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
