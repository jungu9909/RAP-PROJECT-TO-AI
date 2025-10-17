"""
MCP Tool: generate_cds_views

This tool generates SAP RAP CDS views (Interface and Consumption views) from
table designs. It supports UI annotations, associations, and value help definitions
following SAP best practices.
"""

from typing import Optional, Dict, List, Any
import structlog
from pydantic import BaseModel, Field, field_validator

logger = structlog.get_logger(__name__)


class GenerateCDSViewsInput(BaseModel):
    """Input parameters for generate_cds_views tool."""

    table_design: Dict[str, Any] = Field(
        ...,
        description="Table design dictionary from generate_table_design tool",
        examples=[{
            "table_name": "Z_PRODUCT",
            "fields": [
                {"name": "product_id", "data_type": "abap.char(10)", "is_key": True},
                {"name": "product_name", "data_type": "abap.char(100)"}
            ]
        }]
    )

    view_type: str = Field(
        default="both",
        description="Type of views to generate: 'interface', 'consumption', or 'both'",
        pattern="^(interface|consumption|both)$"
    )

    include_ui_annotations: bool = Field(
        default=True,
        description="Include UI annotations in consumption view (default: True)"
    )

    include_value_help: bool = Field(
        default=True,
        description="Include value help definitions for foreign key fields (default: True)"
    )

    associations: List[Dict[str, str]] = Field(
        default_factory=list,
        description="List of associations to include in views",
        examples=[[
            {"name": "Currency", "target": "I_Currency", "foreign_key": "currency"}
        ]]
    )

    @field_validator("table_design")
    @classmethod
    def validate_table_design(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        """Validate that table_design has required structure."""
        if not v:
            raise ValueError("table_design cannot be empty")

        # Check for required keys
        if "table_name" not in v:
            raise ValueError("table_design must contain 'table_name'")

        if "fields" not in v or not isinstance(v["fields"], list):
            raise ValueError("table_design must contain 'fields' list")

        if len(v["fields"]) == 0:
            raise ValueError("table_design must have at least one field")

        return v

    @field_validator("view_type")
    @classmethod
    def validate_view_type(cls, v: str) -> str:
        """Validate view type."""
        valid_types = ["interface", "consumption", "both"]
        if v.lower() not in valid_types:
            raise ValueError(f"view_type must be one of {valid_types}")
        return v.lower()


class GenerateCDSViewsOutput(BaseModel):
    """Output structure for generate_cds_views tool."""

    status: str = Field(
        description="Status of the generation: 'success' or 'error'"
    )

    views: Dict[str, Any] = Field(
        default_factory=dict,
        description="Generated CDS views (interface_view and/or consumption_view)"
    )

    summary: Dict[str, Any] = Field(
        default_factory=dict,
        description="Summary of the generated views"
    )

    error: Optional[str] = Field(
        default=None,
        description="Error message if generation failed"
    )


async def generate_cds_views(
    table_design: Dict[str, Any],
    view_type: str = "both",
    include_ui_annotations: bool = True,
    include_value_help: bool = True,
    associations: List[Dict[str, str]] = None
) -> dict:
    """
    Generate SAP RAP CDS views from table design.

    This tool creates Interface (ZI_*) and/or Consumption (ZC_*) views from a table
    design, following SAP naming conventions and best practices. It can include UI
    annotations, associations, and value help definitions.

    Args:
        table_design: Table design dictionary from generate_table_design tool
        view_type: Type of views to generate ('interface', 'consumption', or 'both')
        include_ui_annotations: Include UI annotations in consumption view
        include_value_help: Include value help definitions for foreign key fields
        associations: List of associations to include in views

    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - views: Generated CDS views with code and metadata
            - summary: Generation summary with statistics
            - error: Error message if failed (optional)

    Example:
        >>> result = await generate_cds_views(
        ...     table_design={
        ...         "table_name": "Z_PRODUCT",
        ...         "fields": [
        ...             {"name": "product_id", "data_type": "abap.char(10)", "is_key": True},
        ...             {"name": "product_name", "data_type": "abap.char(100)"}
        ...         ]
        ...     },
        ...     view_type="both",
        ...     include_ui_annotations=True
        ... )
        >>> print(result['views']['interface_view']['view_name'])
        ZI_PRODUCT
    """
    logger.info(
        "generate_cds_views_started",
        table_name=table_design.get("table_name", "unknown"),
        view_type=view_type,
        include_ui_annotations=include_ui_annotations
    )

    try:
        # Validate input parameters
        input_params = GenerateCDSViewsInput(
            table_design=table_design,
            view_type=view_type,
            include_ui_annotations=include_ui_annotations,
            include_value_help=include_value_help,
            associations=associations or []
        )

        logger.debug(
            "input_parameters_validated",
            table_name=input_params.table_design.get("table_name"),
            view_type=input_params.view_type
        )

        # Import generator
        from ..generators.cds_generator import CDSViewGenerator

        # Initialize generator
        generator = CDSViewGenerator()

        views = {}

        # Generate Interface View
        if view_type in ["interface", "both"]:
            logger.info("generating_interface_view")

            interface_view = generator.generate_interface_view(
                table_design=input_params.table_design,
                include_associations=len(input_params.associations) > 0,
                associations=input_params.associations
            )

            views["interface_view"] = interface_view

            logger.info(
                "interface_view_generated",
                view_name=interface_view.get("view_name", "unknown")
            )

        # Generate Consumption View
        if view_type in ["consumption", "both"]:
            logger.info("generating_consumption_view")

            # For consumption view, we need the interface view as source
            if "interface_view" not in views and view_type == "consumption":
                # Generate interface view first if not already generated
                interface_view = generator.generate_interface_view(
                    table_design=input_params.table_design,
                    include_associations=len(input_params.associations) > 0,
                    associations=input_params.associations
                )
                views["interface_view"] = interface_view

            consumption_view = generator.generate_consumption_view(
                interface_view=views.get("interface_view", input_params.table_design),
                include_ui_annotations=input_params.include_ui_annotations,
                include_value_help=input_params.include_value_help
            )

            views["consumption_view"] = consumption_view

            logger.info(
                "consumption_view_generated",
                view_name=consumption_view.get("view_name", "unknown")
            )

        # Calculate summary statistics
        total_views = len(views)
        total_fields = 0
        total_annotations = 0
        total_associations = 0

        for view_name, view_data in views.items():
            if "fields" in view_data:
                total_fields += len(view_data["fields"])

            if "annotations" in view_data:
                total_annotations += len(view_data["annotations"])

            if "associations" in view_data:
                total_associations += len(view_data["associations"])

        # Get view types generated
        view_types_generated = []
        if "interface_view" in views:
            view_types_generated.append("Interface View")
        if "consumption_view" in views:
            view_types_generated.append("Consumption View")

        summary = {
            "total_views": total_views,
            "view_types": view_types_generated,
            "total_fields": total_fields,
            "total_annotations": total_annotations,
            "total_associations": total_associations,
            "has_ui_annotations": input_params.include_ui_annotations and view_type in ["consumption", "both"],
            "has_value_help": input_params.include_value_help,
            "source_table": input_params.table_design.get("table_name", "")
        }

        logger.info(
            "generate_cds_views_completed",
            total_views=total_views,
            view_types=view_types_generated
        )

        # Build output
        output = GenerateCDSViewsOutput(
            status="success",
            views=views,
            summary=summary
        )

        return output.model_dump()

    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "views": {},
            "summary": {},
            "error": f"Validation error: {str(e)}"
        }

    except Exception as e:
        # General error
        logger.error(
            "generate_cds_views_failed",
            table_name=table_design.get("table_name", "unknown"),
            error=str(e),
            error_type=type(e).__name__
        )

        return {
            "status": "error",
            "views": {},
            "summary": {},
            "error": f"CDS views generation failed: {str(e)}"
        }
