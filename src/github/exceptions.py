"""
Custom exceptions for GitHub API operations.
"""


class GitHubAccessError(Exception):
    """Base exception for GitHub API access errors."""
    
    def __init__(self, message: str, status_code: int = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class RateLimitError(GitHubAccessError):
    """Exception raised when GitHub API rate limit is exceeded."""
    
    def __init__(self, message: str, retry_after: int = None, reset_at: int = None):
        super().__init__(message, status_code=429)
        self.retry_after = retry_after
        self.reset_at = reset_at


class RepositoryNotFoundError(GitHubAccessError):
    """Exception raised when repository is not found or not accessible."""
    
    def __init__(self, repo_url: str):
        message = f"Repository not found or not accessible: {repo_url}"
        super().__init__(message, status_code=404)
        self.repo_url = repo_url


class AuthenticationError(GitHubAccessError):
    """Exception raised when GitHub authentication fails."""
    
    def __init__(self, message: str = "GitHub authentication failed"):
        super().__init__(message, status_code=401)


class FileNotFoundError(GitHubAccessError):
    """Exception raised when a file is not found in the repository."""
    
    def __init__(self, file_path: str, repo_url: str):
        message = f"File not found: {file_path} in repository {repo_url}"
        super().__init__(message, status_code=404)
        self.file_path = file_path
        self.repo_url = repo_url
