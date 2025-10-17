"""
MCP Tool: generate_behavior_definition

This tool generates SAP RAP Behavior Definitions from CDS views. It supports
managed and unmanaged scenarios, validations, determinations, and actions
following SAP best practices.
"""

from typing import Optional, Dict, List, Any
import structlog
from pydantic import BaseModel, Field, field_validator

logger = structlog.get_logger(__name__)


class GenerateBehaviorDefinitionInput(BaseModel):
    """Input parameters for generate_behavior_definition tool."""

    cds_view: Dict[str, Any] = Field(
        ...,
        description="CDS view dictionary from generate_cds_views tool",
        examples=[{
            "view_name": "ZI_PRODUCT",
            "view_type": "interface",
            "fields": [
                {"name": "ProductId", "data_type": "abap.char(10)", "is_key": True}
            ]
        }]
    )

    scenario: str = Field(
        default="managed",
        description="Behavior scenario: 'managed' or 'unmanaged' (default: managed)",
        pattern="^(managed|unmanaged)$"
    )

    include_validations: bool = Field(
        default=True,
        description="Include validation definitions (default: True)"
    )

    include_determinations: bool = Field(
        default=True,
        description="Include determination definitions (default: True)"
    )

    include_actions: bool = Field(
        default=False,
        description="Include action definitions (default: False)"
    )

    requirements: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Optional business requirements for behavior generation",
        examples=[{
            "enable_draft": True,
            "enable_etag": True,
            "required_fields": ["ProductName", "Price"],
            "actions": ["approve", "reject"]
        }]
    )

    @field_validator("cds_view")
    @classmethod
    def validate_cds_view(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        """Validate that cds_view has required structure."""
        if not v:
            raise ValueError("cds_view cannot be empty")

        # Check for required keys
        if "view_name" not in v:
            raise ValueError("cds_view must contain 'view_name'")

        # Check view_name format (should be ZI_* or ZC_*)
        view_name = v["view_name"]
        if not (view_name.startswith("ZI_") or view_name.startswith("ZC_")):
            raise ValueError("view_name should start with ZI_ or ZC_")

        return v

    @field_validator("scenario")
    @classmethod
    def validate_scenario(cls, v: str) -> str:
        """Validate scenario type."""
        valid_scenarios = ["managed", "unmanaged"]
        if v.lower() not in valid_scenarios:
            raise ValueError(f"scenario must be one of {valid_scenarios}")
        return v.lower()


class GenerateBehaviorDefinitionOutput(BaseModel):
    """Output structure for generate_behavior_definition tool."""

    status: str = Field(
        description="Status of the generation: 'success' or 'error'"
    )

    behavior_definition: Dict[str, Any] = Field(
        default_factory=dict,
        description="Generated behavior definition with code and metadata"
    )

    summary: Dict[str, Any] = Field(
        default_factory=dict,
        description="Summary of the generated behavior definition"
    )

    error: Optional[str] = Field(
        default=None,
        description="Error message if generation failed"
    )


async def generate_behavior_definition(
    cds_view: Dict[str, Any],
    scenario: str = "managed",
    include_validations: bool = True,
    include_determinations: bool = True,
    include_actions: bool = False,
    requirements: Optional[Dict[str, Any]] = None
) -> dict:
    """
    Generate SAP RAP Behavior Definition from CDS view.

    This tool creates a Behavior Definition (BDEF) for a RAP business object,
    following SAP naming conventions and best practices. It supports both
    managed and unmanaged scenarios with optional validations, determinations,
    and actions.

    Args:
        cds_view: CDS view dictionary from generate_cds_views tool
        scenario: Behavior scenario ('managed' or 'unmanaged', default: 'managed')
        include_validations: Include validation definitions (default: True)
        include_determinations: Include determination definitions (default: True)
        include_actions: Include action definitions (default: False)
        requirements: Optional business requirements for behavior generation

    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - behavior_definition: Generated BDEF with code and metadata
            - summary: Generation summary with statistics
            - error: Error message if failed (optional)

    Example:
        >>> result = await generate_behavior_definition(
        ...     cds_view={
        ...         "view_name": "ZI_PRODUCT",
        ...         "view_type": "interface",
        ...         "fields": [
        ...             {"name": "ProductId", "data_type": "abap.char(10)", "is_key": True},
        ...             {"name": "ProductName", "data_type": "abap.char(100)"}
        ...         ]
        ...     },
        ...     scenario="managed",
        ...     include_validations=True
        ... )
        >>> print(result['behavior_definition']['entity_name'])
        ZI_PRODUCT
    """
    logger.info(
        "generate_behavior_definition_started",
        view_name=cds_view.get("view_name", "unknown"),
        scenario=scenario,
        include_validations=include_validations
    )

    try:
        # Validate input parameters
        input_params = GenerateBehaviorDefinitionInput(
            cds_view=cds_view,
            scenario=scenario,
            include_validations=include_validations,
            include_determinations=include_determinations,
            include_actions=include_actions,
            requirements=requirements or {}
        )

        logger.debug(
            "input_parameters_validated",
            view_name=input_params.cds_view.get("view_name"),
            scenario=input_params.scenario
        )

        # Import generator
        from ..generators.behavior_generator import BehaviorGenerator

        # Initialize generator
        generator = BehaviorGenerator()

        # Generate behavior definition
        logger.info("generating_behavior_definition")

        behavior_def = generator.generate_behavior_definition(
            cds_view=input_params.cds_view,
            scenario=input_params.scenario,
            include_validations=input_params.include_validations,
            include_determinations=input_params.include_determinations,
            include_actions=input_params.include_actions,
            requirements=input_params.requirements
        )

        logger.info(
            "behavior_definition_generated",
            entity_name=behavior_def.get("entity_name", "unknown"),
            implementation_class=behavior_def.get("implementation_class", "unknown")
        )

        # Calculate summary statistics
        total_validations = len(behavior_def.get("validations", []))
        total_determinations = len(behavior_def.get("determinations", []))
        total_actions = len(behavior_def.get("actions", []))
        features = behavior_def.get("features", {})

        # Count enabled features
        enabled_features = [k for k, v in features.items() if v]

        summary = {
            "entity_name": behavior_def.get("entity_name", ""),
            "alias": behavior_def.get("alias", ""),
            "scenario": behavior_def.get("scenario", ""),
            "implementation_class": behavior_def.get("implementation_class", ""),
            "persistent_table": behavior_def.get("persistent_table", ""),
            "draft_table": behavior_def.get("draft_table"),
            "total_validations": total_validations,
            "total_determinations": total_determinations,
            "total_actions": total_actions,
            "enabled_features": enabled_features,
            "has_draft": features.get("draft", False),
            "has_etag": features.get("etag", False),
            "has_lock": features.get("lock", False)
        }

        logger.info(
            "generate_behavior_definition_completed",
            entity_name=behavior_def.get("entity_name"),
            total_validations=total_validations,
            total_determinations=total_determinations,
            total_actions=total_actions
        )

        # Build output
        output = GenerateBehaviorDefinitionOutput(
            status="success",
            behavior_definition=behavior_def,
            summary=summary
        )

        return output.model_dump()

    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "behavior_definition": {},
            "summary": {},
            "error": f"Validation error: {str(e)}"
        }

    except Exception as e:
        # General error
        logger.error(
            "generate_behavior_definition_failed",
            view_name=cds_view.get("view_name", "unknown"),
            error=str(e),
            error_type=type(e).__name__
        )

        return {
            "status": "error",
            "behavior_definition": {},
            "summary": {},
            "error": f"Behavior definition generation failed: {str(e)}"
        }


