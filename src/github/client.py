"""
GitHub API client for fetching repository content.

This module provides an asynchronous GitHub API client with support for:
- Repository tree fetching
- File content retrieval
- Batch file operations
- Authentication
- Rate limit handling
- Retry logic
"""

import asyncio
import base64
import re
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

import httpx
import structlog

from .exceptions import (
    AuthenticationError,
    FileNotFoundError,
    GitHubAccessError,
    RateLimitError,
    RepositoryNotFoundError,
)

logger = structlog.get_logger(__name__)


class GitHubClient:
    """
    Asynchronous GitHub API client for repository operations.
    
    Supports:
    - Public and private repositories (with token)
    - Rate limit handling
    - Automatic retries with exponential backoff
    - Batch file operations
    """
    
    def __init__(
        self,
        token: Optional[str] = None,
        base_url: str = "https://api.github.com",
        timeout: int = 30,
        max_retries: int = 3,
    ):
        """
        Initialize GitHub client.
        
        Args:
            token: GitHub personal access token for authentication
            base_url: GitHub API base URL
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
        """
        self.token = token
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        
        # Build headers
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        
        # Create async HTTP client
        self.client = httpx.AsyncClient(
            headers=headers,
            timeout=timeout,
            follow_redirects=True,
        )
        
        logger.info(
            "github_client_initialized",
            authenticated=bool(self.token),
            base_url=self.base_url,
            timeout=timeout,
            max_retries=max_retries,
        )
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
        logger.debug("github_client_closed")
    
    def _parse_repo_url(self, repo_url: str) -> Tuple[str, str]:
        """
        Parse GitHub repository URL to extract owner and repo name.
        
        Args:
            repo_url: GitHub repository URL
            
        Returns:
            Tuple of (owner, repo_name)
            
        Raises:
            ValueError: If URL format is invalid
        """
        # Handle various GitHub URL formats:
        # - https://github.com/owner/repo
        # - https://github.com/owner/repo.git
        # - git@github.com:owner/repo.git
        # - owner/repo
        
        # Remove .git suffix if present
        repo_url = repo_url.rstrip("/").removesuffix(".git")
        
        # Handle SSH format
        if repo_url.startswith("git@github.com:"):
            path = repo_url.replace("git@github.com:", "")
        # Handle HTTPS format
        elif "github.com" in repo_url:
            parsed = urlparse(repo_url)
            path = parsed.path.lstrip("/")
        # Handle owner/repo format
        else:
            path = repo_url
        
        # Split into owner and repo
        parts = path.split("/")
        if len(parts) < 2:
            raise ValueError(f"Invalid repository URL format: {repo_url}")
        
        owner, repo = parts[0], parts[1]
        
        if not owner or not repo:
            raise ValueError(f"Invalid repository URL format: {repo_url}")
        
        logger.debug("repo_url_parsed", owner=owner, repo=repo, original_url=repo_url)
        return owner, repo
    
    def _check_rate_limit(self, response: httpx.Response) -> None:
        """
        Check rate limit headers and raise exception if limit exceeded.
        
        Args:
            response: HTTP response object
            
        Raises:
            RateLimitError: If rate limit is exceeded
        """
        if response.status_code == 403:
            # Check if it's a rate limit error
            remaining = response.headers.get("X-RateLimit-Remaining")
            if remaining == "0":
                reset_at = int(response.headers.get("X-RateLimit-Reset", 0))
                retry_after = reset_at - int(asyncio.get_event_loop().time())
                
                logger.warning(
                    "rate_limit_exceeded",
                    reset_at=reset_at,
                    retry_after=retry_after,
                )
                
                raise RateLimitError(
                    message="GitHub API rate limit exceeded",
                    retry_after=max(0, retry_after),
                    reset_at=reset_at,
                )
    
    async def _make_request(
        self,
        method: str,
        url: str,
        **kwargs,
    ) -> httpx.Response:
        """
        Make HTTP request with retry logic and error handling.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Request URL
            **kwargs: Additional arguments for httpx request
            
        Returns:
            HTTP response object
            
        Raises:
            GitHubAccessError: On request failure
            RateLimitError: On rate limit exceeded
        """
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                logger.debug(
                    "github_request",
                    method=method,
                    url=url,
                    attempt=attempt + 1,
                )
                
                response = await self.client.request(method, url, **kwargs)
                
                # Check rate limit
                self._check_rate_limit(response)
                
                # Raise for HTTP errors
                response.raise_for_status()
                
                logger.debug(
                    "github_request_success",
                    method=method,
                    url=url,
                    status_code=response.status_code,
                )
                
                return response
            
            except httpx.HTTPStatusError as e:
                last_exception = e
                status_code = e.response.status_code
                
                # Don't retry on client errors (except rate limit)
                if 400 <= status_code < 500 and status_code != 429:
                    if status_code == 401:
                        raise AuthenticationError(
                            "GitHub authentication failed. Check your token."
                        )
                    elif status_code == 404:
                        raise RepositoryNotFoundError(url)
                    else:
                        raise GitHubAccessError(
                            f"GitHub API error: {e.response.text}",
                            status_code=status_code,
                        )
                
                # Retry on server errors or rate limit
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.warning(
                        "github_request_retry",
                        attempt=attempt + 1,
                        wait_time=wait_time,
                        status_code=status_code,
                    )
                    await asyncio.sleep(wait_time)
                    continue
            
            except (httpx.RequestError, httpx.TimeoutException) as e:
                last_exception = e
                
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    logger.warning(
                        "github_request_retry",
                        attempt=attempt + 1,
                        wait_time=wait_time,
                        error=str(e),
                    )
                    await asyncio.sleep(wait_time)
                    continue
        
        # All retries exhausted
        logger.error(
            "github_request_failed",
            method=method,
            url=url,
            error=str(last_exception),
        )
        raise GitHubAccessError(
            f"GitHub API request failed after {self.max_retries} attempts: {last_exception}"
        )
    
    async def fetch_repository_tree(
        self,
        repo_url: str,
        branch: str = "main",
        recursive: bool = True,
    ) -> List[Dict]:
        """
        Fetch repository file tree.
        
        Args:
            repo_url: GitHub repository URL
            branch: Branch name to fetch
            recursive: Whether to fetch tree recursively
            
        Returns:
            List of file/directory objects with structure:
            [
                {
                    "path": "path/to/file.ext",
                    "type": "blob" | "tree",
                    "sha": "file_sha",
                    "size": 1234,
                    "url": "api_url"
                },
                ...
            ]
            
        Raises:
            RepositoryNotFoundError: If repository not found
            GitHubAccessError: On API error
        """
        owner, repo = self._parse_repo_url(repo_url)
        
        logger.info(
            "fetching_repository_tree",
            owner=owner,
            repo=repo,
            branch=branch,
            recursive=recursive,
        )
        
        # Get the tree SHA for the branch
        ref_url = f"{self.base_url}/repos/{owner}/{repo}/git/ref/heads/{branch}"
        
        try:
            ref_response = await self._make_request("GET", ref_url)
            ref_data = ref_response.json()
            commit_sha = ref_data["object"]["sha"]
        except GitHubAccessError:
            # Try with default branch if specified branch not found
            if branch != "main":
                logger.warning(
                    "branch_not_found_trying_main",
                    branch=branch,
                    owner=owner,
                    repo=repo,
                )
                return await self.fetch_repository_tree(repo_url, "main", recursive)
            raise
        
        # Get the tree
        tree_url = f"{self.base_url}/repos/{owner}/{repo}/git/trees/{commit_sha}"
        if recursive:
            tree_url += "?recursive=1"
        
        tree_response = await self._make_request("GET", tree_url)
        tree_data = tree_response.json()
        
        files = tree_data.get("tree", [])
        
        logger.info(
            "repository_tree_fetched",
            owner=owner,
            repo=repo,
            branch=branch,
            file_count=len(files),
        )
        
        return files
    
    async def fetch_file_content(
        self,
        repo_url: str,
        file_path: str,
        branch: str = "main",
    ) -> str:
        """
        Fetch content of a single file from repository.
        
        Args:
            repo_url: GitHub repository URL
            file_path: Path to file in repository
            branch: Branch name
            
        Returns:
            File content as string
            
        Raises:
            FileNotFoundError: If file not found
            GitHubAccessError: On API error
        """
        owner, repo = self._parse_repo_url(repo_url)
        
        logger.debug(
            "fetching_file_content",
            owner=owner,
            repo=repo,
            file_path=file_path,
            branch=branch,
        )
        
        # Use contents API
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/{file_path}"
        params = {"ref": branch}
        
        try:
            response = await self._make_request("GET", url, params=params)
            data = response.json()
            
            # Decode base64 content
            if "content" in data:
                content = base64.b64decode(data["content"]).decode("utf-8")
                
                logger.debug(
                    "file_content_fetched",
                    file_path=file_path,
                    size=len(content),
                )
                
                return content
            else:
                raise GitHubAccessError(
                    f"No content found for file: {file_path}"
                )
        
        except RepositoryNotFoundError:
            raise FileNotFoundError(file_path, repo_url)
    
    async def fetch_multiple_files(
        self,
        repo_url: str,
        file_paths: List[str],
        branch: str = "main",
        max_concurrent: int = 10,
    ) -> Dict[str, str]:
        """
        Fetch multiple files concurrently from repository.
        
        Args:
            repo_url: GitHub repository URL
            file_paths: List of file paths to fetch
            branch: Branch name
            max_concurrent: Maximum number of concurrent requests
            
        Returns:
            Dictionary mapping file paths to their content:
            {
                "path/to/file1.ext": "content1",
                "path/to/file2.ext": "content2",
                ...
            }
            
        Note:
            Files that fail to fetch will be logged but not included in result
        """
        logger.info(
            "fetching_multiple_files",
            repo_url=repo_url,
            file_count=len(file_paths),
            branch=branch,
        )
        
        # Create semaphore to limit concurrent requests
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def fetch_with_semaphore(file_path: str) -> Tuple[str, Optional[str]]:
            """Fetch single file with semaphore control."""
            async with semaphore:
                try:
                    content = await self.fetch_file_content(
                        repo_url, file_path, branch
                    )
                    return file_path, content
                except Exception as e:
                    logger.warning(
                        "file_fetch_failed",
                        file_path=file_path,
                        error=str(e),
                    )
                    return file_path, None
        
        # Fetch all files concurrently
        tasks = [fetch_with_semaphore(path) for path in file_paths]
        results = await asyncio.gather(*tasks)
        
        # Filter out failed fetches
        file_contents = {
            path: content
            for path, content in results
            if content is not None
        }
        
        logger.info(
            "multiple_files_fetched",
            requested=len(file_paths),
            successful=len(file_contents),
            failed=len(file_paths) - len(file_contents),
        )
        
        return file_contents
    
    async def get_rate_limit_status(self) -> Dict:
        """
        Get current rate limit status.
        
        Returns:
            Dictionary with rate limit information:
            {
                "limit": 5000,
                "remaining": 4999,
                "reset": 1234567890,
                "used": 1
            }
        """
        url = f"{self.base_url}/rate_limit"
        response = await self._make_request("GET", url)
        data = response.json()
        
        core_limits = data.get("resources", {}).get("core", {})
        
        logger.info(
            "rate_limit_status",
            limit=core_limits.get("limit"),
            remaining=core_limits.get("remaining"),
            reset=core_limits.get("reset"),
        )
        
        return core_limits
