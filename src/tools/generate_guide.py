"""
MCP Tool: generate_standards_guide

This tool generates a comprehensive SAP RAP standards guide by combining
analysis results from official SAP patterns, custom projects, and Fiori patterns.
It can output the guide in markdown or JSON format.
"""

from typing import Optional
import structlog
from pydantic import BaseModel, Field, field_validator

logger = structlog.get_logger(__name__)


class GenerateStandardsGuideInput(BaseModel):
    """Input parameters for generate_standards_guide tool."""
    
    include_official: bool = Field(
        default=True,
        description="Include official SAP RAP patterns in the guide (default: True)"
    )
    
    include_custom: bool = Field(
        default=True,
        description="Include custom project patterns in the guide (default: True)"
    )
    
    include_fiori: bool = Field(
        default=True,
        description="Include Fiori UI patterns in the guide (default: True)"
    )
    
    output_format: str = Field(
        default="markdown",
        description="Output format: 'markdown' or 'json' (default: markdown)"
    )
    
    @field_validator("output_format")
    @classmethod
    def validate_output_format(cls, v: str) -> str:
        """Validate that output_format is either 'markdown' or 'json'."""
        v = v.strip().lower()
        if v not in ["markdown", "json"]:
            raise ValueError("output_format must be either 'markdown' or 'json'")
        return v


class GenerateStandardsGuideOutput(BaseModel):
    """Output structure for generate_standards_guide tool."""
    
    status: str = Field(
        description="Status of the guide generation: 'success' or 'error'"
    )
    
    guide_content: str = Field(
        description="Generated standards guide content in the specified format"
    )
    
    sections: list = Field(
        default_factory=list,
        description="List of sections included in the guide"
    )
    
    sources_used: dict = Field(
        default_factory=dict,
        description="Information about which pattern sources were used"
    )
    
    error: Optional[str] = Field(
        default=None,
        description="Error message if guide generation failed"
    )


