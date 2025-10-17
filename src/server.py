"""
SAP RAP Pattern Analyzer MCP Server

This module serves as the main entry point for the MCP server. It initializes
the FastMCP application, configures logging, loads configuration, and registers
all MCP tools for analyzing SAP RAP patterns.
"""

import sys
import asyncio
from typing import Optional
import structlog

# Import FastMCP
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
except ImportError:
    print("Error: MCP library not found. Please install it with: pip install mcp", file=sys.stderr)
    sys.exit(1)

# Import configuration and logging
from .config import load_config, ServerConfig
from .logging_config import configure_logging

# Import tool functions
from .tools.analyze_official import analyze_official_guide
from .tools.analyze_custom import analyze_custom_project
from .tools.analyze_fiori import analyze_fiori_patterns
from .tools.generate_guide import generate_standards_guide

# Initialize logger (will be configured later)
logger = structlog.get_logger(__name__)

# Global configuration
config: Optional[ServerConfig] = None


def initialize_server() -> tuple[Server, ServerConfig]:
    """
    Initialize the MCP server with configuration and logging.
    
    Returns:
        Tuple of (Server instance, ServerConfig instance)
    """
    global config
    
    try:
        # Load configuration
        config = load_config()
        
        # Configure logging
        configure_logging(
            log_level=config.log_level,
            log_format="console"  # Use console format for better readability
        )
        
        logger.info(
            "server_initializing",
            log_level=config.log_level,
            cache_enabled=config.cache_enabled,
            analysis_depth=config.analysis_depth
        )
        
        # Create MCP server instance
        server = Server("sap-rap-pattern-analyzer")
        
        logger.info("server_initialized", server_name="sap-rap-pattern-analyzer")
        
        return server, config
        
    except Exception as e:
        print(f"Failed to initialize server: {e}", file=sys.stderr)
        sys.exit(1)


