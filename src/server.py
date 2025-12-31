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
from .tools.generate_table import generate_table_design
from .tools.generate_cds import generate_cds_views
from .tools.generate_behavior import generate_behavior_definition, generate_behavior_implementation
from .tools.generate_service import generate_service_definition, generate_service_binding
from .tools.generate_full_program import generate_full_rap_program
from .tools.validate_code import validate_generated_code
from .rag.query import query_knowledge_base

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
            ),
            Tool(
                name="generate_table_design",
                description=(
                    "Generate SAP RAP table designs from business requirements. "
                    "Parses natural language requirements and generates DDL code with proper "
                    "SAP naming conventions, field types, and audit fields."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "requirements": {
                            "type": "string",
                            "description": "Business requirements describing the data structure needed"
                        },
                        "naming_prefix": {
                            "type": "string",
                            "description": "Prefix for table name (default: Z_ for customer namespace)",
                            "default": "Z_"
                        },
                        "include_audit_fields": {
                            "type": "boolean",
                            "description": "Include standard audit fields (Created By/At, Changed By/At)",
                            "default": True
                        },
                        "include_uuid_key": {
                            "type": "boolean",
                            "description": "Include UUID as primary key for managed scenarios",
                            "default": False
                        },
                        "table_name": {
                            "type": "string",
                            "description": "Optional specific table name to use"
                        }
                    },
                    "required": ["requirements"]
                }
            ),
            Tool(
                name="generate_cds_views",
                description=(
                    "Generate SAP RAP CDS views (Interface and/or Consumption) from table designs. "
                    "Supports UI annotations, associations, and value help definitions following SAP best practices."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "table_design": {
                            "type": "object",
                            "description": "Table design from generate_table_design tool"
                        },
                        "view_type": {
                            "type": "string",
                            "enum": ["interface", "consumption", "both"],
                            "description": "Type of views to generate",
                            "default": "both"
                        },
                        "include_ui_annotations": {
                            "type": "boolean",
                            "description": "Include UI annotations in consumption view",
                            "default": True
                        },
                        "include_value_help": {
                            "type": "boolean",
                            "description": "Include value help definitions",
                            "default": True
                        },
                        "associations": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "List of associations to include",
                            "default": []
                        }
                    },
                    "required": ["table_design"]
                }
            ),
            Tool(
                name="generate_behavior_definition",
                description=(
                    "Generate SAP RAP Behavior Definition from CDS views. "
                    "Supports managed and unmanaged scenarios with validations, determinations, "
                    "and actions following SAP best practices."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "cds_view": {
                            "type": "object",
                            "description": "CDS view from generate_cds_views tool"
                        },
                        "scenario": {
                            "type": "string",
                            "enum": ["managed", "unmanaged"],
                            "description": "Behavior scenario (managed or unmanaged)",
                            "default": "managed"
                        },
                        "include_validations": {
                            "type": "boolean",
                            "description": "Include validation definitions",
                            "default": True
                        },
                        "include_determinations": {
                            "type": "boolean",
                            "description": "Include determination definitions",
                            "default": True
                        },
                        "include_actions": {
                            "type": "boolean",
                            "description": "Include action definitions",
                            "default": False
                        },
                        "requirements": {
                            "type": "object",
                            "description": "Optional business requirements for behavior generation"
                        }
                    },
                    "required": ["cds_view"]
                }
            ),
            Tool(
                name="generate_behavior_implementation",
                description=(
                    "Generate SAP RAP Behavior Implementation class from Behavior Definition. "
                    "Creates ABAP class with method implementations for validations, determinations, "
                    "actions, early numbering, and lock methods with TODO comments for custom logic."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "behavior_definition": {
                            "type": "object",
                            "description": "Behavior definition from generate_behavior_definition tool"
                        },
                        "include_method_implementations": {
                            "type": "boolean",
                            "description": "Include method body templates with TODO comments",
                            "default": True
                        }
                    },
                    "required": ["behavior_definition"]
                }
            ),
            Tool(
                name="generate_service_definition",
                description=(
                    "Generate SAP RAP Service Definition from CDS views. "
                    "Exposes CDS views as OData entities with automatic alias generation, "
                    "association handling, and SAP naming conventions."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "cds_views": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "List of CDS view dictionaries from generate_cds_views tool"
                        },
                        "service_name": {
                            "type": "string",
                            "description": "Optional service name (auto-generated if not provided)"
                        },
                        "expose_associations": {
                            "type": "boolean",
                            "description": "Whether to expose associated entities",
                            "default": True
                        },
                        "description": {
                            "type": "string",
                            "description": "Optional service description"
                        }
                    },
                    "required": ["cds_views"]
                }
            ),
            Tool(
                name="generate_service_binding",
                description=(
                    "Generate SAP RAP Service Binding from Service Definition. "
                    "Creates bindings for OData V2/V4 UI or Web API with support for "
                    "Fiori Elements app types (List Report, Object Page, Freestyle)."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "service_definition": {
                            "type": "object",
                            "description": "Service definition from generate_service_definition tool"
                        },
                        "binding_type": {
                            "type": "string",
                            "enum": ["odata_v2_ui", "odata_v4_ui", "odata_v2_web_api", "odata_v4_web_api"],
                            "description": "Type of binding",
                            "default": "odata_v4_ui"
                        },
                        "app_type": {
                            "type": "string",
                            "enum": ["list_report", "object_page", "freestyle"],
                            "description": "Fiori app type (only for UI bindings)",
                            "default": "list_report"
                        },
                        "binding_name": {
                            "type": "string",
                            "description": "Optional binding name (auto-generated if not provided)"
                        },
                        "description": {
                            "type": "string",
                            "description": "Optional binding description"
                        }
                    },
                    "required": ["service_definition"]
                }
            ),
            Tool(
                name="generate_full_rap_program",
                description=(
                    "Generate a complete SAP RAP program from business requirements. "
                    "Orchestrates the entire generation process from table design through service binding, "
                    "creating all necessary artifacts (tables, CDS views, behavior definitions, "
                    "behavior implementations, service definitions, and service bindings) in the correct sequence. "
                    "Includes deployment and testing guides."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "requirements": {
                            "type": "string",
                            "description": "Business requirements describing the complete system"
                        },
                        "naming_prefix": {
                            "type": "string",
                            "description": "Prefix for all generated artifacts (default: Z_ for customer namespace)",
                            "default": "Z_"
                        },
                        "scenario": {
                            "type": "string",
                            "enum": ["managed", "unmanaged"],
                            "description": "Behavior scenario (managed or unmanaged)",
                            "default": "managed"
                        },
                        "binding_type": {
                            "type": "string",
                            "enum": ["odata_v2_ui", "odata_v4_ui", "odata_v2_web_api", "odata_v4_web_api"],
                            "description": "Service binding type",
                            "default": "odata_v4_ui"
                        },
                        "include_validations": {
                            "type": "boolean",
                            "description": "Include validation definitions in behavior",
                            "default": True
                        },
                        "include_actions": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of custom actions to include (e.g., ['approve', 'reject'])",
                            "default": []
                        },
                        "app_type": {
                            "type": "string",
                            "enum": ["list_report", "object_page", "freestyle"],
                            "description": "Fiori app type for UI bindings",
                            "default": "list_report"
                        },
                        "include_audit_fields": {
                            "type": "boolean",
                            "description": "Include standard audit fields in tables",
                            "default": True
                        },
                        "include_uuid_key": {
                            "type": "boolean",
                            "description": "Include UUID as primary key for managed scenarios",
                            "default": False
                        }
                    },
                    "required": ["requirements"]
                }
            ),
            Tool(
                name="validate_generated_code",
                description=(
                    "Validate generated SAP RAP code against best practices, naming conventions, "
                    "and quality standards. Analyzes code to ensure it follows SAP standards, "
                    "includes required annotations, and provides a quality score (0-100) with "
                    "detailed issues and improvement suggestions."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string",
                            "description": "The generated code to validate"
                        },
                        "code_type": {
                            "type": "string",
                            "enum": [
                                "cds_view",
                                "behavior_definition",
                                "behavior_implementation",
                                "service_definition",
                                "service_binding",
                                "table_definition"
                            ],
                            "description": "Type of code being validated"
                        },
                        "check_best_practices": {
                            "type": "boolean",
                            "description": "Whether to check for SAP RAP best practices compliance",
                            "default": True
                        }
                    },
                    "required": ["code", "code_type"]
                }
            ),
            Tool(
                name="ask_sap_rap_expert",
                description=(
                    "Ask a question about SAP RAP programming and best practices. "
                    "Retrieves relevant context from the knowledge base (official guides, samples) "
                    "to help answer the question."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query_text": {
                            "type": "string",
                            "description": "The question or query to search for"
                        },
                        "n_results": {
                            "type": "integer",
                            "description": "Number of results to return",
                            "default": 5
                        }
                    },
                    "required": ["query_text"]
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

            elif name == "generate_table_design":
                result = await generate_table_design(
                    requirements=arguments.get("requirements"),
                    naming_prefix=arguments.get("naming_prefix", "Z_"),
                    include_audit_fields=arguments.get("include_audit_fields", True),
                    include_uuid_key=arguments.get("include_uuid_key", False),
                    table_name=arguments.get("table_name")
                )

            elif name == "generate_cds_views":
                result = await generate_cds_views(
                    table_design=arguments.get("table_design"),
                    view_type=arguments.get("view_type", "both"),
                    include_ui_annotations=arguments.get("include_ui_annotations", True),
                    include_value_help=arguments.get("include_value_help", True),
                    associations=arguments.get("associations", [])
                )

            elif name == "generate_behavior_definition":
                result = await generate_behavior_definition(
                    cds_view=arguments.get("cds_view"),
                    scenario=arguments.get("scenario", "managed"),
                    include_validations=arguments.get("include_validations", True),
                    include_determinations=arguments.get("include_determinations", True),
                    include_actions=arguments.get("include_actions", False),
                    requirements=arguments.get("requirements")
                )

            elif name == "generate_behavior_implementation":
                result = await generate_behavior_implementation(
                    behavior_definition=arguments.get("behavior_definition"),
                    include_method_implementations=arguments.get("include_method_implementations", True)
                )

            elif name == "generate_service_definition":
                result = await generate_service_definition(
                    cds_views=arguments.get("cds_views"),
                    service_name=arguments.get("service_name"),
                    expose_associations=arguments.get("expose_associations", True),
                    description=arguments.get("description")
                )

            elif name == "generate_service_binding":
                result = await generate_service_binding(
                    service_definition=arguments.get("service_definition"),
                    binding_type=arguments.get("binding_type", "odata_v4_ui"),
                    app_type=arguments.get("app_type", "list_report"),
                    binding_name=arguments.get("binding_name"),
                    description=arguments.get("description")
                )

            elif name == "generate_full_rap_program":
                result = await generate_full_rap_program(
                    requirements=arguments.get("requirements"),
                    naming_prefix=arguments.get("naming_prefix", "Z_"),
                    scenario=arguments.get("scenario", "managed"),
                    binding_type=arguments.get("binding_type", "odata_v4_ui"),
                    include_validations=arguments.get("include_validations", True),
                    include_actions=arguments.get("include_actions", []),
                    app_type=arguments.get("app_type", "list_report"),
                    include_audit_fields=arguments.get("include_audit_fields", True),
                    include_uuid_key=arguments.get("include_uuid_key", False)
                )

            elif name == "validate_generated_code":
                result = await validate_generated_code(
                    code=arguments.get("code"),
                    code_type=arguments.get("code_type"),
                    check_best_practices=arguments.get("check_best_practices", True)
                )

            elif name == "ask_sap_rap_expert":
                context = query_knowledge_base(
                    query_text=arguments.get("query_text"),
                    n_results=arguments.get("n_results", 5)
                )
                result = {
                    "status": "success",
                    "context": context
                }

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
    
    logger.info("tools_registered", tool_count=12)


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
