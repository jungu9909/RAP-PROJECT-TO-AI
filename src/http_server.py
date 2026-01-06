"""
SAP RAP Pattern Analyzer HTTP Server

FastAPI-based REST API server that exposes all MCP tools as HTTP endpoints.
This allows integration with tools that don't support MCP protocol (e.g., ADT/Eclipse).

Usage:
    python -m src.http_server
    or
    python -m src.server --http
"""

import sys
from typing import Optional, Dict, Any, List
import structlog
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn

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

# Initialize logger
logger = structlog.get_logger(__name__)

# Create FastAPI application
app = FastAPI(
    title="SAP RAP Pattern Analyzer API",
    description="REST API for SAP RAP code generation, pattern analysis, and knowledge retrieval",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global configuration
config: Optional[ServerConfig] = None


# Request/Response Models
class AnalyzeOfficialRequest(BaseModel):
    repository_url: str = Field(..., description="GitHub repository URL")
    branch: str = Field(default="main", description="Branch name to analyze")


class AnalyzeCustomRequest(BaseModel):
    repository_url: str = Field(..., description="GitHub repository URL")
    branch: str = Field(default="main", description="Branch name")
    compare_with_official: bool = Field(default=True, description="Compare with official patterns")


class AnalyzeFioriRequest(BaseModel):
    repository_url: str = Field(..., description="GitHub repository URL")
    branch: str = Field(default="main", description="Branch name")
    feature_docs: List[str] = Field(default_factory=list, description="Specific feature documents")


class GenerateStandardsRequest(BaseModel):
    include_official: bool = Field(default=True, description="Include official patterns")
    include_custom: bool = Field(default=True, description="Include custom patterns")
    include_fiori: bool = Field(default=True, description="Include Fiori patterns")
    output_format: str = Field(default="markdown", description="Output format (markdown/json)")


class GenerateTableRequest(BaseModel):
    requirements: str = Field(..., description="Business requirements")
    naming_prefix: str = Field(default="Z_", description="Table name prefix")
    include_audit_fields: bool = Field(default=True, description="Include audit fields")
    include_uuid_key: bool = Field(default=False, description="Include UUID key")
    table_name: Optional[str] = Field(default=None, description="Specific table name")


class GenerateCDSRequest(BaseModel):
    table_design: Dict[str, Any] = Field(..., description="Table design from generate_table_design")
    view_type: str = Field(default="both", description="View type (interface/consumption/both)")
    include_ui_annotations: bool = Field(default=True, description="Include UI annotations")
    include_value_help: bool = Field(default=True, description="Include value help")
    associations: List[Dict[str, Any]] = Field(default_factory=list, description="Associations")


class GenerateBehaviorDefRequest(BaseModel):
    cds_view: Dict[str, Any] = Field(..., description="CDS view from generate_cds_views")
    scenario: str = Field(default="managed", description="Behavior scenario (managed/unmanaged)")
    include_validations: bool = Field(default=True, description="Include validations")
    include_determinations: bool = Field(default=True, description="Include determinations")
    include_actions: bool = Field(default=False, description="Include actions")
    requirements: Optional[Dict[str, Any]] = Field(default=None, description="Business requirements")


class GenerateBehaviorImplRequest(BaseModel):
    behavior_definition: Dict[str, Any] = Field(..., description="Behavior definition")
    include_method_implementations: bool = Field(default=True, description="Include method implementations")


class GenerateServiceDefRequest(BaseModel):
    cds_views: List[Dict[str, Any]] = Field(..., description="List of CDS views")
    service_name: Optional[str] = Field(default=None, description="Service name")
    expose_associations: bool = Field(default=True, description="Expose associations")
    description: Optional[str] = Field(default=None, description="Service description")


class GenerateServiceBindingRequest(BaseModel):
    service_definition: Dict[str, Any] = Field(..., description="Service definition")
    binding_type: str = Field(default="odata_v4_ui", description="Binding type")
    app_type: str = Field(default="list_report", description="Fiori app type")
    binding_name: Optional[str] = Field(default=None, description="Binding name")
    description: Optional[str] = Field(default=None, description="Binding description")


class GenerateFullProgramRequest(BaseModel):
    requirements: str = Field(..., description="Complete business requirements")
    naming_prefix: str = Field(default="Z_", description="Naming prefix")
    scenario: str = Field(default="managed", description="Behavior scenario")
    binding_type: str = Field(default="odata_v4_ui", description="Service binding type")
    include_validations: bool = Field(default=True, description="Include validations")
    include_actions: List[str] = Field(default_factory=list, description="Custom actions")
    app_type: str = Field(default="list_report", description="Fiori app type")
    include_audit_fields: bool = Field(default=True, description="Include audit fields")
    include_uuid_key: bool = Field(default=False, description="Include UUID key")


class ValidateCodeRequest(BaseModel):
    code: str = Field(..., description="Code to validate")
    code_type: str = Field(..., description="Code type (cds_view/behavior_definition/etc)")
    check_best_practices: bool = Field(default=True, description="Check best practices")


class QueryKnowledgeRequest(BaseModel):
    query_text: str = Field(..., description="Query text")
    n_results: int = Field(default=5, description="Number of results")


# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("api_error", path=request.url.path, error=str(exc), error_type=type(exc).__name__)
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "error": str(exc),
            "error_type": type(exc).__name__
        }
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "SAP RAP Pattern Analyzer API",
        "version": "1.0.0"
    }


