"""
MCP Tool: analyze_custom_project

This tool analyzes custom SAP RAP projects to extract patterns, detect naming
conventions, and optionally compare them with official SAP patterns to identify
deviations and generate recommendations for improvement.
"""

from typing import Optional
import structlog
from pydantic import BaseModel, Field, field_validator

logger = structlog.get_logger(__name__)


class AnalyzeCustomProjectInput(BaseModel):
    """Input parameters for analyze_custom_project tool."""
    
    repository_url: str = Field(
        ...,
        description="GitHub repository URL of the custom SAP RAP project",
        examples=[
            "https://github.com/myorg/my-rap-project",
            "myorg/my-rap-project"
        ]
    )
    
    branch: str = Field(
        default="main",
        description="Branch name to analyze (default: main)"
    )
    
    compare_with_official: bool = Field(
        default=True,
        description="Whether to compare patterns with official SAP standards (default: True)"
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


class AnalyzeCustomProjectOutput(BaseModel):
    """Output structure for analyze_custom_project tool."""
    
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
    
    naming_conventions: dict = Field(
        default_factory=dict,
        description="Detected naming conventions and consistency analysis"
    )
    
    deviations: list = Field(
        default_factory=list,
        description="Deviations from official SAP patterns (if compare_with_official=True)"
    )
    
    recommendations: list = Field(
        default_factory=list,
        description="Recommendations for improvement"
    )
    
    summary: dict = Field(
        default_factory=dict,
        description="Summary statistics of the analysis"
    )
    
    error: Optional[str] = Field(
        default=None,
        description="Error message if analysis failed"
    )


async def analyze_custom_project(
    repository_url: str,
    branch: str = "main",
    compare_with_official: bool = True
) -> dict:
    """
    Analyze custom SAP RAP project to extract patterns and detect naming conventions.
    
    This tool fetches content from a GitHub repository containing a custom SAP RAP
    project, analyzes the code to extract patterns, detects naming conventions,
    and optionally compares them with official SAP standards to identify deviations
    and generate improvement recommendations.
    
    Args:
        repository_url: GitHub repository URL (e.g., "myorg/my-rap-project")
        branch: Branch name to analyze (default: "main")
        compare_with_official: Whether to compare with official SAP patterns (default: True)
    
    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - repository_url: The analyzed repository
            - branch: The analyzed branch
            - patterns: Categorized patterns (cds_views, behavior_definitions, ui_annotations)
            - naming_conventions: Detected naming conventions and consistency scores
            - deviations: List of deviations from official patterns (if compare_with_official=True)
            - recommendations: List of improvement recommendations
            - summary: Analysis summary with statistics
            - error: Error message if failed (optional)
    
    Example:
        >>> result = await analyze_custom_project(
        ...     repository_url="myorg/my-rap-project",
        ...     branch="main",
        ...     compare_with_official=True
        ... )
        >>> print(f"Consistency score: {result['naming_conventions']['consistency_score']}")
    """
    logger.info(
        "analyze_custom_project_started",
        repository_url=repository_url,
        branch=branch,
        compare_with_official=compare_with_official
    )
    
    try:
        # Validate input parameters
        input_params = AnalyzeCustomProjectInput(
            repository_url=repository_url,
            branch=branch,
            compare_with_official=compare_with_official
        )
        
        logger.debug(
            "input_parameters_validated",
            repository_url=input_params.repository_url,
            branch=input_params.branch,
            compare_with_official=input_params.compare_with_official
        )
        
        # Import dependencies here to avoid circular imports
        from ..config import get_config
        from ..github.client import GitHubClient
        from ..github.fetcher import FileContentFetcher
        from ..analyzers.cds_analyzer import CDSViewAnalyzer
        from ..analyzers.behavior_analyzer import BehaviorDefinitionAnalyzer
        from ..analyzers.ui_analyzer import UIAnnotationAnalyzer
        from ..analyzers.naming_detector import NamingConventionDetector
        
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
            naming_detector = NamingConventionDetector()
            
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
            
            # Detect naming conventions
            logger.info("detecting_naming_conventions")
            
            # Combine all analyzed files for naming convention detection
            all_analyzed_files = cds_patterns + behavior_patterns
            
            naming_conventions = naming_detector.detect_patterns(all_analyzed_files)
            
            logger.info(
                "naming_conventions_detected",
                consistency_score=naming_conventions.get("consistency_score", 0.0),
                entity_prefix=naming_conventions.get("entity_prefix", "unknown"),
                field_naming=naming_conventions.get("field_naming", "unknown")
            )
            
            # Compare with official patterns if requested
            deviations = []
            if input_params.compare_with_official:
                logger.info("comparing_with_official_patterns")
                deviations = _compare_with_official_patterns(
                    patterns,
                    naming_conventions
                )
                logger.info(
                    "comparison_completed",
                    deviation_count=len(deviations)
                )
            
            # Generate recommendations
            recommendations = naming_conventions.get("recommendations", [])
            
            # Add deviation-based recommendations
            if deviations:
                recommendations.extend(_generate_deviation_recommendations(deviations))
            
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
            
            summary = {
                "total_files": total_files,
                "patterns_found": patterns_found,
                "categories": categories,
                "cds_view_count": len(cds_patterns),
                "behavior_definition_count": len(behavior_patterns),
                "ui_annotation_count": len(ui_patterns),
                "view_types": view_types,
                "behavior_types": behavior_types,
                "naming_consistency_score": naming_conventions.get("consistency_score", 0.0),
                "deviation_count": len(deviations)
            }
            
            logger.info(
                "analyze_custom_project_completed",
                repository_url=input_params.repository_url,
                patterns_found=patterns_found,
                total_files=total_files,
                consistency_score=naming_conventions.get("consistency_score", 0.0)
            )
            
            # Build output
            output = AnalyzeCustomProjectOutput(
                status="success",
                repository_url=input_params.repository_url,
                branch=input_params.branch,
                patterns=patterns,
                naming_conventions=naming_conventions,
                deviations=deviations,
                recommendations=recommendations,
                summary=summary
            )
            
            output_dict = output.model_dump()
            
            # Cache the analysis results for later use by generate_standards_guide
            _cache_analysis_results(config, output_dict, "custom_patterns")
            
            return output_dict
    
    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "repository_url": repository_url,
            "branch": branch,
            "patterns": {},
            "naming_conventions": {},
            "deviations": [],
            "recommendations": [],
            "summary": {},
            "error": f"Validation error: {str(e)}"
        }
    
    except Exception as e:
        # General error
        logger.error(
            "analyze_custom_project_failed",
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
            "naming_conventions": {},
            "deviations": [],
            "recommendations": [],
            "summary": {},
            "error": f"Analysis failed: {str(e)}"
        }


