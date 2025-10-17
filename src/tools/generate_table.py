"""
MCP Tool: generate_table_design

This tool generates SAP RAP table designs from business requirements.
It parses natural language requirements, designs appropriate table structures,
and generates DDL code following SAP naming conventions and best practices.
"""

from typing import Optional, Dict, List, Any
import structlog
from pydantic import BaseModel, Field, field_validator

logger = structlog.get_logger(__name__)


class GenerateTableDesignInput(BaseModel):
    """Input parameters for generate_table_design tool."""

    requirements: str = Field(
        ...,
        description="Business requirements in natural language describing the data structure needed",
        examples=[
            "Create a product master table with fields for product ID, name, description, price, and currency",
            "Design a sales order header table with order number, customer, date, total amount, and status"
        ]
    )

    naming_prefix: str = Field(
        default="Z_",
        description="Prefix for table name (default: Z_ for customer namespace)",
        examples=["Z_", "Y_", "ZZ_"]
    )

    include_audit_fields: bool = Field(
        default=True,
        description="Include standard audit fields (Created By/At, Changed By/At, Last Changed At)"
    )

    include_uuid_key: bool = Field(
        default=False,
        description="Include UUID as primary key for managed scenarios"
    )

    table_name: Optional[str] = Field(
        default=None,
        description="Optional specific table name to use (must follow SAP naming conventions)"
    )

    @field_validator("requirements")
    @classmethod
    def validate_requirements(cls, v: str) -> str:
        """Validate that requirements are not empty."""
        if not v or not v.strip():
            raise ValueError("requirements cannot be empty")

        if len(v.strip()) < 10:
            raise ValueError("requirements must be at least 10 characters long")

        return v.strip()

    @field_validator("naming_prefix")
    @classmethod
    def validate_naming_prefix(cls, v: str) -> str:
        """Validate naming prefix follows SAP conventions."""
        if not v or not v.strip():
            raise ValueError("naming_prefix cannot be empty")

        v = v.strip().upper()

        # Must start with Z or Y (customer namespace)
        if not v.startswith(('Z', 'Y')):
            raise ValueError("naming_prefix must start with Z or Y for customer namespace")

        # Must end with underscore for proper formatting
        if not v.endswith('_'):
            v = v + '_'

        return v

    @field_validator("table_name")
    @classmethod
    def validate_table_name(cls, v: Optional[str]) -> Optional[str]:
        """Validate table name if provided."""
        if v is None:
            return v

        v = v.strip().upper()

        if not v:
            return None

        # Must start with Z or Y
        if not v.startswith(('Z', 'Y')):
            raise ValueError("table_name must start with Z or Y for customer namespace")

        # Should not contain spaces
        if ' ' in v:
            raise ValueError("table_name cannot contain spaces")

        # Should be reasonable length (SAP table names max 16 chars)
        if len(v) > 16:
            raise ValueError("table_name cannot exceed 16 characters")

        return v


class GenerateTableDesignOutput(BaseModel):
    """Output structure for generate_table_design tool."""

    status: str = Field(
        description="Status of the generation: 'success' or 'error'"
    )

    table_name: str = Field(
        default="",
        description="Generated table name"
    )

    ddl_code: str = Field(
        default="",
        description="Generated DDL code for creating the table"
    )

    table_design: Dict[str, Any] = Field(
        default_factory=dict,
        description="Detailed table design structure"
    )

    fields: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="List of table fields with metadata"
    )

    parsed_requirements: Dict[str, Any] = Field(
        default_factory=dict,
        description="Parsed business requirements"
    )

    summary: Dict[str, Any] = Field(
        default_factory=dict,
        description="Summary of the generated table design"
    )

    error: Optional[str] = Field(
        default=None,
        description="Error message if generation failed"
    )


