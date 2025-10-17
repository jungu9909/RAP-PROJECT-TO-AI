# FileContentFetcher Documentation

## Overview

The `FileContentFetcher` class provides efficient fetching and filtering of SAP RAP-related files from GitHub repositories. It's optimized for large repositories and supports batch operations with categorization of different file types.

## Features

- **Extension-based filtering**: Filter files by extension (.cds, .abap, .md, etc.)
- **RAP-specific categorization**: Automatically categorize files into CDS views, behavior definitions, service definitions, etc.
- **Efficient batch fetching**: Fetch multiple files concurrently with configurable limits
- **Size limits**: Skip files exceeding maximum size to avoid memory issues
- **Large repository support**: Efficiently handle repositories with thousands of files

## Installation

The `FileContentFetcher` is part of the `src.github` module:

```python
from src.github import GitHubClient, FileContentFetcher
```

## Basic Usage

### Initialize the Fetcher

```python
import asyncio
from src.github import GitHubClient, FileContentFetcher

async def main():
    # Create GitHub client
    async with GitHubClient(token="your_github_token") as client:
        # Create file fetcher
        fetcher = FileContentFetcher(
            github_client=client,
            max_file_size=1024 * 1024,  # 1MB
            max_concurrent=10,
        )

        # Use the fetcher...

asyncio.run(main())
```

### Fetch RAP Files

The main method `fetch_rap_files()` fetches and categorizes all RAP-related files:

```python
rap_files = await fetcher.fetch_rap_files(
    repo_url="https://github.com/SAP-samples/abap-platform-rap-workshops",
    branch="main",
    include_content=True,
)

# Access categorized files
print(f"CDS files: {len(rap_files['cds_files'])}")
print(f"Behavior files: {len(rap_files['behavior_files'])}")
print(f"Service files: {len(rap_files['service_files'])}")
```

### Filter Files by Extension

Use `filter_by_extension()` for custom filtering:

```python
# Get all files from repository
all_files = await client.fetch_repository_tree(
    repo_url="https://github.com/owner/repo",
    branch="main",
    recursive=True,
)

# Filter only CDS files
cds_files = fetcher.filter_by_extension(all_files, [".cds", ".asddls"])

# Filter markdown files
md_files = fetcher.filter_by_extension(all_files, [".md"])
```

## API Reference

### Class: FileContentFetcher

#### Constructor

```python
FileContentFetcher(
    github_client: GitHubClient,
    max_file_size: int = 1024 * 1024,
    max_concurrent: int = 10,
)
```

**Parameters:**

- `github_client`: GitHubClient instance for API operations
- `max_file_size`: Maximum file size to fetch in bytes (default: 1MB)
- `max_concurrent`: Maximum number of concurrent file fetches (default: 10)

#### Method: fetch_rap_files

```python
async def fetch_rap_files(
    repo_url: str,
    branch: str = "main",
    include_content: bool = True,
) -> Dict[str, List[Dict]]
```

Fetch and categorize RAP-related files from a repository.

**Parameters:**

- `repo_url`: GitHub repository URL
- `branch`: Branch name to fetch from (default: "main")
- `include_content`: Whether to fetch file content (default: True)

**Returns:**

Dictionary with categorized files:

```python
{
    "cds_files": [
        {
            "path": "src/view.cds",
            "type": "blob",
            "size": 1234,
            "sha": "abc123",
            "content": "..."  # if include_content=True
        },
        ...
    ],
    "behavior_files": [...],
    "service_files": [...],
    "metadata_files": [...],
    "abap_files": [...],
    "documentation": [...],
}
```

**File Categories:**

| Category         | Extensions        | Description            |
| ---------------- | ----------------- | ---------------------- |
| `cds_files`      | `.cds`, `.asddls` | CDS view definitions   |
| `behavior_files` | `.asddbdef`       | Behavior definitions   |
| `service_files`  | `.asdsrvd`        | Service definitions    |
| `metadata_files` | `.asdmex`         | Metadata extensions    |
| `abap_files`     | `.abap`           | ABAP code files        |
| `documentation`  | `.md`             | Markdown documentation |

#### Method: filter_by_extension

```python
def filter_by_extension(
    files: List[Dict],
    extensions: List[str],
) -> List[Dict]
```

Filter files by extension.

**Parameters:**

- `files`: List of file objects from repository tree
- `extensions`: List of extensions to filter (e.g., `[".cds", ".abap"]`)

**Returns:**

Filtered list of file objects.

**Features:**

- Case-insensitive matching
- Accepts extensions with or without leading dot
- Excludes directories (only returns blob types)
- Respects `max_file_size` limit

## Examples

### Example 1: Fetch Metadata Only (Fast)

For quick analysis without downloading file content:

