"""
MCP Tool: generate_service_definition and generate_service_binding

This tool generates SAP RAP Service Definitions and Service Bindings from CDS views.
It supports exposing entities with associations and creating various binding types
(OData V2/V4 UI and Web API) following SAP best practices.
"""

from typing import Optional, Dict, List, Any
import structlog
from pydantic import BaseModel, Field, field_validator

logger = structlog.get_logger(__name__)


class GenerateServiceDefinitionInput(BaseModel):
    """Input parameters for generate_service_definition tool."""

    cds_views: List[Dict[str, Any]] = Field(
        ...,
        description="List of CDS view dictionaries from generate_cds_views tool",
        examples=[[{
            "view_name": "ZC_PRODUCT",
            "view_type": "consumption",
            "fields": [
                {"name": "ProductId", "data_type": "abap.char(10)", "is_key": True}
            ],
            "associations": []
        }]]
    )

    service_name: Optional[str] = Field(
        default=None,
        description="Optional service name (auto-generated if not provided)",
        examples=["Z_UI_PRODUCT_O4"]
    )

    expose_associations: bool = Field(
        default=True,
        description="Whether to expose associated entities (default: True)"
    )

    description: Optional[str] = Field(
        default=None,
        description="Optional service description"
    )

    @field_validator("cds_views")
    @classmethod
    def validate_cds_views(cls, v: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate that cds_views list is not empty and has required structure."""
        if not v:
            raise ValueError("cds_views cannot be empty")

        # Check each view has required keys
        for idx, view in enumerate(v):
            if "view_name" not in view:
                raise ValueError(f"cds_views[{idx}] must contain 'view_name'")

            # Check view_name format (should be ZI_* or ZC_*)
            view_name = view["view_name"]
            if not (view_name.startswith("ZI_") or view_name.startswith("ZC_")):
                raise ValueError(f"view_name should start with ZI_ or ZC_, got: {view_name}")

        return v


class GenerateServiceDefinitionOutput(BaseModel):
    """Output structure for generate_service_definition tool."""

    status: str = Field(
        description="Status of the generation: 'success' or 'error'"
    )

    service_definition: Dict[str, Any] = Field(
        default_factory=dict,
        description="Generated service definition with code and metadata"
    )

    summary: Dict[str, Any] = Field(
        default_factory=dict,
        description="Summary of the generated service definition"
    )

    error: Optional[str] = Field(
        default=None,
        description="Error message if generation failed"
    )


async def generate_service_definition(
    cds_views: List[Dict[str, Any]],
    service_name: Optional[str] = None,
    expose_associations: bool = True,
    description: Optional[str] = None
) -> dict:
    """
    Generate SAP RAP Service Definition from CDS views.

    This tool creates a Service Definition that exposes CDS views as OData entities.
    It automatically generates entity aliases, handles associations, and follows
    SAP naming conventions and best practices.

    Args:
        cds_views: List of CDS view dictionaries from generate_cds_views tool
        service_name: Optional service name (auto-generated if not provided)
        expose_associations: Whether to expose associated entities (default: True)
        description: Optional service description

    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - service_definition: Generated service definition with code and metadata
            - summary: Generation summary with statistics
            - error: Error message if failed (optional)

    Example:
        >>> result = await generate_service_definition(
        ...     cds_views=[{
        ...         "view_name": "ZC_PRODUCT",
        ...         "view_type": "consumption",
        ...         "fields": [
        ...             {"name": "ProductId", "data_type": "abap.char(10)", "is_key": True},
        ...             {"name": "ProductName", "data_type": "abap.char(100)"}
        ...         ],
        ...         "associations": []
        ...     }],
        ...     expose_associations=True
        ... )
        >>> print(result['service_definition']['name'])
        Z_UI_PRODUCT_O4
    """
    logger.info(
        "generate_service_definition_started",
        cds_views_count=len(cds_views),
        expose_associations=expose_associations
    )

    try:
        # Validate input parameters
        input_params = GenerateServiceDefinitionInput(
            cds_views=cds_views,
            service_name=service_name,
            expose_associations=expose_associations,
            description=description
        )

        logger.debug(
            "input_parameters_validated",
            cds_views_count=len(input_params.cds_views),
            service_name=input_params.service_name
        )

        # Import generator
        from ..generators.service_generator import ServiceGenerator

        # Initialize generator
        generator = ServiceGenerator()

        # Generate service definition
        logger.info("generating_service_definition")

        service_def = generator.generate_service_definition(
            cds_views=input_params.cds_views,
            service_name=input_params.service_name,
            expose_associations=input_params.expose_associations,
            description=input_params.description
        )

        logger.info(
            "service_definition_generated",
            service_name=service_def.get("name", "unknown"),
            entities_count=len(service_def.get("entities", []))
        )

        # Calculate summary statistics
        total_entities = len(service_def.get("entities", []))
        total_associations = len(service_def.get("associations", []))
        entity_names = [e.get("view_name", "") for e in service_def.get("entities", [])]

        summary = {
            "service_name": service_def.get("name", ""),
            "description": service_def.get("description", ""),
            "total_entities": total_entities,
            "total_associations": total_associations,
            "entity_names": entity_names,
            "expose_associations": service_def.get("expose_associations", False)
        }

        logger.info(
            "generate_service_definition_completed",
            service_name=service_def.get("name"),
            total_entities=total_entities,
            total_associations=total_associations
        )

        # Build output
        output = GenerateServiceDefinitionOutput(
            status="success",
            service_definition=service_def,
            summary=summary
        )

        return output.model_dump()

    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "service_definition": {},
            "summary": {},
            "error": f"Validation error: {str(e)}"
        }

    except Exception as e:
        # General error
        logger.error(
            "generate_service_definition_failed",
            error=str(e),
            error_type=type(e).__name__
        )

        return {
            "status": "error",
            "service_definition": {},
            "summary": {},
            "error": f"Service definition generation failed: {str(e)}"
        }


class GenerateServiceBindingInput(BaseModel):
    """Input parameters for generate_service_binding tool."""

    service_definition: Dict[str, Any] = Field(
        ...,
        description="Service definition dictionary from generate_service_definition tool",
        examples=[{
            "name": "Z_UI_PRODUCT_O4",
            "code": "@EndUserText.label: 'Product Service'\ndefine service Z_UI_PRODUCT_O4 {\n  expose ZC_PRODUCT as Product;\n}",
            "entities": [{"view_name": "ZC_PRODUCT", "alias": "Product"}]
        }]
    )

    binding_type: str = Field(
        default="odata_v4_ui",
        description="Type of binding: odata_v2_ui, odata_v4_ui, odata_v2_web_api, odata_v4_web_api",
        pattern="^(odata_v2_ui|odata_v4_ui|odata_v2_web_api|odata_v4_web_api)$"
    )

    app_type: Optional[str] = Field(
        default="list_report",
        description="Fiori app type: list_report, object_page, freestyle (only for UI bindings)",
        pattern="^(list_report|object_page|freestyle)$"
    )

    binding_name: Optional[str] = Field(
        default=None,
        description="Optional binding name (auto-generated if not provided)"
    )

    description: Optional[str] = Field(
        default=None,
        description="Optional binding description"
    )

    @field_validator("service_definition")
    @classmethod
    def validate_service_definition(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        """Validate that service_definition has required structure."""
        if not v:
            raise ValueError("service_definition cannot be empty")

        # Check for required keys
        if "name" not in v:
            raise ValueError("service_definition must contain 'name'")

        return v

    @field_validator("binding_type")
    @classmethod
    def validate_binding_type(cls, v: str) -> str:
        """Validate binding type."""
        valid_types = ["odata_v2_ui", "odata_v4_ui", "odata_v2_web_api", "odata_v4_web_api"]
        if v.lower() not in valid_types:
            raise ValueError(f"binding_type must be one of {valid_types}")
        return v.lower()

    @field_validator("app_type")
    @classmethod
    def validate_app_type(cls, v: Optional[str]) -> Optional[str]:
        """Validate app type."""
        if v is None:
            return None

        valid_app_types = ["list_report", "object_page", "freestyle"]
        if v.lower() not in valid_app_types:
            raise ValueError(f"app_type must be one of {valid_app_types}")
        return v.lower()


class GenerateServiceBindingOutput(BaseModel):
    """Output structure for generate_service_binding tool."""

    status: str = Field(
        description="Status of the generation: 'success' or 'error'"
    )

    service_binding: Dict[str, Any] = Field(
        default_factory=dict,
        description="Generated service binding with code and metadata"
    )

    summary: Dict[str, Any] = Field(
        default_factory=dict,
        description="Summary of the generated service binding"
    )

    error: Optional[str] = Field(
        default=None,
        description="Error message if generation failed"
    )


async def generate_service_binding(
    service_definition: Dict[str, Any],
    binding_type: str = "odata_v4_ui",
    app_type: Optional[str] = "list_report",
    binding_name: Optional[str] = None,
    description: Optional[str] = None
) -> dict:
    """
    Generate SAP RAP Service Binding from Service Definition.

    This tool creates a Service Binding that activates a service definition for
    consumption via OData protocols. It supports both UI bindings (for Fiori apps)
    and Web API bindings, with various OData versions (V2/V4).

    Args:
        service_definition: Service definition dictionary from generate_service_definition tool
        binding_type: Type of binding (odata_v2_ui, odata_v4_ui, odata_v2_web_api, odata_v4_web_api)
        app_type: Fiori app type (list_report, object_page, freestyle) - only for UI bindings
        binding_name: Optional binding name (auto-generated if not provided)
        description: Optional binding description

    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - service_binding: Generated service binding with code and metadata
            - summary: Generation summary with statistics
            - error: Error message if failed (optional)

    Example:
        >>> result = await generate_service_binding(
        ...     service_definition={
        ...         "name": "Z_UI_PRODUCT_O4",
        ...         "code": "...",
        ...         "entities": [{"view_name": "ZC_PRODUCT", "alias": "Product"}]
        ...     },
        ...     binding_type="odata_v4_ui",
        ...     app_type="list_report"
        ... )
        >>> print(result['service_binding']['name'])
        Z_UI_PRODUCT_O4
    """
    logger.info(
        "generate_service_binding_started",
        service_name=service_definition.get("name", "unknown"),
        binding_type=binding_type,
        app_type=app_type
    )

    try:
        # Validate input parameters
        input_params = GenerateServiceBindingInput(
            service_definition=service_definition,
            binding_type=binding_type,
            app_type=app_type,
            binding_name=binding_name,
            description=description
        )

        logger.debug(
            "input_parameters_validated",
            service_name=input_params.service_definition.get("name"),
            binding_type=input_params.binding_type
        )

        # Import generator
        from ..generators.service_generator import ServiceGenerator

        # Initialize generator
        generator = ServiceGenerator()

        # Generate service binding
        logger.info("generating_service_binding")

        service_binding = generator.generate_service_binding(
            service_definition=input_params.service_definition,
            binding_type=input_params.binding_type,
            app_type=input_params.app_type,
            binding_name=input_params.binding_name,
            description=input_params.description
        )

        logger.info(
            "service_binding_generated",
            binding_name=service_binding.get("name", "unknown"),
            binding_type=service_binding.get("binding_type", "unknown")
        )

        # Calculate summary statistics
        summary = {
            "binding_name": service_binding.get("name", ""),
            "service_name": service_binding.get("service_name", ""),
            "binding_type": service_binding.get("binding_type", ""),
            "app_type": service_binding.get("app_type"),
            "description": service_binding.get("description", "")
        }

        logger.info(
            "generate_service_binding_completed",
            binding_name=service_binding.get("name")
        )

        # Build output
        output = GenerateServiceBindingOutput(
            status="success",
            service_binding=service_binding,
            summary=summary
        )

        return output.model_dump()

    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "service_binding": {},
            "summary": {},
            "error": f"Validation error: {str(e)}"
        }

    except Exception as e:
        # General error
        logger.error(
            "generate_service_binding_failed",
            service_name=service_definition.get("name", "unknown"),
            error=str(e),
            error_type=type(e).__name__
        )

        return {
            "status": "error",
            "service_binding": {},
            "summary": {},
            "error": f"Service binding generation failed: {str(e)}"
        }