async def generate_table_design(
    requirements: str,
    naming_prefix: str = "Z_",
    include_audit_fields: bool = True,
    include_uuid_key: bool = False,
    table_name: Optional[str] = None
) -> dict:
    """
    Generate SAP RAP table design from business requirements.

    This tool takes natural language business requirements and generates a complete
    table design including DDL code, following SAP naming conventions and best practices.
    It automatically infers field types, keys, and constraints from the requirements.

    Args:
        requirements: Business requirements describing the data structure needed
        naming_prefix: Prefix for table name (default: "Z_" for customer namespace)
        include_audit_fields: Include standard audit fields (default: True)
        include_uuid_key: Include UUID as primary key for managed scenarios (default: False)
        table_name: Optional specific table name to use

    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - table_name: Generated table name
            - ddl_code: Generated DDL code
            - table_design: Detailed table design structure
            - fields: List of table fields with metadata
            - parsed_requirements: Parsed business requirements
            - summary: Generation summary with statistics
            - error: Error message if failed (optional)

    Example:
        >>> result = await generate_table_design(
        ...     requirements="Create a product master table with product ID, name, and price",
        ...     naming_prefix="Z_",
        ...     include_audit_fields=True
        ... )
        >>> print(result['table_name'])
        Z_PRODUCT
    """
    logger.info(
        "generate_table_design_started",
        requirements_length=len(requirements),
        naming_prefix=naming_prefix,
        include_audit_fields=include_audit_fields,
        include_uuid_key=include_uuid_key
    )

    try:
        # Validate input parameters
        input_params = GenerateTableDesignInput(
            requirements=requirements,
            naming_prefix=naming_prefix,
            include_audit_fields=include_audit_fields,
            include_uuid_key=include_uuid_key,
            table_name=table_name
        )

        logger.debug(
            "input_parameters_validated",
            requirements_length=len(input_params.requirements),
            naming_prefix=input_params.naming_prefix
        )

        # Import generators
        from ..generators.requirements_parser import RequirementsParser
        from ..generators.table_designer import TableDesigner

        # Initialize parser and designer
        parser = RequirementsParser()
        designer = TableDesigner()

        logger.info("parsing_requirements")

        # Parse business requirements
        parsed_reqs = parser.parse(input_params.requirements)

        entities = parsed_reqs.get("entities", [])
        
        logger.info(
            "requirements_parsed",
            entity_count=len(entities),
            entities=[e.get("name") for e in entities]
        )

        logger.info("designing_table")

        # Design table structure
        table_designs = designer.design_tables(
            entities=entities,
            naming_prefix=input_params.naming_prefix,
            include_audit_fields=input_params.include_audit_fields
        )
        
        if not table_designs:
            raise Exception("No table designs generated from requirements")
        
        # Get the first table design (or specific one if table_name provided)
        if input_params.table_name:
            table_design_result = next(
                (t for t in table_designs if t.table_name == input_params.table_name),
                table_designs[0]
            )
        else:
            table_design_result = table_designs[0]

        # Extract table design object from result
        if hasattr(table_design_result, '__dict__'):
            # If it's a dataclass instance, convert to dict
            table_design_dict = {
                "table_name": table_design_result.table_name,
                "description": table_design_result.description,
                "fields": [
                    {
                        "name": f.field_name,
                        "data_type": f.data_type,
                        "length": f.length,
                        "decimals": f.decimals,
                        "is_key": f.is_key,
                        "not_null": f.is_not_null,
                        "description": f.description
                    }
                    for f in table_design_result.fields
                ],
                "primary_keys": table_design_result.keys,
                "indexes": table_design_result.indexes
            }
        else:
            # If it's already a dict
            table_design_dict = table_design_result

        logger.info(
            "table_designed",
            table_name=table_design_dict.get("table_name", "unknown"),
            field_count=len(table_design_dict.get("fields", []))
        )

        logger.info("generating_ddl_code")

        # Generate DDL code
        ddl_code = designer.generate_ddl_code(table_design_result)

        logger.info(
            "ddl_code_generated",
            code_length=len(ddl_code)
        )

        # Build fields list for output
        fields_list = table_design_dict.get("fields", [])

        # Calculate summary statistics
        key_fields = [f for f in fields_list if f.get("is_key", False)]
        required_fields = [f for f in fields_list if f.get("not_null", False)]

        # Categorize fields by type
        field_types = {}
        for field in fields_list:
            field_type = field.get("data_type", "unknown")
            field_types[field_type] = field_types.get(field_type, 0) + 1

        summary = {
            "total_fields": len(fields_list),
            "key_fields": len(key_fields),
            "required_fields": len(required_fields),
            "field_types": field_types,
            "has_audit_fields": input_params.include_audit_fields,
            "has_uuid_key": input_params.include_uuid_key,
            "ddl_lines": len(ddl_code.split('\n'))
        }

        logger.info(
            "generate_table_design_completed",
            table_name=table_design_dict.get("table_name"),
            total_fields=summary["total_fields"],
            key_fields=summary["key_fields"]
        )

        # Build output
        output = GenerateTableDesignOutput(
            status="success",
            table_name=table_design_dict.get("table_name", ""),
            ddl_code=ddl_code,
            table_design=table_design_dict,
            fields=fields_list,
            parsed_requirements=parsed_reqs,
            summary=summary
        )

        return output.model_dump()

    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "table_name": "",
            "ddl_code": "",
            "table_design": {},
            "fields": [],
            "parsed_requirements": {},
            "summary": {},
            "error": f"Validation error: {str(e)}"
        }

    except Exception as e:
        # General error
        logger.error(
            "generate_table_design_failed",
            requirements=requirements[:100],  # Log first 100 chars only
            error=str(e),
            error_type=type(e).__name__
        )

        return {
            "status": "error",
            "table_name": "",
            "ddl_code": "",
            "table_design": {},
            "fields": [],
            "parsed_requirements": {},
            "summary": {},
            "error": f"Table design generation failed: {str(e)}"
        }