# Analysis endpoints
@app.post("/api/analyze/official-guide")
async def analyze_official_endpoint(request: AnalyzeOfficialRequest):
    """Analyze official SAP RAP guide repositories"""
    logger.info("api_request", endpoint="analyze_official_guide", repository=request.repository_url)
    result = await analyze_official_guide(
        repository_url=request.repository_url,
        branch=request.branch
    )
    return result


@app.post("/api/analyze/custom-project")
async def analyze_custom_endpoint(request: AnalyzeCustomRequest):
    """Analyze custom SAP RAP projects"""
    logger.info("api_request", endpoint="analyze_custom_project", repository=request.repository_url)
    result = await analyze_custom_project(
        repository_url=request.repository_url,
        branch=request.branch,
        compare_with_official=request.compare_with_official
    )
    return result


@app.post("/api/analyze/fiori-patterns")
async def analyze_fiori_endpoint(request: AnalyzeFioriRequest):
    """Analyze Fiori Elements patterns"""
    logger.info("api_request", endpoint="analyze_fiori_patterns", repository=request.repository_url)
    result = await analyze_fiori_patterns(
        repository_url=request.repository_url,
        branch=request.branch,
        feature_docs=request.feature_docs
    )
    return result


@app.post("/api/generate/standards-guide")
async def generate_standards_endpoint(request: GenerateStandardsRequest):
    """Generate comprehensive standards guide"""
    logger.info("api_request", endpoint="generate_standards_guide")
    result = await generate_standards_guide(
        include_official=request.include_official,
        include_custom=request.include_custom,
        include_fiori=request.include_fiori,
        output_format=request.output_format
    )
    return result


# Code generation endpoints
@app.post("/api/generate/table")
async def generate_table_endpoint(request: GenerateTableRequest):
    """Generate SAP RAP table design"""
    logger.info("api_request", endpoint="generate_table_design")
    result = await generate_table_design(
        requirements=request.requirements,
        naming_prefix=request.naming_prefix,
        include_audit_fields=request.include_audit_fields,
        include_uuid_key=request.include_uuid_key,
        table_name=request.table_name
    )
    return result


@app.post("/api/generate/cds")
async def generate_cds_endpoint(request: GenerateCDSRequest):
    """Generate CDS views"""
    logger.info("api_request", endpoint="generate_cds_views")
    result = await generate_cds_views(
        table_design=request.table_design,
        view_type=request.view_type,
        include_ui_annotations=request.include_ui_annotations,
        include_value_help=request.include_value_help,
        associations=request.associations
    )
    return result