class GenerateBehaviorImplementationInput(BaseModel):
    """Input parameters for generate_behavior_implementation tool."""

    behavior_definition: Dict[str, Any] = Field(
        ...,
        description="Behavior definition dictionary from generate_behavior_definition tool",
        examples=[{
            "entity_name": "ZI_PRODUCT",
            "implementation_class": "ZBP_I_PRODUCT",
            "validations": [{"name": "validatePrice", "field": "Price"}],
            "determinations": [{"name": "setDefaultValues", "field": "CreatedAt"}],
            "actions": [{"name": "approve", "description": "Approve product"}]
        }]
    )

    include_method_implementations: bool = Field(
        default=True,
        description="Include method body templates with TODO comments (default: True)"
    )

    @field_validator("behavior_definition")
    @classmethod
    def validate_behavior_definition(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        """Validate that behavior_definition has required structure."""
        if not v:
            raise ValueError("behavior_definition cannot be empty")

        # Check for required keys
        if "entity_name" not in v:
            raise ValueError("behavior_definition must contain 'entity_name'")

        if "implementation_class" not in v:
            raise ValueError("behavior_definition must contain 'implementation_class'")

        return v


class GenerateBehaviorImplementationOutput(BaseModel):
    """Output structure for generate_behavior_implementation tool."""

    status: str = Field(
        description="Status of the generation: 'success' or 'error'"
    )

    implementation: Dict[str, Any] = Field(
        default_factory=dict,
        description="Generated behavior implementation with code and metadata"
    )

    summary: Dict[str, Any] = Field(
        default_factory=dict,
        description="Summary of the generated behavior implementation"
    )

    error: Optional[str] = Field(
        default=None,
        description="Error message if generation failed"
    )


async def generate_behavior_implementation(
    behavior_definition: Dict[str, Any],
    include_method_implementations: bool = True
) -> dict:
    """
    Generate SAP RAP Behavior Implementation class from Behavior Definition.

    This tool creates a Behavior Implementation class (ABAP class) that implements
    all methods defined in the Behavior Definition, including validations,
    determinations, actions, early numbering, and lock methods. The generated
    code follows SAP best practices and includes TODO comments for custom logic.

    Args:
        behavior_definition: Behavior definition dictionary from generate_behavior_definition tool
        include_method_implementations: Include method body templates with TODO comments (default: True)

    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - implementation: Generated implementation class with code and metadata
            - summary: Generation summary with statistics
            - error: Error message if failed (optional)

    Example:
        >>> result = await generate_behavior_implementation(
        ...     behavior_definition={
        ...         "entity_name": "ZI_PRODUCT",
        ...         "implementation_class": "ZBP_I_PRODUCT",
        ...         "validations": [{"name": "validatePrice", "field": "Price"}],
        ...         "determinations": [{"name": "setDefaultValues", "field": "CreatedAt"}],
        ...         "actions": [{"name": "approve", "description": "Approve product"}]
        ...     },
        ...     include_method_implementations=True
        ... )
        >>> print(result['implementation']['class_name'])
        ZBP_I_PRODUCT
    """
    logger.info(
        "generate_behavior_implementation_started",
        entity_name=behavior_definition.get("entity_name", "unknown"),
        implementation_class=behavior_definition.get("implementation_class", "unknown")
    )

    try:
        # Validate input parameters
        input_params = GenerateBehaviorImplementationInput(
            behavior_definition=behavior_definition,
            include_method_implementations=include_method_implementations
        )

        logger.debug(
            "input_parameters_validated",
            entity_name=input_params.behavior_definition.get("entity_name"),
            implementation_class=input_params.behavior_definition.get("implementation_class")
        )

        # Import generator
        from ..generators.behavior_generator import BehaviorGenerator

        # Initialize generator
        generator = BehaviorGenerator()

        # Generate behavior implementation
        logger.info("generating_behavior_implementation")

        implementation = generator.generate_behavior_implementation(
            behavior_definition=input_params.behavior_definition,
            include_method_implementations=input_params.include_method_implementations
        )

        logger.info(
            "behavior_implementation_generated",
            class_name=implementation.get("class_name", "unknown"),
            total_methods=len(implementation.get("methods", []))
        )

        # Calculate summary statistics
        total_methods = len(implementation.get("methods", []))
        total_validations = len(implementation.get("validations", []))
        total_determinations = len(implementation.get("determinations", []))
        total_actions = len(implementation.get("actions", []))

        summary = {
            "class_name": implementation.get("class_name", ""),
            "entity_name": implementation.get("entity_name", ""),
            "total_methods": total_methods,
            "total_validations": total_validations,
            "total_determinations": total_determinations,
            "total_actions": total_actions,
            "method_names": implementation.get("methods", []),
            "has_early_numbering": "earlynumbering_create" in implementation.get("methods", []),
            "has_lock_method": "lock" in implementation.get("methods", [])
        }

        logger.info(
            "generate_behavior_implementation_completed",
            class_name=implementation.get("class_name"),
            total_methods=total_methods
        )

        # Build output
        output = GenerateBehaviorImplementationOutput(
            status="success",
            implementation=implementation,
            summary=summary
        )

        return output.model_dump()

    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "implementation": {},
            "summary": {},
            "error": f"Validation error: {str(e)}"
        }

    except Exception as e:
        # General error
        logger.error(
            "generate_behavior_implementation_failed",
            entity_name=behavior_definition.get("entity_name", "unknown"),
            error=str(e),
            error_type=type(e).__name__
        )

        return {
            "status": "error",
            "implementation": {},
            "summary": {},
            "error": f"Behavior implementation generation failed: {str(e)}"
        }
