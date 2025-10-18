"""
MCP Server Setup Verification Script

This script verifies that the SAP RAP Pattern Analyzer MCP server
is properly configured and all tools are accessible.
"""

import sys
import json
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import load_config
from src.server import initialize_server, register_tools


async def test_server_initialization():
    """Test that the server initializes correctly."""
    print("=" * 70)
    print("TEST 1: Server Initialization")
    print("=" * 70)
    
    try:
        server, config = initialize_server()
        print("✓ Server initialized successfully")
        print(f"  - Server name: sap-rap-pattern-analyzer")
        print(f"  - Log level: {config.log_level}")
        print(f"  - Cache enabled: {config.cache_enabled}")
        print(f"  - Analysis depth: {config.analysis_depth}")
        print(f"  - Output format: {config.output_format}")
        return True, server, config
    except Exception as e:
        print(f"✗ Server initialization failed: {e}")
        return False, None, None


async def test_configuration():
    """Test configuration loading and validation."""
    print("\n" + "=" * 70)
    print("TEST 2: Configuration Loading")
    print("=" * 70)
    
    try:
        config = load_config()
        print("✓ Configuration loaded successfully")
        
        # Check for warnings
        validation_messages = config.validate_config()
        if validation_messages:
            print("\n  Configuration warnings:")
            for key, message in validation_messages.items():
                print(f"    ⚠ {key}: {message}")
        else:
            print("  - No configuration warnings")
        
        # Display key settings
        print(f"\n  Key settings:")
        print(f"    - GitHub token: {'Set' if config.github_token else 'Not set'}")
        print(f"    - Cache directory: {config.cache_dir}")
        print(f"    - Cache TTL: {config.cache_ttl}s")
        print(f"    - Max file size: {config.max_file_size / 1024:.0f}KB")
        print(f"    - GitHub API timeout: {config.github_api_timeout}s")
        print(f"    - Max retries: {config.github_max_retries}")
        
        return True
    except Exception as e:
        print(f"✗ Configuration loading failed: {e}")
        return False


async def test_tool_registration(server):
    """Test that all tools are registered correctly."""
    print("\n" + "=" * 70)
    print("TEST 3: Tool Registration")
    print("=" * 70)
    
    try:
        # Register tools
        register_tools(server)
        print("✓ Tools registered successfully")
        
        # Expected tools
        expected_tools = [
            "analyze_official_guide",
            "analyze_custom_project",
            "analyze_fiori_patterns",
            "generate_standards_guide",
            "generate_table_design",
            "generate_cds_views",
            "generate_behavior_definition",
            "generate_behavior_implementation",
            "generate_service_definition",
            "generate_service_binding",
            "generate_full_rap_program",
            "validate_generated_code"
        ]
        
        print(f"\n  Expected tools ({len(expected_tools)}):")
        for i, tool in enumerate(expected_tools, 1):
            print(f"    {i:2d}. {tool}")
        
        return True
    except Exception as e:
        print(f"✗ Tool registration failed: {e}")
        return False


async def test_mcp_config_file():
    """Test that MCP configuration file is properly created."""
    print("\n" + "=" * 70)
    print("TEST 4: MCP Configuration File")
    print("=" * 70)
    
    config_path = Path(".kiro/settings/mcp.json")
    
    if not config_path.exists():
        print(f"✗ MCP config file not found at: {config_path}")
        return False
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            mcp_config = json.load(f)
        
        print(f"✓ MCP config file found at: {config_path}")
        
        # Verify structure
        if "mcpServers" not in mcp_config:
            print("✗ Missing 'mcpServers' key in config")
            return False
        
        if "sap-rap-analyzer" not in mcp_config["mcpServers"]:
            print("✗ Missing 'sap-rap-analyzer' server in config")
            return False
        
        server_config = mcp_config["mcpServers"]["sap-rap-analyzer"]
        
        print("\n  Server configuration:")
        print(f"    - Command: {server_config.get('command')}")
        print(f"    - Args: {' '.join(server_config.get('args', []))}")
        print(f"    - Working directory: {server_config.get('cwd')}")
        print(f"    - Disabled: {server_config.get('disabled', False)}")
        print(f"    - Auto-approve tools: {len(server_config.get('autoApprove', []))}")
        
        # Verify auto-approve list
        auto_approve = server_config.get('autoApprove', [])
        expected_tools = 12
        
        if len(auto_approve) == expected_tools:
            print(f"    ✓ All {expected_tools} tools in auto-approve list")
        else:
            print(f"    ⚠ Expected {expected_tools} tools, found {len(auto_approve)}")
        
        return True
    except json.JSONDecodeError as e:
        print(f"✗ Invalid JSON in config file: {e}")
        return False
    except Exception as e:
        print(f"✗ Error reading config file: {e}")
        return False


