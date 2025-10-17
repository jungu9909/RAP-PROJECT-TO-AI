"""
MCP Tool: analyze_official_guide

This tool analyzes official SAP RAP guide repositories to extract standard patterns
and best practices. It fetches repository content from GitHub, analyzes CDS views,
behavior definitions, and UI annotations, then returns structured pattern information.
"""

from typing import Optional
import structlog
from pydantic import BaseModel, Field, field_validator

logger = structlog.get_logger(__name__)


class AnalyzeOfficialGuideInput(BaseModel):
    """Input parameters for analyze_official_guide tool."""
    
    repository_url: str = Field(
        ...,
        description="GitHub repository URL of the official SAP RAP guide",
        examples=[
            "https://github.com/SAP-samples/abap-platform-rap-workshops",
            "SAP-samples/abap-platform-rap-workshops"
        ]
    )
    
    branch: str = Field(
        default="main",
        description="Branch name to analyze (default: main)"
    )
    
    @field_validator("repository_url")
    @classmethod
    def validate_repository_url(cls, v: str) -> str:
        """Validate that repository_url is not empty and has valid format."""
        if not v or not v.strip():
            raise ValueError("repository_url cannot be empty")
        
        v = v.strip()
        
        # Basic validation - should contain github.com or be in owner/repo format
        if "github.com" not in v and "/" not in v:
            raise ValueError(
                "repository_url must be a valid GitHub URL or in 'owner/repo' format"
            )
        
        return v
    
    @field_validator("branch")
    @classmethod
    def validate_branch(cls, v: str) -> str:
        """Validate that branch name is not empty."""
        if not v or not v.strip():
            raise ValueError("branch cannot be empty")
        return v.strip()


class AnalyzeOfficialGuideOutput(BaseModel):
    """Output structure for analyze_official_guide tool."""
    
    status: str = Field(
        description="Status of the analysis: 'success' or 'error'"
    )
    
    repository_url: str = Field(
        description="The analyzed repository URL"
    )
    
    branch: str = Field(
        description="The analyzed branch"
    )
    
    patterns: dict = Field(
        default_factory=dict,
        description="Extracted patterns categorized by type"
    )
    
    summary: dict = Field(
        default_factory=dict,
        description="Summary statistics of the analysis"
    )
    
    error: Optional[str] = Field(
        default=None,
        description="Error message if analysis failed"
    )