def register_tools(server: Server) -> None:
    """
    Register all MCP tools with the server.
    
    Args:
        server: MCP Server instance
    """
    logger.info("registering_tools")
    
    # Tool 1: analyze_official_guide
    @server.list_tools()
    async def list_tools() -> list[Tool]:
        """List all available tools."""
        return [
            Tool(
                name="analyze_official_guide",
                description=(
                    "Analyze official SAP RAP guide repositories to extract standard patterns "
                    "and best practices. Fetches repository content from GitHub, analyzes CDS views, "
                    "behavior definitions, and UI annotations."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "repository_url": {
                            "type": "string",
                            "description": "GitHub repository URL (e.g., 'SAP-samples/abap-platform-rap-workshops')"
                        },
                        "branch": {
                            "type": "string",
                            "description": "Branch name to analyze",
                            "default": "main"
                        }
                    },
                    "required": ["repository_url"]
                }
            ),
            Tool(
                name="analyze_custom_project",
                description=(
                    "Analyze custom SAP RAP projects to identify patterns, naming conventions, "
                    "and compare with official patterns. Provides recommendations for improvements."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "repository_url": {
                            "type": "string",
                            "description": "GitHub repository URL of the custom project"
                        },
                        "branch": {
                            "type": "string",
                            "description": "Branch name to analyze",
                            "default": "main"
                        },
                        "compare_with_official": {
                            "type": "boolean",
                            "description": "Compare patterns with official SAP patterns",
                            "default": True
                        }
                    },
                    "required": ["repository_url"]
                }
            ),
            Tool(
                name="analyze_fiori_patterns",
                description=(
                    "Analyze SAP Fiori Elements feature showcase to extract UI annotation patterns "
                    "and best practices. Categorizes patterns by feature type (list report, object page, etc.)."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "repository_url": {
                            "type": "string",
                            "description": "GitHub repository URL of Fiori showcase"
                        },
                        "branch": {
                            "type": "string",
                            "description": "Branch name to analyze",
                            "default": "main"
                        },
                        "feature_docs": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of specific feature document paths to analyze",
                            "default": []
                        }
                    },
                    "required": ["repository_url"]
                }
            ),
            Tool(
                name="generate_standards_guide",
                description=(
                    "Generate a comprehensive standards guide by compiling patterns from "
                    "official guides, custom projects, and Fiori showcases. Outputs in markdown or JSON format."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "include_official": {
                            "type": "boolean",
                            "description": "Include official SAP patterns",
                            "default": True
                        },
                        "include_custom": {
                            "type": "boolean",
                            "description": "Include custom project patterns",
                            "default": True
                        },
                        "include_fiori": {
                            "type": "boolean",
                            "description": "Include Fiori UI patterns",
                            "default": True
                        },
                        "output_format": {
                            "type": "string",
                            "enum": ["markdown", "json"],
                            "description": "Output format",
                            "default": "markdown"
                        }
                    }
                }
            )
        ]
    
    @server.call_tool()
    async def call_tool(name: str, arguments: dict) -> list[TextContent]:
        """
        Handle tool calls by routing to appropriate tool function.
        
        Args:
            name: Tool name
            arguments: Tool arguments
            
        Returns:
            List of TextContent with tool results
        """
        logger.info("tool_called", tool_name=name, arguments=arguments)
        
        try:
            result = None
            
            if name == "analyze_official_guide":
                result = await analyze_official_guide(
                    repository_url=arguments.get("repository_url"),
                    branch=arguments.get("branch", "main")
                )
            
            elif name == "analyze_custom_project":
                result = await analyze_custom_project(
                    repository_url=arguments.get("repository_url"),
                    branch=arguments.get("branch", "main"),
                    compare_with_official=arguments.get("compare_with_official", True)
                )
            
            elif name == "analyze_fiori_patterns":
                result = await analyze_fiori_patterns(
                    repository_url=arguments.get("repository_url"),
                    branch=arguments.get("branch", "main"),
                    feature_docs=arguments.get("feature_docs", [])
                )
            
            elif name == "generate_standards_guide":
                result = await generate_standards_guide(
                    include_official=arguments.get("include_official", True),
                    include_custom=arguments.get("include_custom", True),
                    include_fiori=arguments.get("include_fiori", True),
                    output_format=arguments.get("output_format", "markdown")
                )
            
            else:
                error_msg = f"Unknown tool: {name}"
                logger.error("unknown_tool", tool_name=name)
                return [TextContent(
                    type="text",
                    text=f'{{"status": "error", "error": "{error_msg}"}}'
                )]
            
            # Convert result to JSON string
            import json
            result_json = json.dumps(result, ensure_ascii=False, indent=2)
            
            logger.info(
                "tool_completed",
                tool_name=name,
                status=result.get("status", "unknown")
            )
            
            return [TextContent(type="text", text=result_json)]
            
        except Exception as e:
            logger.error(
                "tool_execution_failed",
                tool_name=name,
                error=str(e),
                error_type=type(e).__name__
            )
            
            import json
            error_result = {
                "status": "error",
                "error": f"Tool execution failed: {str(e)}"
            }
            return [TextContent(
                type="text",
                text=json.dumps(error_result, ensure_ascii=False, indent=2)
            )]
    
    logger.info("tools_registered", tool_count=4)


async def run_server() -> None:
    """
    Run the MCP server with stdio transport.
    
    This function starts the server and handles graceful shutdown.
    """
    logger.info("server_starting")
    
    try:
        # Initialize server and configuration
        server, config = initialize_server()
        
        # Register all tools
        register_tools(server)
        
        logger.info("server_ready", transport="stdio")
        
        # Run server with stdio transport
        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options()
            )
            
    except KeyboardInterrupt:
        logger.info("server_shutdown_requested")
    except Exception as e:
        logger.error(
            "server_error",
            error=str(e),
            error_type=type(e).__name__
        )
        raise
    finally:
        logger.info("server_stopped")


def main() -> None:
    """
    Main entry point for the MCP server.
    
    This function is called when the module is run directly.
    """
    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        print("\nServer stopped by user", file=sys.stderr)
        sys.exit(0)
    except Exception as e:
        print(f"Server error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
