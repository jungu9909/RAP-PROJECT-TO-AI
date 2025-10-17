"""
Code Validator for SAP RAP Pattern Analyzer.

This module provides functionality to validate generated RAP code against
SAP best practices, naming conventions, and quality standards.
"""

import re
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class Severity(Enum):
    """Validation issue severity levels."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class CodeType(Enum):
    """Types of RAP code that can be validated."""
    CDS_VIEW = "cds_view"
    BEHAVIOR_DEFINITION = "behavior_definition"
    BEHAVIOR_IMPLEMENTATION = "behavior_implementation"
    SERVICE_DEFINITION = "service_definition"
    SERVICE_BINDING = "service_binding"
    TABLE_DEFINITION = "table_definition"


@dataclass
class ValidationIssue:
    """Represents a validation issue found in code."""
    severity: Severity
    message: str
    line_number: Optional[int] = None
    code: Optional[str] = None
    category: str = "general"
    suggestion: Optional[str] = None


@dataclass
class ValidationResult:
    """Results of code validation."""
    is_valid: bool
    quality_score: float  # 0-100
    issues: List[ValidationIssue]
    suggestions: List[str]
    best_practices_followed: List[str]
    statistics: Dict[str, Any] = field(default_factory=dict)


class CodeValidator:
    """
    Validates RAP code against best practices, naming conventions,
    and quality standards.
    """

    def __init__(self, patterns: Optional[Dict] = None):
        """
        Initialize the Code Validator.

        Args:
            patterns: Optional dictionary of analyzed patterns for reference
        """
        self.patterns = patterns or {}

        # Define naming convention patterns
        self.naming_patterns = {
            "interface_view": r"^Z[A-Z]_[A-Z0-9_]+$",
            "consumption_view": r"^Z[A-Z]_[A-Z0-9_]+$",
            "behavior_class": r"^ZBP_[IC]_[A-Z0-9_]+$",
            "service_definition": r"^Z_[A-Z]+_[A-Z0-9_]+_O[24]$",
            "service_binding": r"^Z_[A-Z]+_[A-Z0-9_]+(_API)?_O[24]$",
            "table": r"^Z_[A-Z0-9_]+$"
        }

        # Required annotations by code type
        self.required_annotations = {
            CodeType.CDS_VIEW: [
                "AccessControl.authorizationCheck",
                "EndUserText.label"
            ],
            CodeType.BEHAVIOR_DEFINITION: [],
            CodeType.SERVICE_DEFINITION: [
                "EndUserText.label"
            ],
            CodeType.SERVICE_BINDING: [
                "EndUserText.label"
            ]
        }

    def validate_code(
        self,
        code: str,
        code_type: CodeType,
        check_best_practices: bool = True
    ) -> ValidationResult:
        """
        Validate RAP code against standards and best practices.

        Args:
            code: The code to validate
            code_type: Type of code being validated
            check_best_practices: Whether to check for best practices

        Returns:
            ValidationResult with detailed validation information
        """
        logger.info(f"Validating {code_type.value} code")

        issues = []
        suggestions = []
        best_practices_followed = []

        try:
            # Check naming conventions
            naming_issues, naming_suggestions = self.check_naming_conventions(code, code_type)
            issues.extend(naming_issues)
            suggestions.extend(naming_suggestions)

            # Check required annotations
            annotation_issues = self.check_required_annotations(code, code_type)
            issues.extend(annotation_issues)

            # Check best practices if requested
            if check_best_practices:
                practice_issues, practice_suggestions, followed_practices = self.check_best_practices(
                    code, code_type
                )
                issues.extend(practice_issues)
                suggestions.extend(practice_suggestions)
                best_practices_followed.extend(followed_practices)

            # Calculate quality score
            quality_score = self.calculate_quality_score(issues, code, code_type)

            # Determine if code is valid (no errors)
            is_valid = not any(issue.severity == Severity.ERROR for issue in issues)

            # Calculate statistics
            statistics = self._calculate_statistics(code, issues, code_type)

            result = ValidationResult(
                is_valid=is_valid,
                quality_score=quality_score,
                issues=issues,
                suggestions=suggestions,
                best_practices_followed=best_practices_followed,
                statistics=statistics
            )

            logger.info(f"Validation completed. Score: {quality_score:.1f}, Issues: {len(issues)}")
            return result

        except Exception as e:
            logger.error(f"Error during validation: {str(e)}")
            raise

    def check_naming_conventions(
        self,
        code: str,
        code_type: CodeType
    ) -> Tuple[List[ValidationIssue], List[str]]:
        """
        Check if code follows SAP naming conventions.

        Args:
            code: The code to check
            code_type: Type of code being checked

        Returns:
            Tuple of (issues, suggestions)
        """
        issues = []
        suggestions = []

        try:
            if code_type == CodeType.CDS_VIEW:
                # Check view name
                view_match = re.search(r'define\s+(?:root\s+)?view\s+entity\s+(\w+)', code)
                if view_match:
                    view_name = view_match.group(1)

                    # Check if it starts with Z or Y
                    if not view_name.startswith(('Z', 'Y')):
                        issues.append(ValidationIssue(
                            severity=Severity.ERROR,
                            message=f"View name '{view_name}' must start with Z or Y",
                            category="naming",
                            suggestion="Use Z prefix for customer developments"
                        ))

                    # Check if it follows ZI_ or ZC_ pattern
                    if not (view_name.startswith('ZI_') or view_name.startswith('ZC_')):
                        issues.append(ValidationIssue(
                            severity=Severity.WARNING,
                            message=f"View name '{view_name}' should start with ZI_ (Interface) or ZC_ (Consumption)",
                            category="naming",
                            suggestion="Use ZI_ for interface views and ZC_ for consumption views"
                        ))

                    # Check if uppercase
                    if view_name != view_name.upper():
                        issues.append(ValidationIssue(
                            severity=Severity.WARNING,
                            message=f"View name '{view_name}' should be in uppercase",
                            category="naming"
                        ))

                # Check field naming (should be CamelCase in projection)
                field_pattern = r'(\w+)\s+as\s+(\w+)'
                for match in re.finditer(field_pattern, code):
                    db_field = match.group(1)
                    cds_field = match.group(2)

                    # CDS field should be CamelCase
                    if not self._is_camel_case(cds_field):
                        issues.append(ValidationIssue(
                            severity=Severity.INFO,
                            message=f"Field '{cds_field}' should use CamelCase naming",
                            category="naming",
                            suggestion=f"Consider renaming to {self._to_camel_case(cds_field)}"
                        ))

            elif code_type == CodeType.BEHAVIOR_DEFINITION:
                # Check behavior class name
                class_match = re.search(r'implementation\s+in\s+class\s+(\w+)', code)
                if class_match:
                    class_name = class_match.group(1)

                    if not class_name.startswith('ZBP_'):
                        issues.append(ValidationIssue(
                            severity=Severity.ERROR,
                            message=f"Behavior class '{class_name}' must start with ZBP_",
                            category="naming"
                        ))

            elif code_type == CodeType.SERVICE_DEFINITION:
                # Check service name
                service_match = re.search(r'define\s+service\s+(\w+)', code)
                if service_match:
                    service_name = service_match.group(1)

                    if not service_name.startswith(('Z_', 'Y_')):
                        issues.append(ValidationIssue(
                            severity=Severity.ERROR,
                            message=f"Service name '{service_name}' must start with Z_ or Y_",
                            category="naming"
                        ))

                    # Check if it ends with _O2 or _O4
                    if not (service_name.endswith('_O2') or service_name.endswith('_O4')):
                        suggestions.append(
                            f"Service name '{service_name}' should end with _O2 (OData V2) or _O4 (OData V4)"
                        )

        except Exception as e:
            logger.error(f"Error checking naming conventions: {str(e)}")

        return issues, suggestions

    def check_required_annotations(
        self,
        code: str,
        code_type: CodeType
    ) -> List[ValidationIssue]:
        """
        Check if required annotations are present.

        Args:
            code: The code to check
            code_type: Type of code being checked

        Returns:
            List of validation issues
        """
        issues = []

        try:
            required_annos = self.required_annotations.get(code_type, [])

            for annotation in required_annos:
                # Escape dots for regex
                pattern = annotation.replace('.', r'\.')
                if not re.search(f'@{pattern}', code):
                    issues.append(ValidationIssue(
                        severity=Severity.ERROR,
                        message=f"Missing required annotation: @{annotation}",
                        category="annotations",
                        suggestion=f"Add @{annotation} annotation"
                    ))

            # Check for common annotation issues
            if code_type == CodeType.CDS_VIEW:
                # Check if Metadata.allowExtensions is present for consumption views
                if 'ZC_' in code or 'consumption' in code.lower():
                    if '@Metadata.allowExtensions' not in code:
                        issues.append(ValidationIssue(
                            severity=Severity.WARNING,
                            message="Consumption views should have @Metadata.allowExtensions: true",
                            category="annotations",
                            suggestion="Add @Metadata.allowExtensions: true for metadata extensions"
                        ))

        except Exception as e:
            logger.error(f"Error checking annotations: {str(e)}")

        return issues

    def check_best_practices(
        self,
        code: str,
        code_type: CodeType
    ) -> Tuple[List[ValidationIssue], List[str], List[str]]:
        """
        Check if code follows SAP RAP best practices.

        Args:
            code: The code to check
            code_type: Type of code being checked

        Returns:
            Tuple of (issues, suggestions, followed_practices)
        """
        issues = []
        suggestions = []
        followed_practices = []

        try:
            if code_type == CodeType.CDS_VIEW:
                # Check for root view entity usage
                if 'define root view entity' in code:
                    followed_practices.append("Using 'root view entity' for main entity")

                # Check for proper select from usage
                if 'as select from' in code:
                    followed_practices.append("Using proper 'as select from' syntax")

                # Check for associations
                if 'association' in code:
                    followed_practices.append("Using associations for data relationships")

                # Check for value help
                if '@Consumption.valueHelpDefinition' in code or '@ObjectModel.foreignKey' in code:
                    followed_practices.append("Implementing value help for user input")

                # Check for search support
                if '@Search.searchable' in code:
                    followed_practices.append("Enabling search functionality")

                # Suggest using semantic key
                if '@ObjectModel.semanticKey' not in code and 'ZC_' in code:
                    suggestions.append("Consider adding @ObjectModel.semanticKey for better user experience")

                # Check for transactional processing
                if '@ObjectModel.transactional.draft' in code or 'draft' in code.lower():
                    followed_practices.append("Using draft for transactional processing")

            elif code_type == CodeType.BEHAVIOR_DEFINITION:
                # Check for strict mode
                if 'strict' in code:
                    followed_practices.append("Using strict mode for behavior definition")
                else:
                    issues.append(ValidationIssue(
                        severity=Severity.WARNING,
                        message="Behavior definition should use strict mode",
                        category="best_practices",
                        suggestion="Add 'strict ( 2 );' to enable strict mode"
                    ))

                # Check for ETag
                if 'etag master' in code:
                    followed_practices.append("Using ETag for optimistic concurrency control")

                # Check for lock master
                if 'lock master' in code:
                    followed_practices.append("Implementing lock master for concurrent access")

                # Check for authorization
                if 'authorization master' in code:
                    followed_practices.append("Implementing authorization checks")

                # Check for field controls
                if 'field ( readonly' in code or 'field ( mandatory' in code:
                    followed_practices.append("Using field controls for data integrity")

                # Suggest validations
                if 'validation' not in code:
                    suggestions.append("Consider adding validations for data quality")

                # Suggest determinations
                if 'determination' not in code:
                    suggestions.append("Consider adding determinations for automatic field population")

            elif code_type == CodeType.SERVICE_DEFINITION:
                # Check for expose usage
                if 'expose' in code:
                    followed_practices.append("Using expose to publish entities")

                # Check for alias usage
                if ' as ' in code:
                    followed_practices.append("Using aliases for user-friendly entity names")

            elif code_type == CodeType.SERVICE_BINDING:
                # Check for binding type
                if 'binding type:' in code:
                    followed_practices.append("Specifying explicit binding type")

                # Check for app type (for UI bindings)
                if 'app type:' in code:
                    followed_practices.append("Specifying Fiori app type for better UX")

        except Exception as e:
            logger.error(f"Error checking best practices: {str(e)}")

        return issues, suggestions, followed_practices

    def calculate_quality_score(
        self,
        issues: List[ValidationIssue],
        code: str,
        code_type: CodeType
    ) -> float:
        """
        Calculate code quality score based on issues found.

        Args:
            issues: List of validation issues
            code: The code being validated
            code_type: Type of code

        Returns:
            Quality score from 0-100
        """
        # Start with perfect score
        score = 100.0

        # Deduct points based on severity
        for issue in issues:
            if issue.severity == Severity.ERROR:
                score -= 10.0
            elif issue.severity == Severity.WARNING:
                score -= 5.0
            elif issue.severity == Severity.INFO:
                score -= 2.0

        # Bonus points for code characteristics
        if '@EndUserText.label' in code:
            score += 2.0

        if code_type == CodeType.CDS_VIEW:
            if 'association' in code:
                score += 3.0
            if '@Search.searchable' in code:
                score += 2.0

        if code_type == CodeType.BEHAVIOR_DEFINITION:
            if 'strict' in code:
                score += 5.0
            if 'etag master' in code:
                score += 3.0

        # Ensure score is within bounds
        score = max(0.0, min(100.0, score))

        return score

    # Helper methods

    def _is_camel_case(self, text: str) -> bool:
        """Check if text is in CamelCase."""
        if not text:
            return False

        # Should start with uppercase
        if not text[0].isupper():
            return False

        # Should not contain underscores (except for prefixes)
        if '_' in text[3:]:  # Allow underscore in first 3 chars for prefixes
            return False

        return True

    def _to_camel_case(self, text: str) -> str:
        """Convert text to CamelCase."""
        # Split by underscore or space
        parts = re.split(r'[_\s]+', text.lower())
        return ''.join(word.capitalize() for word in parts if word)

    def _calculate_statistics(
        self,
        code: str,
        issues: List[ValidationIssue],
        code_type: CodeType
    ) -> Dict[str, Any]:
        """Calculate code statistics."""
        stats = {
            "total_lines": len(code.split('\n')),
            "total_issues": len(issues),
            "errors": sum(1 for i in issues if i.severity == Severity.ERROR),
            "warnings": sum(1 for i in issues if i.severity == Severity.WARNING),
            "info": sum(1 for i in issues if i.severity == Severity.INFO),
            "code_type": code_type.value
        }

        # Code-specific statistics
        if code_type == CodeType.CDS_VIEW:
            stats["field_count"] = len(re.findall(r'\w+\s+as\s+\w+', code))
            stats["association_count"] = len(re.findall(r'association\s+\[', code))
            stats["annotation_count"] = len(re.findall(r'@\w+', code))

        elif code_type == CodeType.BEHAVIOR_DEFINITION:
            stats["validation_count"] = len(re.findall(r'validation\s+\w+', code))
            stats["determination_count"] = len(re.findall(r'determination\s+\w+', code))
            stats["action_count"] = len(re.findall(r'action\s+\w+', code))

        return stats
