"""
MCP Tool: analyze_fiori_patterns

This tool analyzes SAP Fiori Element feature showcase repositories to extract
UI annotation patterns and best practices. It fetches markdown documentation and
code examples from GitHub, analyzes UI annotations, and categorizes them by
feature type (list report, object page, etc.).
"""

from typing import Optional, List
import structlog
from pydantic import BaseModel, Field, field_validator

logger = structlog.get_logger(__name__)


class AnalyzeFioriPatternsInput(BaseModel):
    """Input parameters for analyze_fiori_patterns tool."""
    
    repository_url: str = Field(
        ...,
        description="GitHub repository URL of the SAP Fiori Element feature showcase",
        examples=[
            "https://github.com/SAP-samples/fiori-elements-feature-showcase",
            "SAP-samples/fiori-elements-feature-showcase"
        ]
    )
    
    branch: str = Field(
        default="main",
        description="Branch name to analyze (default: main)"
    )
    
    feature_docs: List[str] = Field(
        default_factory=list,
        description="Optional list of specific feature document paths to analyze"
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


class AnalyzeFioriPatternsOutput(BaseModel):
    """Output structure for analyze_fiori_patterns tool."""
    
    status: str = Field(
        description="Status of the analysis: 'success' or 'error'"
    )
    
    repository_url: str = Field(
        description="The analyzed repository URL"
    )
    
    branch: str = Field(
        description="The analyzed branch"
    )
    
    ui_patterns: dict = Field(
        default_factory=dict,
        description="Extracted UI patterns categorized by feature type"
    )
    
    annotation_reference: dict = Field(
        default_factory=dict,
        description="Reference guide for UI annotations with examples"
    )
    
    summary: dict = Field(
        default_factory=dict,
        description="Summary statistics of the analysis"
    )
    
    error: Optional[str] = Field(
        default=None,
        description="Error message if analysis failed"
    )


async def analyze_fiori_patterns(
    repository_url: str,
    branch: str = "main",
    feature_docs: List[str] = None
) -> dict:
    """
    Analyze SAP Fiori Element feature showcase to extract UI annotation patterns.
    
    This tool fetches content from a GitHub repository containing SAP Fiori Element
    feature showcase examples and documentation, analyzes UI annotations to extract
    patterns, and categorizes them by feature type (list report, object page, etc.).
    
    Args:
        repository_url: GitHub repository URL (e.g., "SAP-samples/fiori-elements-feature-showcase")
        branch: Branch name to analyze (default: "main")
        feature_docs: Optional list of specific feature document paths to analyze
    
    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - repository_url: The analyzed repository
            - branch: The analyzed branch
            - ui_patterns: Categorized UI patterns (list_report, object_page, header_patterns, etc.)
            - annotation_reference: Reference guide for UI annotations
            - summary: Analysis summary with statistics
            - error: Error message if failed (optional)
    
    Example:
        >>> result = await analyze_fiori_patterns(
        ...     repository_url="SAP-samples/fiori-elements-feature-showcase",
        ...     branch="main"
        ... )
        >>> print(f"Found {len(result['ui_patterns']['list_report'])} list report patterns")
    """
    logger.info(
        "analyze_fiori_patterns_started",
        repository_url=repository_url,
        branch=branch,
        feature_docs_count=len(feature_docs) if feature_docs else 0
    )
    
    try:
        # Validate input parameters
        input_params = AnalyzeFioriPatternsInput(
            repository_url=repository_url,
            branch=branch,
            feature_docs=feature_docs or []
        )
        
        logger.debug(
            "input_parameters_validated",
            repository_url=input_params.repository_url,
            branch=input_params.branch,
            feature_docs_count=len(input_params.feature_docs)
        )
        
        # Import dependencies here to avoid circular imports
        from ..config import get_config
        from ..github.client import GitHubClient
        from ..github.fetcher import FileContentFetcher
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
            
            logger.info("fetching_fiori_files", repository_url=input_params.repository_url)
            
            # Fetch RAP files from repository (CDS files with UI annotations and markdown docs)
            rap_files = await fetcher.fetch_rap_files(
                repo_url=input_params.repository_url,
                branch=input_params.branch,
                include_content=True
            )
            
            logger.info(
                "fiori_files_fetched",
                cds_count=len(rap_files.get("cds_files", [])),
                markdown_count=len(rap_files.get("documentation", []))
            )
            
            # Initialize UI analyzer
            ui_analyzer = UIAnnotationAnalyzer()
            
            # Analyze UI annotations from CDS files
            all_ui_patterns = []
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
                            all_ui_patterns.append(analysis)
                    except Exception as e:
                        logger.warning(
                            "ui_analysis_failed",
                            file_path=cds_file["path"],
                            error=str(e)
                        )
            
            logger.info(
                "ui_patterns_analyzed",
                pattern_count=len(all_ui_patterns)
            )
            
            # Categorize patterns by feature type
            ui_patterns = _categorize_ui_patterns(all_ui_patterns)
            
            # Build annotation reference guide
            annotation_reference = _build_annotation_reference(all_ui_patterns)
            
            # Calculate summary statistics
            total_files = sum(len(files) for files in rap_files.values())
            total_patterns = len(all_ui_patterns)
            
            # Count annotation types
            annotation_counts = {
                "line_items": sum(len(p.get("ui_line_items", [])) for p in all_ui_patterns),
                "field_groups": sum(len(p.get("ui_field_groups", [])) for p in all_ui_patterns),
                "facets": sum(len(p.get("ui_facets", [])) for p in all_ui_patterns),
                "header_info": sum(1 for p in all_ui_patterns if p.get("ui_header_info"))
            }
            
            # Extract pattern types
            pattern_types = {}
            for pattern_list in all_ui_patterns:
                for pattern_type in pattern_list.get("patterns", []):
                    pattern_types[pattern_type] = pattern_types.get(pattern_type, 0) + 1
            
            summary = {
                "total_files": total_files,
                "total_patterns": total_patterns,
                "annotation_counts": annotation_counts,
                "pattern_types": pattern_types,
                "feature_categories": {
                    "list_report": len(ui_patterns.get("list_report", [])),
                    "object_page": len(ui_patterns.get("object_page", [])),
                    "header_patterns": len(ui_patterns.get("header_patterns", [])),
                    "content_patterns": len(ui_patterns.get("content_patterns", []))
                }
            }
            
            logger.info(
                "analyze_fiori_patterns_completed",
                repository_url=input_params.repository_url,
                total_patterns=total_patterns,
                total_files=total_files
            )
            
            # Build output
            output = AnalyzeFioriPatternsOutput(
                status="success",
                repository_url=input_params.repository_url,
                branch=input_params.branch,
                ui_patterns=ui_patterns,
                annotation_reference=annotation_reference,
                summary=summary
            )
            
            output_dict = output.model_dump()
            
            # Cache the analysis results for later use by generate_standards_guide
            _cache_analysis_results(config, output_dict, "fiori_patterns")
            
            return output_dict
    
    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "repository_url": repository_url,
            "branch": branch,
            "ui_patterns": {},
            "annotation_reference": {},
            "summary": {},
            "error": f"Validation error: {str(e)}"
        }
    
    except Exception as e:
        # General error
        logger.error(
            "analyze_fiori_patterns_failed",
            repository_url=repository_url,
            branch=branch,
            error=str(e),
            error_type=type(e).__name__
        )
        
        return {
            "status": "error",
            "repository_url": repository_url,
            "branch": branch,
            "ui_patterns": {},
            "annotation_reference": {},
            "summary": {},
            "error": f"Analysis failed: {str(e)}"
        }