async def analyze_official_guide(
    repository_url: str,
    branch: str = "main"
) -> dict:
    """
    Analyze official SAP RAP guide repository to extract standard patterns.
    
    This tool fetches content from a GitHub repository containing official SAP RAP
    examples and documentation, analyzes the code to extract patterns, and returns
    structured information about CDS views, behavior definitions, UI annotations,
    and other RAP artifacts.
    
    Args:
        repository_url: GitHub repository URL (e.g., "SAP-samples/abap-platform-rap-workshops")
        branch: Branch name to analyze (default: "main")
    
    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - repository_url: The analyzed repository
            - branch: The analyzed branch
            - patterns: Categorized patterns (cds_views, behavior_definitions, ui_annotations)
            - summary: Analysis summary with statistics
            - error: Error message if failed (optional)
    
    Example:
        >>> result = await analyze_official_guide(
        ...     repository_url="SAP-samples/abap-platform-rap-workshops",
        ...     branch="main"
        ... )
        >>> print(f"Found {result['summary']['total_files']} files")
    """
    logger.info(
        "analyze_official_guide_started",
        repository_url=repository_url,
        branch=branch
    )
    
    try:
        # Validate input parameters
        input_params = AnalyzeOfficialGuideInput(
            repository_url=repository_url,
            branch=branch
        )
        
        logger.debug(
            "input_parameters_validated",
            repository_url=input_params.repository_url,
            branch=input_params.branch
        )
        
        # Import dependencies here to avoid circular imports
        from ..config import get_config
        from ..github.client import GitHubClient
        from ..github.fetcher import FileContentFetcher
        from ..analyzers.cds_analyzer import CDSViewAnalyzer
        from ..analyzers.behavior_analyzer import BehaviorDefinitionAnalyzer
        from ..analyzers.ui_analyzer import UIAnnotationAnalyzer
        
        # Load configuration
        config = get_config()
        
        # Initialize GitHub client
        async with GitHubClient(
            token=config.github_token,
            base_url=config.github_api_base_url,
            timeout=config.github_api_timeout,
            max_retries=config.github_max_retries
        ) as github_client:
            
            # Initialize file fetcher
            fetcher = FileContentFetcher(
                github_client=github_client,
                max_file_size=config.max_file_size
            )
            
            logger.info("fetching_rap_files", repository_url=input_params.repository_url)
            
            # Fetch RAP files from repository
            rap_files = await fetcher.fetch_rap_files(
                repo_url=input_params.repository_url,
                branch=input_params.branch,
                include_content=True
            )
            
            logger.info(
                "rap_files_fetched",
                cds_count=len(rap_files.get("cds_files", [])),
                behavior_count=len(rap_files.get("behavior_files", [])),
                service_count=len(rap_files.get("service_files", [])),
                metadata_count=len(rap_files.get("metadata_files", []))
            )
            
            # Initialize analyzers
            cds_analyzer = CDSViewAnalyzer()
            behavior_analyzer = BehaviorDefinitionAnalyzer()
            ui_analyzer = UIAnnotationAnalyzer()
            
            # Analyze CDS views
            cds_patterns = []
            for cds_file in rap_files.get("cds_files", []):
                if "content" in cds_file:
                    try:
                        analysis = cds_analyzer.analyze(
                            file_content=cds_file["content"],
                            file_path=cds_file["path"]
                        )
                        cds_patterns.append(analysis)
                    except Exception as e:
                        logger.warning(
                            "cds_analysis_failed",
                            file_path=cds_file["path"],
                            error=str(e)
                        )
            
            # Analyze behavior definitions
            behavior_patterns = []
            for behavior_file in rap_files.get("behavior_files", []):
                if "content" in behavior_file:
                    try:
                        analysis = behavior_analyzer.analyze(
                            file_content=behavior_file["content"],
                            file_path=behavior_file["path"]
                        )
                        behavior_patterns.append(analysis)
                    except Exception as e:
                        logger.warning(
                            "behavior_analysis_failed",
                            file_path=behavior_file["path"],
                            error=str(e)
                        )
            
            # Analyze UI annotations (from CDS files with UI annotations)
            ui_patterns = []
            for cds_file in rap_files.get("cds_files", []):
                if "content" in cds_file and "@UI" in cds_file["content"]:
                    try:
                        analysis = ui_analyzer.analyze(
                            file_content=cds_file["content"],
                            file_path=cds_file["path"]
                        )
                        # Only include if UI annotations were found
                        if (analysis.get("ui_line_items") or 
                            analysis.get("ui_field_groups") or 
                            analysis.get("ui_facets") or 
                            analysis.get("ui_header_info")):
                            ui_patterns.append(analysis)
                    except Exception as e:
                        logger.warning(
                            "ui_analysis_failed",
                            file_path=cds_file["path"],
                            error=str(e)
                        )
            
            # Build patterns dictionary
            patterns = {
                "cds_views": cds_patterns,
                "behavior_definitions": behavior_patterns,
                "ui_annotations": ui_patterns,
                "service_definitions": [],  # Placeholder for future implementation
                "metadata_extensions": []   # Placeholder for future implementation
            }
            
            # Calculate summary statistics
            total_files = sum(len(files) for files in rap_files.values())
            patterns_found = len(cds_patterns) + len(behavior_patterns) + len(ui_patterns)
            
            # Categorize patterns
            categories = []
            if cds_patterns:
                categories.append("CDS Views")
            if behavior_patterns:
                categories.append("Behavior Definitions")
            if ui_patterns:
                categories.append("UI Annotations")
            
            # Extract view types
            view_types = {}
            for cds in cds_patterns:
                view_type = cds.get("view_type", "unknown")
                view_types[view_type] = view_types.get(view_type, 0) + 1
            
            # Extract behavior types
            behavior_types = {}
            for behavior in behavior_patterns:
                behavior_type = behavior.get("behavior_type", "unknown")
                behavior_types[behavior_type] = behavior_types.get(behavior_type, 0) + 1
            
            # Extract UI patterns
            ui_pattern_types = {}
            for ui in ui_patterns:
                for pattern in ui.get("patterns", []):
                    ui_pattern_types[pattern] = ui_pattern_types.get(pattern, 0) + 1
            
            summary = {
                "total_files": total_files,
                "patterns_found": patterns_found,
                "categories": categories,
                "cds_view_count": len(cds_patterns),
                "behavior_definition_count": len(behavior_patterns),
                "ui_annotation_count": len(ui_patterns),
                "view_types": view_types,
                "behavior_types": behavior_types,
                "ui_pattern_types": ui_pattern_types
            }
            
            logger.info(
                "analyze_official_guide_completed",
                repository_url=input_params.repository_url,
                patterns_found=patterns_found,
                total_files=total_files
            )
            
            # Build output
            output = AnalyzeOfficialGuideOutput(
                status="success",
                repository_url=input_params.repository_url,
                branch=input_params.branch,
                patterns=patterns,
                summary=summary
            )
            
            output_dict = output.model_dump()
            
            # Cache the analysis results for later use by generate_standards_guide
            _cache_analysis_results(config, output_dict, "official_patterns")
            
            return output_dict
    
    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "repository_url": repository_url,
            "branch": branch,
            "patterns": {},
            "summary": {},
            "error": f"Validation error: {str(e)}"
        }
    
    except Exception as e:
        # General error
        logger.error(
            "analyze_official_guide_failed",
            repository_url=repository_url,
            branch=branch,
            error=str(e),
            error_type=type(e).__name__
        )
        
        return {
            "status": "error",
            "repository_url": repository_url,
            "branch": branch,
            "patterns": {},
            "summary": {},
            "error": f"Analysis failed: {str(e)}"
        }


def _cache_analysis_results(config, analysis_results: dict, analysis_type: str) -> None:
    """
    Cache analysis results for later retrieval by generate_standards_guide.
    
    Args:
        config: Configuration object
        analysis_results: Analysis results to cache
        analysis_type: Type of analysis ('official_patterns', 'custom_patterns', 'fiori_patterns')
    """
    import json
    from ..github.cache import CacheManager
    
    try:
        cache_manager = CacheManager(
            cache_dir=config.cache_dir,
            default_ttl=config.cache_ttl
        )
        
        # Generate cache key for analysis results
        cache_key = cache_manager.generate_cache_key(
            repo_url=f"analysis_results:{analysis_type}",
            file_path=""
        )
        
        # Serialize analysis results to JSON
        content = json.dumps(analysis_results, ensure_ascii=False, indent=2)
        
        # Cache the results
        cache_manager.set_cached_content(cache_key, content)
        
        logger.info(
            "analysis_results_cached",
            analysis_type=analysis_type,
            cache_key=cache_key
        )
    except Exception as e:
        logger.warning(
            "failed_to_cache_analysis_results",
            analysis_type=analysis_type,
            error=str(e)
        )
