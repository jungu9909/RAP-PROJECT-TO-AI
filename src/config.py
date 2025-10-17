"""
Configuration management for SAP RAP Pattern Analyzer MCP Server.

This module provides configuration loading, validation, and management
using Pydantic models and environment variables.
"""

from typing import Optional
from pathlib import Path
from pydantic import BaseModel, Field, field_validator, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict
import structlog

logger = structlog.get_logger(__name__)


class ServerConfig(BaseSettings):
    """
    Main configuration model for the SAP RAP Pattern Analyzer server.
    
    Configuration can be loaded from:
    - Environment variables
    - .env file
    - Default values
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # GitHub Configuration
    github_token: Optional[str] = Field(
        default=None,
        description="GitHub personal access token for API authentication"
    )
    
    # Cache Configuration
    cache_enabled: bool = Field(
        default=True,
        description="Enable or disable caching of GitHub API responses"
    )
    
    cache_ttl: int = Field(
        default=3600,
        ge=0,
        description="Cache time-to-live in seconds (default: 1 hour)"
    )
    
    cache_dir: str = Field(
        default=".cache",
        description="Directory for storing cached content"
    )
    
    # File Processing Configuration
    max_file_size: int = Field(
        default=1024 * 1024,  # 1MB
        ge=1024,
        description="Maximum file size to process in bytes"
    )
    
    # Analysis Configuration
    analysis_depth: str = Field(
        default="full",
        description="Analysis depth: 'full' or 'basic'"
    )
    
    # Output Configuration
    output_format: str = Field(
        default="markdown",
        description="Default output format: 'markdown' or 'json'"
    )
    
    # Logging Configuration
    log_level: str = Field(
        default="INFO",
        description="Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL"
    )
    
    # GitHub API Configuration
    github_api_base_url: str = Field(
        default="https://api.github.com",
        description="GitHub API base URL"
    )
    
    github_api_timeout: int = Field(
        default=30,
        ge=1,
        description="GitHub API request timeout in seconds"
    )
    
    github_max_retries: int = Field(
        default=3,
        ge=0,
        description="Maximum number of retries for GitHub API requests"
    )
    
    @field_validator("analysis_depth")
    @classmethod
    def validate_analysis_depth(cls, v: str) -> str:
        """Validate that analysis_depth is either 'full' or 'basic'."""
        allowed_values = ["full", "basic"]
        if v.lower() not in allowed_values:
            raise ValueError(
                f"analysis_depth must be one of {allowed_values}, got '{v}'"
            )
        return v.lower()
    
    @field_validator("output_format")
    @classmethod
    def validate_output_format(cls, v: str) -> str:
        """Validate that output_format is either 'markdown' or 'json'."""
        allowed_values = ["markdown", "json"]
        if v.lower() not in allowed_values:
            raise ValueError(
                f"output_format must be one of {allowed_values}, got '{v}'"
            )
        return v.lower()
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate that log_level is a valid logging level."""
        allowed_values = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed_values:
            raise ValueError(
                f"log_level must be one of {allowed_values}, got '{v}'"
            )
        return v.upper()
    
    @field_validator("cache_dir")
    @classmethod
    def validate_cache_dir(cls, v: str) -> str:
        """Ensure cache directory path is valid."""
        if not v or v.strip() == "":
            raise ValueError("cache_dir cannot be empty")
        return v.strip()
    
    def get_cache_path(self) -> Path:
        """Get the cache directory as a Path object."""
        return Path(self.cache_dir)
    
    def ensure_cache_dir(self) -> None:
        """Create cache directory if it doesn't exist."""
        if self.cache_enabled:
            cache_path = self.get_cache_path()
            cache_path.mkdir(parents=True, exist_ok=True)
            logger.info("cache_directory_ensured", path=str(cache_path))
    
    def validate_config(self) -> dict[str, str]:
        """
        Validate the configuration and return any warnings or suggestions.
        
        Returns:
            Dictionary with validation messages and suggestions
        """
        messages = {}
        
        # Check GitHub token
        if not self.github_token:
            messages["github_token"] = (
                "No GitHub token configured. API rate limits will be restricted. "
                "Set GITHUB_TOKEN environment variable for higher limits."
            )
        
        # Check cache settings
        if self.cache_enabled and self.cache_ttl == 0:
            messages["cache_ttl"] = (
                "Cache is enabled but TTL is 0. Consider setting a positive TTL value."
            )
        
        # Check file size limits
        if self.max_file_size < 1024:
            messages["max_file_size"] = (
                "max_file_size is very small (< 1KB). This may cause issues with file processing."
            )
        
        return messages


def load_config(env_file: Optional[str] = None) -> ServerConfig:
    """
    Load configuration from environment variables and .env file.
    
    Args:
        env_file: Optional path to .env file. If None, uses default ".env"
    
    Returns:
        ServerConfig instance with loaded configuration
    
    Raises:
        ValidationError: If configuration validation fails
    """
    try:
        if env_file:
            config = ServerConfig(_env_file=env_file)
        else:
            config = ServerConfig()
        
        logger.info("configuration_loaded", 
                   cache_enabled=config.cache_enabled,
                   analysis_depth=config.analysis_depth,
                   output_format=config.output_format,
                   log_level=config.log_level)
        
        # Validate and log any warnings
        validation_messages = config.validate_config()
        for key, message in validation_messages.items():
            logger.warning("configuration_warning", field=key, message=message)
        
        # Ensure cache directory exists if caching is enabled
        config.ensure_cache_dir()
        
        return config
    
    except ValidationError as e:
        logger.error("configuration_validation_failed", errors=e.errors())
        raise
    except Exception as e:
        logger.error("configuration_load_failed", error=str(e))
        raise


def get_default_config() -> ServerConfig:
    """
    Get a configuration instance with default values.
    Useful for testing or when no environment configuration is available.
    
    Returns:
        ServerConfig instance with default values
    """
    return ServerConfig()


# Global configuration instance (lazy loaded)
_config: Optional[ServerConfig] = None


def get_config() -> ServerConfig:
    """
    Get the global configuration instance.
    Loads configuration on first access.
    
    Returns:
        Global ServerConfig instance
    """
    global _config
    if _config is None:
        _config = load_config()
    return _config


def reload_config(env_file: Optional[str] = None) -> ServerConfig:
    """
    Reload the global configuration.
    Useful when configuration changes need to be applied without server restart.
    
    Args:
        env_file: Optional path to .env file
    
    Returns:
        Reloaded ServerConfig instance
    """
    global _config
    _config = load_config(env_file)
    logger.info("configuration_reloaded")
    return _config