def _categorize_ui_patterns(ui_patterns: List[dict]) -> dict:
    """
    Categorize UI patterns by feature type.
    
    Args:
        ui_patterns: List of analyzed UI patterns
    
    Returns:
        Dictionary with categorized patterns
    """
    categorized = {
        "list_report": [],
        "object_page": [],
        "header_patterns": [],
        "content_patterns": []
    }
    
    for pattern in ui_patterns:
        patterns_list = pattern.get("patterns", [])
        
        # Categorize by detected patterns
        if "list_report" in patterns_list or pattern.get("ui_line_items"):
            categorized["list_report"].append({
                "file_path": pattern.get("file_path"),
                "entity_name": pattern.get("entity_name"),
                "line_items": pattern.get("ui_line_items", []),
                "patterns": [p for p in patterns_list if "list" in p]
            })
        
        if "object_page" in patterns_list or pattern.get("ui_field_groups") or pattern.get("ui_facets"):
            categorized["object_page"].append({
                "file_path": pattern.get("file_path"),
                "entity_name": pattern.get("entity_name"),
                "field_groups": pattern.get("ui_field_groups", []),
                "facets": pattern.get("ui_facets", []),
                "patterns": [p for p in patterns_list if "object_page" in p]
            })
        
        if pattern.get("ui_header_info"):
            categorized["header_patterns"].append({
                "file_path": pattern.get("file_path"),
                "entity_name": pattern.get("entity_name"),
                "header_info": pattern.get("ui_header_info"),
                "patterns": [p for p in patterns_list if "header" in p]
            })
        
        # Content patterns include field groups and other content-related annotations
        if pattern.get("ui_field_groups"):
            categorized["content_patterns"].append({
                "file_path": pattern.get("file_path"),
                "entity_name": pattern.get("entity_name"),
                "field_groups": pattern.get("ui_field_groups", []),
                "patterns": [p for p in patterns_list if "content" in p or "field" in p]
            })
    
    return categorized