def _compare_with_official_patterns(
    patterns: dict,
    naming_conventions: dict
) -> list:
    """
    Compare custom project patterns with official SAP standards.
    
    Args:
        patterns: Extracted patterns from custom project
        naming_conventions: Detected naming conventions
    
    Returns:
        List of deviation dictionaries
    """
    deviations = []
    
    # Check entity naming deviations
    entity_prefix = naming_conventions.get("entity_prefix", "unknown")
    
    if entity_prefix not in ["sap_interface", "sap_consumption", "custom_z_interface", "custom_z_consumption"]:
        deviations.append({
            "category": "naming_convention",
            "severity": "medium",
            "description": f"Entity prefix pattern '{entity_prefix}' does not follow SAP standard conventions",
            "recommendation": "Use I_* for interface views, C_* for consumption views, or Z-prefixed variants (ZI_*, ZC_*) for custom objects",
            "affected_count": naming_conventions.get("entity_patterns", {}).get("total_entities", 0)
        })
    
    # Check view naming consistency
    view_naming = naming_conventions.get("view_naming_details", {})
    view_convention = view_naming.get("convention", "unknown")
    
    if view_convention in ["custom", "mixed"]:
        deviations.append({
            "category": "naming_convention",
            "severity": "medium",
            "description": f"View naming convention '{view_convention}' is inconsistent with SAP standards",
            "recommendation": "Align view names with view types: I_* for interface/basic views, C_* for consumption views",
            "affected_count": view_naming.get("total_views", 0)
        })
    
    # Check field naming deviations
    field_naming = naming_conventions.get("field_naming", "unknown")
    
    if field_naming not in ["PascalCase"]:
        deviations.append({
            "category": "naming_convention",
            "severity": "low",
            "description": f"Field naming pattern '{field_naming}' differs from SAP standard PascalCase",
            "recommendation": "Use PascalCase for CDS field names (e.g., TravelID, CustomerName)",
            "affected_count": naming_conventions.get("field_patterns", {}).get("total_fields", 0)
        })
    
    # Check for missing behavior definitions
    cds_count = len(patterns.get("cds_views", []))
    behavior_count = len(patterns.get("behavior_definitions", []))
    
    if cds_count > 0 and behavior_count == 0:
        deviations.append({
            "category": "architecture",
            "severity": "high",
            "description": "No behavior definitions found despite having CDS views",
            "recommendation": "Implement behavior definitions for transactional scenarios using managed or unmanaged approach",
            "affected_count": cds_count
        })
    
    # Check for UI annotations
    ui_count = len(patterns.get("ui_annotations", []))
    
    if cds_count > 0 and ui_count == 0:
        deviations.append({
            "category": "ui_annotations",
            "severity": "medium",
            "description": "No UI annotations found in CDS views",
            "recommendation": "Add @UI annotations for Fiori Elements integration (e.g., @UI.lineItem, @UI.fieldGroup)",
            "affected_count": cds_count
        })
    
    return deviations


def _generate_deviation_recommendations(deviations: list) -> list:
    """
    Generate additional recommendations based on deviations.
    
    Args:
        deviations: List of deviation dictionaries
    
    Returns:
        List of recommendation strings
    """
    recommendations = []
    
    # Count deviations by severity
    high_severity = sum(1 for d in deviations if d.get("severity") == "high")
    medium_severity = sum(1 for d in deviations if d.get("severity") == "medium")
    
    if high_severity > 0:
        recommendations.append(
            f"Found {high_severity} high-severity deviation(s). Address these first to align with SAP RAP best practices."
        )
    
    if medium_severity > 2:
        recommendations.append(
            f"Found {medium_severity} medium-severity deviations. Consider refactoring to improve consistency with SAP standards."
        )
    
    # Category-specific recommendations
    categories = {d.get("category") for d in deviations}
    
    if "naming_convention" in categories:
        recommendations.append(
            "Review and standardize naming conventions across the project. "
            "Refer to SAP RAP naming guidelines for best practices."
        )
    
    if "architecture" in categories:
        recommendations.append(
            "Review architectural patterns. Ensure proper use of behavior definitions, "
            "service definitions, and projection views."
        )
    
    return recommendations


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