async def generate_standards_guide(
    include_official: bool = True,
    include_custom: bool = True,
    include_fiori: bool = True,
    output_format: str = "markdown"
) -> dict:
    """
    Generate a comprehensive SAP RAP standards guide.
    
    This tool compiles a standards guide by combining analysis results from
    official SAP RAP patterns, custom project patterns, and Fiori UI patterns.
    It retrieves previously cached analysis results and uses the StandardsGuideCompiler
    to create a unified reference document.
    
    Args:
        include_official: Include official SAP RAP patterns (default: True)
        include_custom: Include custom project patterns (default: True)
        include_fiori: Include Fiori UI patterns (default: True)
        output_format: Output format - 'markdown' or 'json' (default: 'markdown')
    
    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - guide_content: Generated guide in the specified format
            - sections: List of sections included in the guide
            - sources_used: Information about which sources were included
            - error: Error message if failed (optional)
    
    Example:
        >>> result = await generate_standards_guide(
        ...     include_official=True,
        ...     include_custom=True,
        ...     include_fiori=True,
        ...     output_format="markdown"
        ... )
        >>> print(result['guide_content'])
    """
    logger.info(
        "generate_standards_guide_started",
        include_official=include_official,
        include_custom=include_custom,
        include_fiori=include_fiori,
        output_format=output_format
    )
    
    try:
        # Validate input parameters
        input_params = GenerateStandardsGuideInput(
            include_official=include_official,
            include_custom=include_custom,
            include_fiori=include_fiori,
            output_format=output_format
        )
        
        logger.debug(
            "input_parameters_validated",
            include_official=input_params.include_official,
            include_custom=input_params.include_custom,
            include_fiori=input_params.include_fiori,
            output_format=input_params.output_format
        )
        
        # Import dependencies here to avoid circular imports
        from ..config import get_config
        from ..github.cache import CacheManager
        from ..reports.standards_guide import StandardsGuideCompiler
        
        # Load configuration
        config = get_config()
        
        # Initialize cache manager
        cache_manager = CacheManager(
            cache_dir=config.cache_dir,
            default_ttl=config.cache_ttl
        )
        
        # Retrieve cached analysis results
        logger.info("retrieving_cached_analysis_results")
        
        official_patterns = None
        custom_patterns = None
        fiori_patterns = None
        
        sources_used = {
            "official": False,
            "custom": False,
            "fiori": False
        }
        
        # Retrieve official patterns if requested
        if input_params.include_official:
            official_patterns = _retrieve_cached_analysis(
                cache_manager,
                "official_patterns"
            )
            if official_patterns:
                sources_used["official"] = True
                logger.info("official_patterns_retrieved")
            else:
                logger.warning("official_patterns_not_found_in_cache")
        
        # Retrieve custom patterns if requested
        if input_params.include_custom:
            custom_patterns = _retrieve_cached_analysis(
                cache_manager,
                "custom_patterns"
            )
            if custom_patterns:
                sources_used["custom"] = True
                logger.info("custom_patterns_retrieved")
            else:
                logger.warning("custom_patterns_not_found_in_cache")
        
        # Retrieve Fiori patterns if requested
        if input_params.include_fiori:
            fiori_patterns = _retrieve_cached_analysis(
                cache_manager,
                "fiori_patterns"
            )
            if fiori_patterns:
                sources_used["fiori"] = True
                logger.info("fiori_patterns_retrieved")
            else:
                logger.warning("fiori_patterns_not_found_in_cache")
        
        # Check if at least one source is available
        if not any(sources_used.values()):
            logger.warning("no_analysis_results_available")
            return {
                "status": "error",
                "guide_content": "",
                "sections": [],
                "sources_used": sources_used,
                "error": (
                    "No analysis results available. Please run analysis tools first:\n"
                    "- analyze_official_guide for official SAP patterns\n"
                    "- analyze_custom_project for custom project patterns\n"
                    "- analyze_fiori_patterns for Fiori UI patterns"
                )
            }
        
        # Initialize standards guide compiler
        compiler = StandardsGuideCompiler()
        
        logger.info(
            "compiling_standards_guide",
            sources_used=sources_used,
            output_format=input_params.output_format
        )
        
        # Compile the standards guide
        guide_content = compiler.compile_guide(
            official_patterns=official_patterns,
            custom_patterns=custom_patterns,
            fiori_patterns=fiori_patterns,
            output_format=input_params.output_format
        )
        
        # Determine sections included
        sections = _determine_sections(
            official_patterns,
            custom_patterns,
            fiori_patterns
        )
        
        logger.info(
            "generate_standards_guide_completed",
            content_length=len(guide_content),
            sections_count=len(sections),
            sources_used=sources_used
        )
        
        # Build output
        output = GenerateStandardsGuideOutput(
            status="success",
            guide_content=guide_content,
            sections=sections,
            sources_used=sources_used
        )
        
        return output.model_dump()
    
    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "guide_content": "",
            "sections": [],
            "sources_used": {},
            "error": f"Validation error: {str(e)}"
        }
    
    except Exception as e:
        # General error
        logger.error(
            "generate_standards_guide_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        
        return {
            "status": "error",
            "guide_content": "",
            "sections": [],
            "sources_used": {},
            "error": f"Guide generation failed: {str(e)}"
        }


def _retrieve_cached_analysis(
    cache_manager: "CacheManager",
    analysis_type: str
) -> Optional[dict]:
    """
    Retrieve cached analysis results.
    
    Args:
        cache_manager: Cache manager instance
        analysis_type: Type of analysis ('official_patterns', 'custom_patterns', 'fiori_patterns')
    
    Returns:
        Cached analysis results as dictionary, or None if not found
    """
    import json
    
    # Generate cache key for analysis results
    cache_key = cache_manager.generate_cache_key(
        repo_url=f"analysis_results:{analysis_type}",
        file_path=""
    )
    
    # Retrieve cached content
    cached_content = cache_manager.get_cached_content(cache_key)
    
    if cached_content:
        try:
            # Parse JSON content
            analysis_results = json.loads(cached_content)
            return analysis_results
        except json.JSONDecodeError as e:
            logger.warning(
                "failed_to_parse_cached_analysis",
                analysis_type=analysis_type,
                error=str(e)
            )
            return None
    
    return None


def _determine_sections(
    official_patterns: Optional[dict],
    custom_patterns: Optional[dict],
    fiori_patterns: Optional[dict]
) -> list:
    """
    Determine which sections are included in the guide.
    
    Args:
        official_patterns: Official SAP pattern analysis results
        custom_patterns: Custom project pattern analysis results
        fiori_patterns: Fiori showcase pattern analysis results
    
    Returns:
        List of section names included in the guide
    """
    sections = [
        "Executive Summary",
        "Naming Conventions",
        "Pattern Catalog",
        "Best Practices",
        "Anti-Patterns",
        "Implementation Guidelines"
    ]
    
    # Add source-specific sections
    if official_patterns:
        sections.append("Official SAP Patterns")
    
    if custom_patterns:
        sections.append("Custom Project Analysis")
        sections.append("Consistency Score")
    
    if fiori_patterns:
        sections.append("Fiori UI Patterns")
    
    return sections