```python
rap_files = await fetcher.fetch_rap_files(
    repo_url="https://github.com/SAP-samples/abap-platform-rap-workshops",
    branch="main",
    include_content=False,  # Don't fetch content
)

# Analyze file structure
for category, files in rap_files.items():
    print(f"{category}: {len(files)} files")
    for file_obj in files[:3]:
        print(f"  - {file_obj['path']} ({file_obj['size']} bytes)")
```

### Example 2: Fetch with Content for Analysis

For detailed pattern analysis:

```python
rap_files = await fetcher.fetch_rap_files(
    repo_url="https://github.com/SAP-samples/abap-platform-rap-workshops",
    branch="main",
    include_content=True,
)

# Analyze CDS view content
for cds_file in rap_files["cds_files"]:
    content = cds_file.get("content", "")
    if "@UI" in content:
        print(f"UI annotations found in: {cds_file['path']}")
```

### Example 3: Custom Filtering

Filter specific file types:

```python
# Get all files
all_files = await client.fetch_repository_tree(
    repo_url="https://github.com/owner/repo",
    recursive=True,
)

# Filter only documentation
docs = fetcher.filter_by_extension(all_files, [".md", ".txt"])

# Filter only CDS-related files
cds_files = fetcher.filter_by_extension(
    all_files,
    [".cds", ".asddls", ".asddbdef"]
)
```

### Example 4: Large Repository Handling

For large repositories, adjust settings:

```python
# Create fetcher with custom limits
fetcher = FileContentFetcher(
    github_client=client,
    max_file_size=512 * 1024,  # 512KB limit
    max_concurrent=20,  # More concurrent requests
)

# Fetch without content first to see what's available
metadata = await fetcher.fetch_rap_files(
    repo_url="https://github.com/large/repo",
    include_content=False,
)

# Then fetch content only for specific categories
if len(metadata["cds_files"]) < 100:
    # Fetch content only if reasonable number of files
    full_data = await fetcher.fetch_rap_files(
        repo_url="https://github.com/large/repo",
        include_content=True,
    )
```

## Performance Considerations

### File Size Limits

Files exceeding `max_file_size` are automatically skipped with a warning log:

```python
# Set appropriate size limit based on your needs
fetcher = FileContentFetcher(
    github_client=client,
    max_file_size=2 * 1024 * 1024,  # 2MB
)
```

### Concurrent Fetching

Adjust `max_concurrent` based on your rate limits and network:

```python
# Conservative (good for rate-limited scenarios)
fetcher = FileContentFetcher(client, max_concurrent=5)

# Aggressive (good with authentication and good network)
fetcher = FileContentFetcher(client, max_concurrent=20)
```

### Two-Phase Fetching

For large repositories, use two-phase approach:

1. **Phase 1**: Fetch metadata only (`include_content=False`)
2. **Phase 2**: Selectively fetch content for specific files

```python
# Phase 1: Get file list
metadata = await fetcher.fetch_rap_files(
    repo_url=repo_url,
    include_content=False,
)

# Phase 2: Fetch content for specific files
important_files = [
    f["path"] for f in metadata["cds_files"]
    if "consumption" in f["path"].lower()
]

contents = await client.fetch_multiple_files(
    repo_url=repo_url,
    file_paths=important_files,
)
```

## Error Handling

The fetcher handles errors gracefully:

```python
try:
    rap_files = await fetcher.fetch_rap_files(
        repo_url="https://github.com/owner/repo",
    )
except RepositoryNotFoundError:
    print("Repository not found or not accessible")
except RateLimitError as e:
    print(f"Rate limit exceeded. Retry after {e.retry_after} seconds")
except GitHubAccessError as e:
    print(f"GitHub API error: {e}")
```

### Partial Failures

When fetching content, individual file failures don't stop the entire operation:

```python
# Even if some files fail to fetch, others will succeed
rap_files = await fetcher.fetch_rap_files(
    repo_url=repo_url,
    include_content=True,
)

# Check which files have content
for file_obj in rap_files["cds_files"]:
    if "content" in file_obj:
        print(f"✓ {file_obj['path']}")
    else:
        print(f"✗ {file_obj['path']} (failed to fetch)")
```

## Logging

The fetcher uses structured logging for debugging:

```python
import structlog

# Configure logging to see fetcher operations
structlog.configure(
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
)

# Now fetcher operations will be logged
rap_files = await fetcher.fetch_rap_files(repo_url=repo_url)
```

Log events include:

- `file_content_fetcher_initialized`: Fetcher created
- `fetching_rap_files`: Starting fetch operation
- `repository_tree_fetched`: Tree retrieved
- `rap_files_filtered`: Files filtered by extension
- `file_category_count`: Files per category
- `fetching_content_for_files`: Starting content fetch
- `file_contents_fetched`: Content fetch complete
- `file_too_large_skipped`: File skipped due to size

## See Also

- [GitHubClient Documentation](./github_client.md)
- [Examples](../examples/file_fetcher_example.py)
- [Tests](../tests/test_file_fetcher.py)
