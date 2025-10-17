# GitHub Client Documentation

## Overview

The `GitHubClient` is an asynchronous HTTP client for interacting with the GitHub API. It provides methods for fetching repository content, handling authentication, managing rate limits, and implementing retry logic.

## Features

- **Asynchronous operations** using `httpx`
- **Authentication** with GitHub personal access tokens
- **Rate limit handling** with automatic detection
- **Retry logic** with exponential backoff
- **Batch operations** for fetching multiple files concurrently
- **Multiple URL formats** support (HTTPS, SSH, owner/repo)

## Installation

```bash
pip install httpx structlog
```

## Basic Usage

### Initialize Client

```python
from src.github.client import GitHubClient

# Without authentication (lower rate limits)
client = GitHubClient()

# With authentication (higher rate limits)
client = GitHubClient(token="your_github_token")

# With custom settings
client = GitHubClient(
    token="your_token",
    timeout=60,
    max_retries=5
)
```

### Using Context Manager (Recommended)

```python
async with GitHubClient(token="your_token") as client:
    # Use client here
    tree = await client.fetch_repository_tree("owner/repo")
# Client is automatically closed
```

## API Methods

### fetch_repository_tree()

Fetch the complete file tree of a repository.

**Parameters:**

- `repo_url` (str): GitHub repository URL
- `branch` (str): Branch name (default: "main")
- `recursive` (bool): Fetch tree recursively (default: True)

**Returns:** List of file/directory objects

**Example:**

```python
tree = await client.fetch_repository_tree(
    "https://github.com/owner/repo",
    branch="main"
)

for item in tree:
    print(f"{item['type']}: {item['path']}")
```

### fetch_file_content()

Fetch content of a single file from the repository.

**Parameters:**

- `repo_url` (str): GitHub repository URL
- `file_path` (str): Path to file in repository
- `branch` (str): Branch name (default: "main")

**Returns:** File content as string

**Example:**

```python
content = await client.fetch_file_content(
    "owner/repo",
    "src/main.py",
    branch="main"
)
print(content)
```

### fetch_multiple_files()

Fetch multiple files concurrently from the repository.

**Parameters:**

- `repo_url` (str): GitHub repository URL
- `file_paths` (List[str]): List of file paths to fetch
- `branch` (str): Branch name (default: "main")
- `max_concurrent` (int): Maximum concurrent requests (default: 10)

**Returns:** Dictionary mapping file paths to their content

**Example:**

```python
files = await client.fetch_multiple_files(
    "owner/repo",
    ["file1.py", "file2.py", "file3.py"],
    max_concurrent=5
)

for path, content in files.items():
    print(f"{path}: {len(content)} bytes")
```

### get_rate_limit_status()

Get current GitHub API rate limit status.

**Returns:** Dictionary with rate limit information

**Example:**

```python
status = await client.get_rate_limit_status()
print(f"Remaining: {status['remaining']}/{status['limit']}")
```

## Exception Handling

The client raises specific exceptions for different error scenarios:

```python
from src.github.exceptions import (
    GitHubAccessError,
    RateLimitError,
    RepositoryNotFoundError,
    AuthenticationError,
    FileNotFoundError
)

try:
    content = await client.fetch_file_content("owner/repo", "file.txt")
except RateLimitError as e:
    print(f"Rate limit exceeded. Retry after {e.retry_after} seconds")
except RepositoryNotFoundError as e:
    print(f"Repository not found: {e.repo_url}")
except AuthenticationError:
    print("Authentication failed. Check your token.")
except FileNotFoundError as e:
    print(f"File not found: {e.file_path}")
except GitHubAccessError as e:
    print(f"GitHub error: {e.message}")
```

## Rate Limiting

GitHub API has rate limits:

- **Unauthenticated**: 60 requests/hour
- **Authenticated**: 5,000 requests/hour

The client automatically:

- Detects rate limit errors
- Provides retry information
- Logs rate limit status

## Retry Logic

The client implements exponential backoff for retries:

- Retries on server errors (5xx)
- Retries on rate limit errors (429)
- Does not retry on client errors (4xx, except 429)
- Configurable max retries (default: 3)

## Best Practices

1. **Use authentication** for higher rate limits
2. **Use context manager** for automatic cleanup
3. **Batch operations** when fetching multiple files
4. **Handle exceptions** appropriately
5. **Monitor rate limits** in production

## Complete Example

See `examples/github_client_example.py` for a complete working example.
