"""
MCP Tool: validate_generated_code

This tool validates generated SAP RAP code against best practices, naming conventions,
and quality standards. It provides quality scores, identifies issues, and suggests improvements.
"""

from typing import Optional, Dict, List, Any
import structlog
from pydantic import BaseModel, Field, field_validator

logger = structlog.get_logger(__name__)


class ValidateGeneratedCodeInput(BaseModel):
    """Input parameters for validate_generated_code tool."""

    code: str = Field(
        ...,
        description="The generated code to validate",
        min_length=1
    )

    code_type: str = Field(
        ...,
        description=(
            "Type of code being validated: 'cds_view', 'behavior_definition', "
            "'behavior_implementation', 'service_definition', 'service_binding', or 'table_definition'"
        ),
        pattern="^(cds_view|behavior_definition|behavior_implementation|service_definition|service_binding|table_definition)$"
    )

    check_best_practices: bool = Field(
        default=True,
        description="Whether to check for SAP RAP best practices compliance (default: True)"
    )

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: str) -> str:
        """Validate that code is not empty."""
        if not v or not v.strip():
            raise ValueError("code cannot be empty")
        return v

    @field_validator("code_type")
    @classmethod
    def validate_code_type(cls, v: str) -> str:
        """Validate code type."""
        valid_types = [
            "cds_view",
            "behavior_definition",
            "behavior_implementation",
            "service_definition",
            "service_binding",
            "table_definition"
        ]
        if v.lower() not in valid_types:
            raise ValueError(f"code_type must be one of {valid_types}")
        return v.lower()


class ValidateGeneratedCodeOutput(BaseModel):
    """Output structure for validate_generated_code tool."""

    status: str = Field(
        description="Status of the validation: 'success' or 'error'"
    )

    validation_result: Dict[str, Any] = Field(
        default_factory=dict,
        description="Detailed validation results including quality score and issues"
    )

    error: Optional[str] = Field(
        default=None,
        description="Error message if validation failed"
    )


async def validate_generated_code(
    code: str,
    code_type: str,
    check_best_practices: bool = True
) -> dict:
    """
    Validate generated SAP RAP code against best practices and standards.

    This tool analyzes generated code to ensure it follows SAP naming conventions,
    includes required annotations, and adheres to RAP best practices. It provides
    a quality score (0-100), identifies issues with severity levels, and suggests
    improvements.

    Args:
        code: The generated code to validate
        code_type: Type of code ('cds_view', 'behavior_definition', 'behavior_implementation',
                   'service_definition', 'service_binding', or 'table_definition')
        check_best_practices: Whether to check for best practices compliance

    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - validation_result: Detailed validation information including:
                - is_valid: Whether code has no errors
                - quality_score: Score from 0-100
                - issues: List of issues found with severity, message, and suggestions
                - best_practices_compliance: Dictionary of followed best practices
            - error: Error message if failed (optional)

    Example:
        >>> result = await validate_generated_code(
        ...     code="define view entity ZI_PRODUCT as select from z_product { ... }",
        ...     code_type="cds_view",
        ...     check_best_practices=True
        ... )
        >>> print(result['validation_result']['quality_score'])
        85.0
    """
    logger.info(
        "validate_generated_code_started",
        code_type=code_type,
        code_length=len(code),
        check_best_practices=check_best_practices
    )

    try:
        # Validate input parameters
        input_params = ValidateGeneratedCodeInput(
            code=code,
            code_type=code_type,
            check_best_practices=check_best_practices
        )

        logger.debug(
            "input_parameters_validated",
            code_type=input_params.code_type,
            code_length=len(input_params.code)
        )

        # Import validator
        from ..generators.code_validator import CodeValidator, CodeType

        # Map string code_type to CodeType enum
        code_type_map = {
            "cds_view": CodeType.CDS_VIEW,
            "behavior_definition": CodeType.BEHAVIOR_DEFINITION,
            "behavior_implementation": CodeType.BEHAVIOR_IMPLEMENTATION,
            "service_definition": CodeType.SERVICE_DEFINITION,
            "service_binding": CodeType.SERVICE_BINDING,
            "table_definition": CodeType.TABLE_DEFINITION
        }

        code_type_enum = code_type_map.get(input_params.code_type)
        if not code_type_enum:
            raise ValueError(f"Invalid code_type: {input_params.code_type}")

        # Initialize validator
        validator = CodeValidator()

        logger.info("running_validation", code_type=code_type_enum.value)

        # Perform validation
        validation_result = validator.validate_code(
            code=input_params.code,
            code_type=code_type_enum,
            check_best_practices=input_params.check_best_practices
        )

        logger.info(
            "validation_completed",
            is_valid=validation_result.is_valid,
            quality_score=validation_result.quality_score,
            total_issues=len(validation_result.issues)
        )

        # Convert ValidationResult to dictionary format
        issues_list = []
        for issue in validation_result.issues:
            issue_dict = {
                "severity": issue.severity.value,
                "message": issue.message,
                "category": issue.category
            }
            if issue.line_number is not None:
                issue_dict["line"] = issue.line_number
            if issue.suggestion:
                issue_dict["suggestion"] = issue.suggestion
            if issue.code:
                issue_dict["code"] = issue.code

            issues_list.append(issue_dict)

        # Build validation result dictionary
        result_dict = {
            "is_valid": validation_result.is_valid,
            "quality_score": round(validation_result.quality_score, 2),
            "issues": issues_list,
            "suggestions": validation_result.suggestions,
            "best_practices_compliance": {
                "followed_practices": validation_result.best_practices_followed,
                "total_practices_checked": len(validation_result.best_practices_followed)
            },
            "statistics": validation_result.statistics
        }

        # Build output
        output = ValidateGeneratedCodeOutput(
            status="success",
            validation_result=result_dict
        )

        logger.info(
            "validate_generated_code_completed",
            quality_score=result_dict["quality_score"],
            is_valid=result_dict["is_valid"]
        )

        return output.model_dump()

    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "validation_result": {},
            "error": f"Validation error: {str(e)}"
        }

    except Exception as e:
        # General error
        logger.error(
            "validate_generated_code_failed",
            code_type=code_type,
            error=str(e),
            error_type=type(e).__name__
        )

        return {
            "status": "error",
            "validation_result": {},
            "error": f"Code validation failed: {str(e)}"
        }
