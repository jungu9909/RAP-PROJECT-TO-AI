"""
File content fetcher for SAP RAP repositories.

This module provides functionality to fetch and filter RAP-related files
from GitHub repositories efficiently.
"""

from typing import Dict, List, Optional, Set

import structlog

from .client import GitHubClient

logger = structlog.get_logger(__name__)


class FileContentFetcher:
    """
    Fetches and filters file content from GitHub repositories.
    
    Optimized for SAP RAP projects with support for:
    - Extension-based filtering (.cds, .abap, .md)
    - Efficient handling of large repositories
    - Batch file fetching
    - RAP-specific file categorization
    """
    
    # RAP-related file extensions
    RAP_EXTENSIONS = {
        ".cds",      # CDS view definitions
        ".abap",     # ABAP code
        ".asddls",   # CDS data definition
        ".asddbdef", # Behavior definition
        ".asdsrvd",  # Service definition
        ".asdmex",   # Metadata extension
        ".md",       # Documentation
    }
    
    # File type categories for RAP projects
    FILE_CATEGORIES = {
        "cds_files": {".cds", ".asddls"},
        "behavior_files": {".asddbdef"},
        "service_files": {".asdsrvd"},
        "metadata_files": {".asdmex"},
        "abap_files": {".abap"},
        "documentation": {".md"},
    }
    
    def __init__(
        self,
        github_client: GitHubClient,
        max_file_size: int = 1024 * 1024,  # 1MB default
        max_concurrent: int = 10,
    ):
        """
        Initialize file content fetcher.
        
        Args:
            github_client: GitHubClient instance for API operations
            max_file_size: Maximum file size to fetch in bytes
            max_concurrent: Maximum concurrent file fetches
        """
        self.github_client = github_client
        self.max_file_size = max_file_size
        self.max_concurrent = max_concurrent
        
        logger.info(
            "file_content_fetcher_initialized",
            max_file_size=max_file_size,
            max_concurrent=max_concurrent,
        )
    
    def filter_by_extension(
        self,
        files: List[Dict],
        extensions: List[str],
    ) -> List[Dict]:
        """
        Filter files by extension.
        
        Args:
            files: List of file objects from repository tree
            extensions: List of extensions to filter (e.g., [".cds", ".abap"])
            
        Returns:
            Filtered list of file objects
            
        Example:
            >>> files = [
            ...     {"path": "src/view.cds", "type": "blob", "size": 1000},
            ...     {"path": "src/code.abap", "type": "blob", "size": 2000},
            ...     {"path": "src/data.json", "type": "blob", "size": 500},
            ... ]
            >>> fetcher.filter_by_extension(files, [".cds", ".abap"])
            [
                {"path": "src/view.cds", "type": "blob", "size": 1000},
                {"path": "src/code.abap", "type": "blob", "size": 2000},
            ]
        """
        # Normalize extensions to lowercase and ensure they start with dot
        normalized_extensions = {
            ext.lower() if ext.startswith(".") else f".{ext.lower()}"
            for ext in extensions
        }
        
        filtered_files = []
        
        for file_obj in files:
            # Only process blob (file) types, not trees (directories)
            if file_obj.get("type") != "blob":
                continue
            
            file_path = file_obj.get("path", "")
            
            # Check if file has one of the target extensions
            if any(file_path.lower().endswith(ext) for ext in normalized_extensions):
                # Check file size limit
                file_size = file_obj.get("size", 0)
                if file_size <= self.max_file_size:
                    filtered_files.append(file_obj)
                else:
                    logger.warning(
                        "file_too_large_skipped",
                        file_path=file_path,
                        file_size=file_size,
                        max_size=self.max_file_size,
                    )
        
        logger.debug(
            "files_filtered_by_extension",
            total_files=len(files),
            filtered_count=len(filtered_files),
            extensions=list(normalized_extensions),
        )
        
        return filtered_files

    async def fetch_rap_files(
        self,
        repo_url: str,
        branch: str = "main",
        include_content: bool = True,
    ) -> Dict[str, List[Dict]]:
        """
        Fetch RAP-related files from repository with categorization.
        
        This method efficiently fetches and categorizes SAP RAP files from
        a GitHub repository. It filters files by extension and optionally
        fetches their content in batches.
        
        Args:
            repo_url: GitHub repository URL
            branch: Branch name to fetch from
            include_content: Whether to fetch file content (default: True)
            
        Returns:
            Dictionary with categorized files:
            {
                "cds_files": [
                    {
                        "path": "src/view.cds",
                        "type": "blob",
                        "size": 1234,
                        "sha": "abc123",
                        "content": "..." (if include_content=True)
                    },
                    ...
                ],
                "behavior_files": [...],
                "service_files": [...],
                "metadata_files": [...],
                "abap_files": [...],
                "documentation": [...],
            }
            
        Example:
            >>> async with GitHubClient(token="...") as client:
            ...     fetcher = FileContentFetcher(client)
            ...     rap_files = await fetcher.fetch_rap_files(
            ...         "https://github.com/SAP-samples/abap-platform-rap-workshops"
            ...     )
            ...     print(f"Found {len(rap_files['cds_files'])} CDS files")
        """
        logger.info(
            "fetching_rap_files",
            repo_url=repo_url,
            branch=branch,
            include_content=include_content,
        )
        
        # Step 1: Fetch repository tree
        try:
            all_files = await self.github_client.fetch_repository_tree(
                repo_url=repo_url,
                branch=branch,
                recursive=True,
            )
        except Exception as e:
            logger.error(
                "failed_to_fetch_repository_tree",
                repo_url=repo_url,
                branch=branch,
                error=str(e),
            )
            raise
        
        logger.info(
            "repository_tree_fetched",
            total_files=len(all_files),
        )
        
        # Step 2: Filter files by RAP extensions
        rap_files = self.filter_by_extension(
            all_files,
            list(self.RAP_EXTENSIONS),
        )
        
        logger.info(
            "rap_files_filtered",
            rap_file_count=len(rap_files),
            total_files=len(all_files),
        )
        
        # Step 3: Categorize files by type
        categorized_files = self._categorize_files(rap_files)
        
        # Log category statistics
        for category, files in categorized_files.items():
            logger.info(
                "file_category_count",
                category=category,
                count=len(files),
            )
        
        # Step 4: Fetch file content if requested
        if include_content:
            await self._fetch_content_for_categories(
                categorized_files,
                repo_url,
                branch,
            )
        
        return categorized_files
    
    def _categorize_files(self, files: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Categorize files into RAP-specific categories.
        
        Args:
            files: List of file objects
            
        Returns:
            Dictionary with categorized files
        """
        categorized = {category: [] for category in self.FILE_CATEGORIES.keys()}
        
        for file_obj in files:
            file_path = file_obj.get("path", "").lower()
            
            # Determine category based on extension
            for category, extensions in self.FILE_CATEGORIES.items():
                if any(file_path.endswith(ext) for ext in extensions):
                    categorized[category].append(file_obj)
                    break
        
        return categorized
    
    async def _fetch_content_for_categories(
        self,
        categorized_files: Dict[str, List[Dict]],
        repo_url: str,
        branch: str,
    ) -> None:
        """
        Fetch content for all categorized files in batches.
        
        This method modifies the categorized_files dictionary in place,
        adding a "content" field to each file object.
        
        Args:
            categorized_files: Dictionary of categorized files
            repo_url: GitHub repository URL
            branch: Branch name
        """
        # Collect all file paths
        all_file_paths = []
        for files in categorized_files.values():
            all_file_paths.extend([f["path"] for f in files])
        
        if not all_file_paths:
            logger.info("no_files_to_fetch_content")
            return
        
        logger.info(
            "fetching_content_for_files",
            file_count=len(all_file_paths),
        )
        
        # Fetch all file contents in batches
        try:
            file_contents = await self.github_client.fetch_multiple_files(
                repo_url=repo_url,
                file_paths=all_file_paths,
                branch=branch,
                max_concurrent=self.max_concurrent,
            )
        except Exception as e:
            logger.error(
                "failed_to_fetch_file_contents",
                error=str(e),
            )
            # Continue without content rather than failing completely
            return
        
        # Add content to file objects
        for category, files in categorized_files.items():
            for file_obj in files:
                file_path = file_obj["path"]
                if file_path in file_contents:
                    file_obj["content"] = file_contents[file_path]
        
        logger.info(
            "file_contents_fetched",
            requested=len(all_file_paths),
            successful=len(file_contents),
        )
