"""
Simple verification script for the configuration management system.
This script tests the basic functionality of the config module.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from config import (
    ServerConfig,
    load_config,
    get_default_config,
    get_config,
    reload_config
)
from pydantic import ValidationError


def test_default_config():
    """Test loading default configuration."""
    print("Testing default configuration...")
    config = get_default_config()
    
    assert config.cache_enabled == True
    assert config.cache_ttl == 3600
    assert config.analysis_depth == "full"
    assert config.output_format == "markdown"
    assert config.log_level == "INFO"
    assert config.max_file_size == 1024 * 1024
    
    print("✓ Default configuration loaded successfully")
    print(f"  - Cache enabled: {config.cache_enabled}")
    print(f"  - Cache TTL: {config.cache_ttl}s")
    print(f"  - Analysis depth: {config.analysis_depth}")
    print(f"  - Output format: {config.output_format}")
    print(f"  - Log level: {config.log_level}")
    print()


def test_validation():
    """Test configuration validation."""
    print("Testing configuration validation...")
    
    # Test invalid analysis_depth
    try:
        ServerConfig(analysis_depth="invalid")
        print("✗ Should have raised ValidationError for invalid analysis_depth")
        sys.exit(1)
    except ValidationError as e:
        print("✓ Correctly rejected invalid analysis_depth")
    
    # Test invalid output_format
    try:
        ServerConfig(output_format="invalid")
        print("✗ Should have raised ValidationError for invalid output_format")
        sys.exit(1)
    except ValidationError as e:
        print("✓ Correctly rejected invalid output_format")
    
    # Test invalid log_level
    try:
        ServerConfig(log_level="invalid")
        print("✗ Should have raised ValidationError for invalid log_level")
        sys.exit(1)
    except ValidationError as e:
        print("✓ Correctly rejected invalid log_level")
    
    # Test valid values
    config = ServerConfig(
        analysis_depth="basic",
        output_format="json",
        log_level="debug"
    )
    assert config.analysis_depth == "basic"
    assert config.output_format == "json"
    assert config.log_level == "DEBUG"
    print("✓ Validation working correctly")
    print()


def test_config_warnings():
    """Test configuration validation warnings."""
    print("Testing configuration warnings...")
    
    config = ServerConfig(github_token=None)
    warnings = config.validate_config()
    
    assert "github_token" in warnings
    print("✓ Warning generated for missing GitHub token")
    print(f"  - Warning: {warnings['github_token']}")
    print()


def test_cache_path():
    """Test cache path functionality."""
    print("Testing cache path functionality...")
    
    config = ServerConfig(cache_dir=".test_cache")
    cache_path = config.get_cache_path()
    
    assert isinstance(cache_path, Path)
    assert str(cache_path) == ".test_cache"
    print("✓ Cache path functionality working")
    print(f"  - Cache path: {cache_path}")
    print()


def test_field_constraints():
    """Test field constraints."""
    print("Testing field constraints...")
    
    # Test cache_ttl >= 0
    try:
        ServerConfig(cache_ttl=-1)
        print("✗ Should have raised ValidationError for negative cache_ttl")
        sys.exit(1)
    except ValidationError:
        print("✓ Correctly rejected negative cache_ttl")
    
    # Test max_file_size >= 1024
    try:
        ServerConfig(max_file_size=500)
        print("✗ Should have raised ValidationError for small max_file_size")
        sys.exit(1)
    except ValidationError:
        print("✓ Correctly rejected small max_file_size")
    
    # Test github_api_timeout >= 1
    try:
        ServerConfig(github_api_timeout=0)
        print("✗ Should have raised ValidationError for zero timeout")
        sys.exit(1)
    except ValidationError:
        print("✓ Correctly rejected zero timeout")
    
    print()


def main():
    """Run all verification tests."""
    print("=" * 60)
    print("Configuration Management System Verification")
    print("=" * 60)
    print()
    
    try:
        test_default_config()
        test_validation()
        test_config_warnings()
        test_cache_path()
        test_field_constraints()
        
        print("=" * 60)
        print("All verification tests passed! ✓")
        print("=" * 60)
        return 0
    
    except Exception as e:
        print()
        print("=" * 60)
        print(f"Verification failed: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