def _build_annotation_reference(ui_patterns: List[dict]) -> dict:
    """
    Build a reference guide for UI annotations with examples.
    
    Args:
        ui_patterns: List of analyzed UI patterns
    
    Returns:
        Dictionary containing annotation reference guide
    """
    reference = {
        "ui_lineItem": {
            "description": "Defines columns in list reports",
            "properties": ["position", "importance", "label", "type", "criticality"],
            "examples": []
        },
        "ui_fieldGroup": {
            "description": "Defines field groupings in object pages",
            "properties": ["qualifier", "position", "importance", "label", "hidden"],
            "examples": []
        },
        "ui_facet": {
            "description": "Defines sections and subsections in object pages",
            "properties": ["id", "purpose", "type", "label", "position", "targetQualifier", "targetElement"],
            "examples": []
        },
        "ui_headerInfo": {
            "description": "Defines header information in object pages",
            "properties": ["typeName", "typeNamePlural", "title", "description", "imageUrl"],
            "examples": []
        }
    }
    
    # Collect examples for each annotation type
    for pattern in ui_patterns:
        # LineItem examples
        for line_item in pattern.get("ui_line_items", [])[:3]:  # Limit to 3 examples
            if len(reference["ui_lineItem"]["examples"]) < 5:
                reference["ui_lineItem"]["examples"].append({
                    "field": line_item.get("field"),
                    "position": line_item.get("position"),
                    "importance": line_item.get("importance"),
                    "source_file": pattern.get("file_path")
                })
        
        # FieldGroup examples
        for field_group in pattern.get("ui_field_groups", [])[:3]:
            if len(reference["ui_fieldGroup"]["examples"]) < 5:
                reference["ui_fieldGroup"]["examples"].append({
                    "field": field_group.get("field"),
                    "qualifier": field_group.get("qualifier"),
                    "position": field_group.get("position"),
                    "source_file": pattern.get("file_path")
                })
        
        # Facet examples
        for facet in pattern.get("ui_facets", [])[:3]:
            if len(reference["ui_facet"]["examples"]) < 5:
                reference["ui_facet"]["examples"].append({
                    "id": facet.get("id"),
                    "type": facet.get("type"),
                    "purpose": facet.get("purpose"),
                    "source_file": pattern.get("file_path")
                })
        
        # HeaderInfo examples
        if pattern.get("ui_header_info") and len(reference["ui_headerInfo"]["examples"]) < 5:
            header_info = pattern.get("ui_header_info")
            reference["ui_headerInfo"]["examples"].append({
                "typeName": header_info.get("typeName"),
                "title": header_info.get("title"),
                "source_file": pattern.get("file_path")
            })
    
    return reference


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