async def test_dependencies():
    """Test that all required dependencies are installed."""
    print("\n" + "=" * 70)
    print("TEST 5: Dependencies Check")
    print("=" * 70)
    
    required_packages = [
        ("mcp", "MCP SDK"),
        ("httpx", "HTTP client"),
        ("pydantic", "Data validation"),
        ("pydantic_settings", "Settings management"),
        ("dotenv", "Environment variables"),
        ("structlog", "Structured logging")
    ]
    
    all_installed = True
    
    for package, description in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {description:25s} ({package})")
        except ImportError:
            print(f"  ✗ {description:25s} ({package}) - NOT INSTALLED")
            all_installed = False
    
    if all_installed:
        print("\n✓ All required dependencies are installed")
    else:
        print("\n✗ Some dependencies are missing. Run: pip install -r requirements.txt")
    
    return all_installed


async def test_project_structure():
    """Test that the project structure is correct."""
    print("\n" + "=" * 70)
    print("TEST 6: Project Structure")
    print("=" * 70)
    
    required_paths = [
        ("src/", "Source directory"),
        ("src/server.py", "Server entry point"),
        ("src/config.py", "Configuration module"),
        ("src/tools/", "Tools directory"),
        ("src/analyzers/", "Analyzers directory"),
        ("src/generators/", "Generators directory"),
        ("src/github/", "GitHub client directory"),
        ("src/reports/", "Reports directory"),
        ("templates/", "Templates directory"),
        ("tests/", "Tests directory"),
        ("requirements.txt", "Requirements file"),
        ("pyproject.toml", "Project configuration"),
        (".env.example", "Environment example")
    ]
    
    all_exist = True
    
    for path_str, description in required_paths:
        path = Path(path_str)
        if path.exists():
            print(f"  ✓ {description:25s} ({path_str})")
        else:
            print(f"  ✗ {description:25s} ({path_str}) - NOT FOUND")
            all_exist = False
    
    if all_exist:
        print("\n✓ Project structure is complete")
    else:
        print("\n⚠ Some project files/directories are missing")
    
    return all_exist


async def test_env_file():
    """Test environment file setup."""
    print("\n" + "=" * 70)
    print("TEST 7: Environment Configuration")
    print("=" * 70)
    
    env_example = Path(".env.example")
    env_file = Path(".env")
    
    if env_example.exists():
        print(f"  ✓ .env.example file exists")
    else:
        print(f"  ✗ .env.example file not found")
    
    if env_file.exists():
        print(f"  ✓ .env file exists")
        print(f"    (Configuration will be loaded from this file)")
    else:
        print(f"  ⚠ .env file not found")
        print(f"    (Using default configuration)")
        print(f"    Tip: Copy .env.example to .env and configure as needed")
    
    return True


async def main():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  SAP RAP Pattern Analyzer - MCP Server Setup Verification".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    print()
    
    results = []
    
    # Run tests
    results.append(("Dependencies", await test_dependencies()))
    results.append(("Project Structure", await test_project_structure()))
    results.append(("Environment Config", await test_env_file()))
    results.append(("Configuration", await test_configuration()))
    
    success, server, config = await test_server_initialization()
    results.append(("Server Initialization", success))
    
    if success and server:
        results.append(("Tool Registration", await test_tool_registration(server)))
    else:
        results.append(("Tool Registration", False))
    
    results.append(("MCP Config File", await test_mcp_config_file()))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status:8s} {test_name}")
    
    print("\n" + "-" * 70)
    print(f"  Results: {passed}/{total} tests passed")
    print("=" * 70)
    
    if passed == total:
        print("\n✓ All tests passed! MCP server is ready to use.")
        print("\nNext steps:")
        print("  1. Restart Kiro to load the MCP server configuration")
        print("  2. Check the MCP Server view in Kiro to verify connection")
        print("  3. Test tools by calling them from Kiro")
        return 0
    else:
        print("\n✗ Some tests failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