@app.post("/api/generate/behavior-definition")
async def generate_behavior_def_endpoint(request: GenerateBehaviorDefRequest):
    """Generate behavior definition"""
    logger.info("api_request", endpoint="generate_behavior_definition")
    result = await generate_behavior_definition(
        cds_view=request.cds_view,
        scenario=request.scenario,
        include_validations=request.include_validations,
        include_determinations=request.include_determinations,
        include_actions=request.include_actions,
        requirements=request.requirements
    )
    return result


@app.post("/api/generate/behavior-implementation")
async def generate_behavior_impl_endpoint(request: GenerateBehaviorImplRequest):
    """Generate behavior implementation"""
    logger.info("api_request", endpoint="generate_behavior_implementation")
    result = await generate_behavior_implementation(
        behavior_definition=request.behavior_definition,
        include_method_implementations=request.include_method_implementations
    )
    return result


@app.post("/api/generate/service-definition")
async def generate_service_def_endpoint(request: GenerateServiceDefRequest):
    """Generate service definition"""
    logger.info("api_request", endpoint="generate_service_definition")
    result = await generate_service_definition(
        cds_views=request.cds_views,
        service_name=request.service_name,
        expose_associations=request.expose_associations,
        description=request.description
    )
    return result


@app.post("/api/generate/service-binding")
async def generate_service_binding_endpoint(request: GenerateServiceBindingRequest):
    """Generate service binding"""
    logger.info("api_request", endpoint="generate_service_binding")
    result = await generate_service_binding(
        service_definition=request.service_definition,
        binding_type=request.binding_type,
        app_type=request.app_type,
        binding_name=request.binding_name,
        description=request.description
    )
    return result


@app.post("/api/generate/full-program")
async def generate_full_program_endpoint(request: GenerateFullProgramRequest):
    """Generate complete SAP RAP program"""
    logger.info("api_request", endpoint="generate_full_rap_program")
    result = await generate_full_rap_program(
        requirements=request.requirements,
        naming_prefix=request.naming_prefix,
        scenario=request.scenario,
        binding_type=request.binding_type,
        include_validations=request.include_validations,
        include_actions=request.include_actions,
        app_type=request.app_type,
        include_audit_fields=request.include_audit_fields,
        include_uuid_key=request.include_uuid_key
    )
    return result


# Validation endpoint
@app.post("/api/validate/code")
async def validate_code_endpoint(request: ValidateCodeRequest):
    """Validate generated code"""
    logger.info("api_request", endpoint="validate_code", code_type=request.code_type)
    result = await validate_generated_code(
        code=request.code,
        code_type=request.code_type,
        check_best_practices=request.check_best_practices
    )
    return result


# Knowledge base endpoint
@app.post("/api/knowledge/query")
async def query_knowledge_endpoint(request: QueryKnowledgeRequest):
    """Query knowledge base"""
    logger.info("api_request", endpoint="query_knowledge_base", query=request.query_text)
    context = query_knowledge_base(
        query_text=request.query_text,
        n_results=request.n_results
    )
    return {
        "status": "success",
        "context": context
    }


def run_http_server(host: str = "0.0.0.0", port: int = 8000, reload: bool = False):
    """
    Run the HTTP server with uvicorn.
    
    Args:
        host: Host to bind to (default: 0.0.0.0 for all interfaces)
        port: Port to bind to (default: 8000)
        reload: Enable auto-reload for development
    """
    global config
    
    # Load configuration
    config = load_config()
    
    # Configure logging
    configure_logging(
        log_level=config.log_level,
        log_format="console"  # Use console format for better readability
    )
    
    logger.info(
        "http_server_starting",
        host=host,
        port=port,
        reload=reload,
        docs_url=f"http://{host}:{port}/docs"
    )
    
    try:
        uvicorn.run(
            "src.http_server:app",
            host=host,
            port=port,
            reload=reload,
            log_level="info"
        )
    except KeyboardInterrupt:
        logger.info("http_server_stopped")
    except Exception as e:
        logger.error("http_server_error", error=str(e), error_type=type(e).__name__)
        raise


def main():
    """Main entry point for HTTP server"""
    import argparse
    
    parser = argparse.ArgumentParser(description="SAP RAP Pattern Analyzer HTTP Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development")
    
    args = parser.parse_args()
    
    run_http_server(host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()
