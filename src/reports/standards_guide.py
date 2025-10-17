"""
Standards Guide Compiler for SAP RAP Pattern Analysis

This module provides functionality to compile comprehensive standards guides
by combining official SAP patterns, custom project patterns, and Fiori patterns
into a unified reference document.
"""

from typing import Dict, List, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class StandardsGuideCompiler:
    """Compiler for comprehensive SAP RAP standards guides."""
    
    def __init__(self):
        """Initialize the Standards Guide Compiler."""
        self.logger = logger
    
    def compile_guide(
        self,
        official_patterns: Optional[Dict] = None,
        custom_patterns: Optional[Dict] = None,
        fiori_patterns: Optional[Dict] = None,
        output_format: str = "markdown"
    ) -> str:
        """
        Compile a comprehensive standards guide from multiple pattern sources.
        
        Combines official SAP patterns, custom project patterns, and Fiori UI patterns
        into a unified standards document with naming conventions, pattern catalogs,
        best practices, and anti-patterns.
        
        Args:
            official_patterns: Analysis results from official SAP RAP repositories
            custom_patterns: Analysis results from custom project repositories
            fiori_patterns: Analysis results from Fiori showcase repositories
            output_format: Output format ("markdown" or "json")
            
        Returns:
            Compiled standards guide in the specified format
        """
        try:
            if output_format == "json":
                return self._compile_guide_json(official_patterns, custom_patterns, fiori_patterns)
            else:
                return self._compile_guide_markdown(official_patterns, custom_patterns, fiori_patterns)
                
        except Exception as e:
            self.logger.error(f"Error compiling standards guide: {str(e)}")
            return f"# Error Compiling Standards Guide\n\n{str(e)}"

    def _compile_guide_markdown(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict],
        fiori_patterns: Optional[Dict]
    ) -> str:
        """Compile guide in markdown format."""
        sections = []
        
        # Header
        sections.append(self._generate_guide_header())
        
        # Table of Contents
        sections.append(self._generate_table_of_contents(official_patterns, custom_patterns, fiori_patterns))
        
        # Executive Summary
        sections.append(self._generate_executive_summary(official_patterns, custom_patterns, fiori_patterns))
        
        # Naming Conventions Section
        sections.append(self.create_naming_conventions_section(official_patterns, custom_patterns))
        
        # Pattern Catalog Section
        sections.append(self.create_pattern_catalog(official_patterns, custom_patterns, fiori_patterns))
        
        # Best Practices Section
        sections.append(self.highlight_best_practices(official_patterns, custom_patterns, fiori_patterns))
        
        # Anti-Patterns Section
        sections.append(self._highlight_anti_patterns(official_patterns, custom_patterns))
        
        # Implementation Guidelines
        sections.append(self._generate_implementation_guidelines(official_patterns, custom_patterns, fiori_patterns))
        
        # Footer
        sections.append(self._generate_guide_footer())
        
        return "\n\n".join(sections)
    
    def _compile_guide_json(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict],
        fiori_patterns: Optional[Dict]
    ) -> str:
        """Compile guide in JSON format."""
        import json
        
        guide_data = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "version": "1.0",
                "sources": {
                    "official": official_patterns is not None,
                    "custom": custom_patterns is not None,
                    "fiori": fiori_patterns is not None
                }
            },
            "naming_conventions": self._extract_naming_conventions_data(official_patterns, custom_patterns),
            "pattern_catalog": self._extract_pattern_catalog_data(official_patterns, custom_patterns, fiori_patterns),
            "best_practices": self._extract_best_practices_data(official_patterns, custom_patterns, fiori_patterns),
            "anti_patterns": self._extract_anti_patterns_data(official_patterns, custom_patterns)
        }
        
        return json.dumps(guide_data, indent=2)

    def create_naming_conventions_section(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict]
    ) -> str:
        """
        Create a comprehensive naming conventions section.
        
        Analyzes naming patterns from official and custom sources to establish
        recommended naming conventions for entities, views, fields, and other artifacts.
        
        Args:
            official_patterns: Official SAP pattern analysis results
            custom_patterns: Custom project pattern analysis results
            
        Returns:
            Markdown formatted naming conventions section
        """
        section = ["## Naming Conventions", ""]
        
        # Get naming convention data from both sources
        official_naming = official_patterns.get("naming_conventions", {}) if official_patterns else {}
        custom_naming = custom_patterns.get("naming_conventions", {}) if custom_patterns else {}
        
        # Entity Naming Conventions
        section.append("### Entity Naming Conventions")
        section.append("")
        
        if official_naming:
            official_prefix = official_naming.get("entity_prefix", "unknown")
            section.append(f"**Official SAP Pattern:** `{official_prefix}`")
            section.append("")
            
            entity_patterns = official_naming.get("entity_patterns", {})
            if entity_patterns.get("patterns"):
                section.append("**Common Patterns:**")
                section.append("")
                for pattern_name, pattern_data in list(entity_patterns["patterns"].items())[:5]:
                    count = pattern_data.get("count", 0)
                    examples = pattern_data.get("examples", [])
                    section.append(f"- **{pattern_name}** ({count} occurrences)")
                    if examples:
                        section.append(f"  - Examples: `{', '.join(examples[:3])}`")
                section.append("")
        
        if custom_naming:
            custom_prefix = custom_naming.get("entity_prefix", "unknown")
            consistency = custom_naming.get("consistency_score", 0.0)
            section.append(f"**Your Project Pattern:** `{custom_prefix}` (consistency: {consistency:.0%})")
            section.append("")
            
            if consistency < 0.8:
                section.append("⚠️ **Recommendation:** Your project shows inconsistent entity naming. "
                             "Consider standardizing on a single pattern.")
                section.append("")
        
        # Recommended Standard
        section.append("**Recommended Standard:**")
        section.append("")
        section.append("- **Interface Views:** Use `ZI_` prefix for custom interface views (e.g., `ZI_TravelData`)")
        section.append("- **Consumption Views:** Use `ZC_` prefix for custom consumption views (e.g., `ZC_TravelList`)")
        section.append("- **Projection Views:** Use `ZP_` prefix for custom projection views (e.g., `ZP_TravelDetails`)")
        section.append("- **Entity Names:** Use PascalCase after the prefix (e.g., `ZI_SalesOrder`, not `ZI_SALES_ORDER`)")
        section.append("")
        
        # View Type Naming
        section.append("### View Type Naming")
        section.append("")
        
        view_naming = official_naming.get("view_naming_details", {}) if official_naming else {}
        if view_naming:
            convention = view_naming.get("convention", "unknown")
            consistency = view_naming.get("consistency", 0.0)
            section.append(f"**Official Pattern:** {convention} (consistency: {consistency:.0%})")
            section.append("")
        
        section.append("**Guidelines:**")
        section.append("")
        section.append("- Interface views (`I_*` or `ZI_*`) should be used for basic data access and business logic")
        section.append("- Consumption views (`C_*` or `ZC_*`) should be used for UI consumption with annotations")
        section.append("- Ensure view prefix matches the view's purpose and layer in the architecture")
        section.append("")
        
        # Field Naming Conventions
        section.append("### Field Naming Conventions")
        section.append("")
        
        official_field = official_naming.get("field_patterns", {}) if official_naming else {}
        custom_field = custom_naming.get("field_patterns", {}) if custom_naming else {}
        
        if official_field:
            dominant = official_field.get("dominant_pattern", "unknown")
            section.append(f"**Official SAP Pattern:** `{dominant}`")
            section.append("")
        
        if custom_field:
            dominant = custom_field.get("dominant_pattern", "unknown")
            consistency = custom_field.get("consistency", 0.0)
            section.append(f"**Your Project Pattern:** `{dominant}` (consistency: {consistency:.0%})")
            section.append("")
        
        section.append("**Recommended Standard:**")
        section.append("")
        section.append("- Use **PascalCase** for all field names (e.g., `TravelID`, `CustomerName`, `TotalAmount`)")
        section.append("- Key fields should clearly indicate their purpose (e.g., `TravelID`, not just `ID`)")
        section.append("- Association fields should start with underscore (e.g., `_Customer`, `_Agency`)")
        section.append("- Avoid abbreviations unless they are well-known (e.g., `ID` is acceptable, but avoid `Cust` for `Customer`)")
        section.append("")
        
        # Consistency Summary
        if custom_naming:
            overall_consistency = custom_naming.get("consistency_score", 0.0)
            section.append("### Your Project Consistency Score")
            section.append("")
            section.append(f"**Overall Consistency:** {overall_consistency:.0%}")
            section.append("")
            
            if overall_consistency >= 0.9:
                section.append("✅ Excellent! Your project follows consistent naming conventions.")
            elif overall_consistency >= 0.7:
                section.append("✓ Good consistency, but there's room for improvement.")
            elif overall_consistency >= 0.5:
                section.append("⚠️ Moderate consistency. Consider reviewing and standardizing naming patterns.")
            else:
                section.append("❌ Low consistency. Strongly recommend establishing naming standards.")
            section.append("")
            
            recommendations = custom_naming.get("recommendations", [])
            if recommendations:
                section.append("**Recommendations:**")
                section.append("")
                for rec in recommendations:
                    section.append(f"- {rec}")
                section.append("")
        
        return "\n".join(section)

    def create_pattern_catalog(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict],
        fiori_patterns: Optional[Dict]
    ) -> str:
        """
        Create a comprehensive catalog of detected patterns.
        
        Organizes patterns by category (CDS, Behavior, UI) and provides
        examples and usage guidelines for each pattern type.
        
        Args:
            official_patterns: Official SAP pattern analysis results
            custom_patterns: Custom project pattern analysis results
            fiori_patterns: Fiori showcase pattern analysis results
            
        Returns:
            Markdown formatted pattern catalog section
        """
        section = ["## Pattern Catalog", ""]
        
        section.append("This catalog documents common patterns found in SAP RAP development, "
                      "organized by artifact type.")
        section.append("")
        
        # CDS View Patterns
        section.append("### CDS View Patterns")
        section.append("")
        
        cds_patterns = self._collect_cds_patterns(official_patterns, custom_patterns)
        if cds_patterns:
            section.extend(self._format_cds_pattern_catalog(cds_patterns))
        else:
            section.append("No CDS patterns available.")
            section.append("")
        
        # Behavior Definition Patterns
        section.append("### Behavior Definition Patterns")
        section.append("")
        
        behavior_patterns = self._collect_behavior_patterns(official_patterns, custom_patterns)
        if behavior_patterns:
            section.extend(self._format_behavior_pattern_catalog(behavior_patterns))
        else:
            section.append("No behavior patterns available.")
            section.append("")
        
        # UI Annotation Patterns
        section.append("### UI Annotation Patterns")
        section.append("")
        
        ui_patterns = self._collect_ui_patterns(official_patterns, custom_patterns, fiori_patterns)
        if ui_patterns:
            section.extend(self._format_ui_pattern_catalog(ui_patterns))
        else:
            section.append("No UI patterns available.")
            section.append("")
        
        return "\n".join(section)

    def highlight_best_practices(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict],
        fiori_patterns: Optional[Dict]
    ) -> str:
        """
        Highlight best practices derived from pattern analysis.
        
        Identifies and documents best practices based on official SAP patterns
        and successful custom implementations.
        
        Args:
            official_patterns: Official SAP pattern analysis results
            custom_patterns: Custom project pattern analysis results
            fiori_patterns: Fiori showcase pattern analysis results
            
        Returns:
            Markdown formatted best practices section
        """
        section = ["## Best Practices", ""]
        
        section.append("These best practices are derived from official SAP RAP patterns "
                      "and successful project implementations.")
        section.append("")
        
        # CDS View Best Practices
        section.append("### CDS View Development")
        section.append("")
        section.append("1. **Use Appropriate View Types**")
        section.append("   - Use interface views (`I_*`) for data access and business logic")
        section.append("   - Use consumption views (`C_*`) for UI-specific projections with annotations")
        section.append("   - Keep interface views free of UI-specific annotations")
        section.append("")
        
        section.append("2. **Annotation Organization**")
        section.append("   - Place metadata annotations at the view level (e.g., `@EndUserText.label`)")
        section.append("   - Use `@AccessControl.authorizationCheck` for all views")
        section.append("   - Group related annotations together for readability")
        section.append("")
        
        section.append("3. **Association Management**")
        section.append("   - Define associations in interface views and expose them in consumption views")
        section.append("   - Use meaningful aliases starting with underscore (e.g., `_Customer`, `_Product`)")
        section.append("   - Specify appropriate cardinality (`[0..1]`, `[1]`, `[0..*]`)")
        section.append("   - Always define ON conditions explicitly")
        section.append("")
        
        section.append("4. **Field Selection**")
        section.append("   - Only expose fields that are needed by consumers")
        section.append("   - Use meaningful field aliases in PascalCase")
        section.append("   - Mark key fields explicitly with `key` keyword")
        section.append("   - Include associations in the projection list when needed")
        section.append("")
        
        # Behavior Definition Best Practices
        section.append("### Behavior Definition Development")
        section.append("")
        section.append("1. **Choose Appropriate Behavior Type**")
        section.append("   - Use `managed` for standard CRUD operations with draft support")
        section.append("   - Use `unmanaged` only when you need full control over data persistence")
        section.append("   - Implement behavior in dedicated behavior implementation classes")
        section.append("")
        
        section.append("2. **Action Design**")
        section.append("   - Use descriptive action names that indicate their purpose")
        section.append("   - Mark internal actions with `internal` keyword")
        section.append("   - Use factory actions for entity creation with specific logic")
        section.append("   - Document action parameters and return values")
        section.append("")
        
        section.append("3. **Validation Strategy**")
        section.append("   - Implement validations for business rule enforcement")
        section.append("   - Use `on save` for validations that should run before persistence")
        section.append("   - Provide clear, user-friendly validation messages")
        section.append("   - Validate related fields together when dependencies exist")
        section.append("")
        
        section.append("4. **Determination Usage**")
        section.append("   - Use determinations for automatic field value calculation")
        section.append("   - Trigger determinations `on modify` or `on save` as appropriate")
        section.append("   - Keep determination logic focused and single-purpose")
        section.append("")
        
        # UI Annotation Best Practices
        section.append("### UI Annotation Development")
        section.append("")
        section.append("1. **List Report Design**")
        section.append("   - Use `@UI.lineItem` for defining columns in list reports")
        section.append("   - Set appropriate `position` values for column ordering")
        section.append("   - Use `importance` to control responsive behavior (#HIGH, #MEDIUM, #LOW)")
        section.append("   - Include key fields and most relevant information")
        section.append("")
        
        section.append("2. **Object Page Layout**")
        section.append("   - Use `@UI.fieldGroup` to organize fields into logical sections")
        section.append("   - Define `@UI.facet` to structure the object page layout")
        section.append("   - Use `@UI.headerInfo` for object page header configuration")
        section.append("   - Group related fields using qualifiers")
        section.append("")
        
        section.append("3. **Metadata Extensions**")
        section.append("   - Separate UI annotations into metadata extensions when possible")
        section.append("   - Use `@Metadata.layer` to support layering and extensibility")
        section.append("   - Keep consumption views clean by moving annotations to extensions")
        section.append("")
        
        section.append("4. **User Experience**")
        section.append("   - Provide meaningful labels using `@EndUserText.label`")
        section.append("   - Use semantic annotations for better UI rendering (e.g., `@Semantics.amount`)")
        section.append("   - Configure search and filter capabilities appropriately")
        section.append("   - Test responsive behavior on different screen sizes")
        section.append("")
        
        # General Best Practices
        section.append("### General Development Practices")
        section.append("")
        section.append("1. **Code Organization**")
        section.append("   - Follow a consistent package structure")
        section.append("   - Group related artifacts together (views, behaviors, services)")
        section.append("   - Use meaningful names that reflect business concepts")
        section.append("")
        
        section.append("2. **Documentation**")
        section.append("   - Add `@EndUserText.label` to all views and fields")
        section.append("   - Document complex business logic in comments")
        section.append("   - Maintain a project-level naming convention guide")
        section.append("")
        
        section.append("3. **Performance**")
        section.append("   - Avoid unnecessary associations in projections")
        section.append("   - Use appropriate WHERE clauses for data filtering")
        section.append("   - Consider using virtual elements for calculated fields")
        section.append("   - Test with realistic data volumes")
        section.append("")
        
        section.append("4. **Maintainability**")
        section.append("   - Keep views focused and single-purpose")
        section.append("   - Reuse interface views across multiple consumption views")
        section.append("   - Follow the separation of concerns principle")
        section.append("   - Regularly review and refactor code")
        section.append("")
        
        return "\n".join(section)

    def _highlight_anti_patterns(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict]
    ) -> str:
        """
        Highlight common anti-patterns to avoid.
        
        Args:
            official_patterns: Official SAP pattern analysis results
            custom_patterns: Custom project pattern analysis results
            
        Returns:
            Markdown formatted anti-patterns section
        """
        section = ["## Anti-Patterns to Avoid", ""]
        
        section.append("These are common mistakes and anti-patterns that should be avoided "
                      "in SAP RAP development.")
        section.append("")
        
        # Naming Anti-Patterns
        section.append("### Naming Anti-Patterns")
        section.append("")
        section.append("❌ **Inconsistent Prefixes**")
        section.append("   - Don't mix different prefix styles (e.g., `ZI_Entity` and `Z_I_Entity`)")
        section.append("   - Avoid using both `Z` and custom namespace prefixes inconsistently")
        section.append("")
        
        section.append("❌ **Unclear Abbreviations**")
        section.append("   - Avoid cryptic abbreviations (e.g., `Cst` instead of `Customer`)")
        section.append("   - Don't use single-letter field names except for well-known cases")
        section.append("")
        
        section.append("❌ **Mismatched View Type and Prefix**")
        section.append("   - Don't use `I_` prefix for consumption views or vice versa")
        section.append("   - Ensure view prefix matches its architectural layer")
        section.append("")
        
        # CDS Anti-Patterns
        section.append("### CDS View Anti-Patterns")
        section.append("")
        section.append("❌ **UI Annotations in Interface Views**")
        section.append("   - Don't add `@UI.*` annotations to interface views")
        section.append("   - Keep interface views UI-agnostic")
        section.append("")
        
        section.append("❌ **Exposing All Fields**")
        section.append("   - Don't expose unnecessary fields in consumption views")
        section.append("   - Only project fields that are actually needed")
        section.append("")
        
        section.append("❌ **Missing Access Control**")
        section.append("   - Never omit `@AccessControl.authorizationCheck`")
        section.append("   - Always implement proper authorization checks")
        section.append("")
        
        section.append("❌ **Undefined Association Cardinality**")
        section.append("   - Always specify cardinality explicitly")
        section.append("   - Don't rely on default cardinality assumptions")
        section.append("")
        
        # Behavior Anti-Patterns
        section.append("### Behavior Definition Anti-Patterns")
        section.append("")
        section.append("❌ **Overusing Unmanaged Behavior**")
        section.append("   - Don't use unmanaged behavior unless absolutely necessary")
        section.append("   - Managed behavior provides better framework support")
        section.append("")
        
        section.append("❌ **Complex Validation Logic**")
        section.append("   - Don't put complex business logic directly in validations")
        section.append("   - Extract complex logic to separate methods or classes")
        section.append("")
        
        section.append("❌ **Missing Error Messages**")
        section.append("   - Don't fail validations without clear error messages")
        section.append("   - Always provide user-friendly feedback")
        section.append("")
        
        section.append("❌ **Action Overload**")
        section.append("   - Don't create too many actions for a single entity")
        section.append("   - Consider if standard operations can be used instead")
        section.append("")
        
        # UI Annotation Anti-Patterns
        section.append("### UI Annotation Anti-Patterns")
        section.append("")
        section.append("❌ **Hardcoded Position Values**")
        section.append("   - Don't use arbitrary position numbers without gaps")
        section.append("   - Use increments of 10 to allow for future insertions")
        section.append("")
        
        section.append("❌ **Missing Labels**")
        section.append("   - Don't leave fields without `@EndUserText.label`")
        section.append("   - Always provide user-friendly labels")
        section.append("")
        
        section.append("❌ **Overusing High Importance**")
        section.append("   - Don't mark all fields as `#HIGH` importance")
        section.append("   - Use importance levels strategically for responsive design")
        section.append("")
        
        section.append("❌ **Inconsistent Grouping**")
        section.append("   - Don't mix different grouping strategies")
        section.append("   - Use consistent qualifier naming across field groups")
        section.append("")
        
        # Detect project-specific anti-patterns
        if custom_patterns:
            custom_naming = custom_patterns.get("naming_conventions", {})
            consistency = custom_naming.get("consistency_score", 1.0)
            
            if consistency < 0.7:
                section.append("### Detected Issues in Your Project")
                section.append("")
                section.append("⚠️ **Low Naming Consistency Detected**")
                section.append(f"   - Your project has a consistency score of {consistency:.0%}")
                section.append("   - Review and standardize naming conventions across all artifacts")
                section.append("")
                
                recommendations = custom_naming.get("recommendations", [])
                if recommendations:
                    section.append("**Specific Recommendations:**")
                    for rec in recommendations[:5]:
                        section.append(f"   - {rec}")
                    section.append("")
        
        return "\n".join(section)

    def _generate_guide_header(self) -> str:
        """Generate the guide header."""
        header = [
            "# SAP RAP Development Standards Guide",
            "",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "This comprehensive guide documents SAP RAP (RESTful ABAP Programming) development standards, "
            "patterns, and best practices. It combines insights from official SAP patterns, custom project "
            "implementations, and Fiori UI patterns to provide a complete reference for development teams.",
            ""
        ]
        return "\n".join(header)
    
    def _generate_table_of_contents(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict],
        fiori_patterns: Optional[Dict]
    ) -> str:
        """Generate table of contents."""
        toc = [
            "## Table of Contents",
            "",
            "1. [Executive Summary](#executive-summary)",
            "2. [Naming Conventions](#naming-conventions)",
            "   - Entity Naming Conventions",
            "   - View Type Naming",
            "   - Field Naming Conventions",
            "3. [Pattern Catalog](#pattern-catalog)",
            "   - CDS View Patterns",
            "   - Behavior Definition Patterns",
            "   - UI Annotation Patterns",
            "4. [Best Practices](#best-practices)",
            "   - CDS View Development",
            "   - Behavior Definition Development",
            "   - UI Annotation Development",
            "   - General Development Practices",
            "5. [Anti-Patterns to Avoid](#anti-patterns-to-avoid)",
            "6. [Implementation Guidelines](#implementation-guidelines)",
            ""
        ]
        return "\n".join(toc)
    
    def _generate_executive_summary(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict],
        fiori_patterns: Optional[Dict]
    ) -> str:
        """Generate executive summary."""
        section = ["## Executive Summary", ""]
        
        # Count available sources
        sources = []
        if official_patterns:
            sources.append("official SAP RAP patterns")
        if custom_patterns:
            sources.append("custom project analysis")
        if fiori_patterns:
            sources.append("Fiori UI patterns")
        
        if sources:
            section.append(f"This guide is based on analysis of {', '.join(sources)}.")
        else:
            section.append("This guide provides general SAP RAP development standards.")
        section.append("")
        
        # Summary statistics
        section.append("### Analysis Summary")
        section.append("")
        
        if official_patterns:
            summary = official_patterns.get("summary", {})
            section.append("**Official SAP Patterns:**")
            section.append(f"- Total files analyzed: {summary.get('total_files', 0)}")
            section.append(f"- CDS views: {summary.get('cds_count', 0)}")
            section.append(f"- Behavior definitions: {summary.get('behavior_count', 0)}")
            section.append("")
        
        if custom_patterns:
            summary = custom_patterns.get("summary", {})
            naming = custom_patterns.get("naming_conventions", {})
            consistency = naming.get("consistency_score", 0.0)
            
            section.append("**Your Project:**")
            section.append(f"- Total files analyzed: {summary.get('total_files', 0)}")
            section.append(f"- CDS views: {summary.get('cds_count', 0)}")
            section.append(f"- Behavior definitions: {summary.get('behavior_count', 0)}")
            section.append(f"- Naming consistency: {consistency:.0%}")
            section.append("")
        
        if fiori_patterns:
            ui_patterns = fiori_patterns.get("ui_patterns", {})
            total_ui = sum(len(patterns) for patterns in ui_patterns.values() if isinstance(patterns, list))
            section.append("**Fiori UI Patterns:**")
            section.append(f"- Total UI patterns: {total_ui}")
            section.append("")
        
        # Key recommendations
        section.append("### Key Recommendations")
        section.append("")
        
        if custom_patterns:
            naming = custom_patterns.get("naming_conventions", {})
            consistency = naming.get("consistency_score", 0.0)
            
            if consistency < 0.7:
                section.append("🔴 **High Priority:** Improve naming consistency across your project")
            elif consistency < 0.9:
                section.append("🟡 **Medium Priority:** Fine-tune naming conventions for better consistency")
            else:
                section.append("🟢 **Good:** Your project follows consistent naming conventions")
            section.append("")
        
        section.append("- Follow SAP standard naming conventions (I_*, C_*, Z prefix for custom)")
        section.append("- Use PascalCase for entity and field names")
        section.append("- Separate UI concerns into consumption views and metadata extensions")
        section.append("- Implement proper authorization checks on all views")
        section.append("- Use managed behavior for standard CRUD operations")
        section.append("")
        
        return "\n".join(section)

    def _generate_implementation_guidelines(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict],
        fiori_patterns: Optional[Dict]
    ) -> str:
        """Generate implementation guidelines section."""
        section = ["## Implementation Guidelines", ""]
        
        section.append("### Getting Started with RAP Development")
        section.append("")
        section.append("1. **Plan Your Data Model**")
        section.append("   - Identify business entities and their relationships")
        section.append("   - Define key fields and associations")
        section.append("   - Consider authorization requirements early")
        section.append("")
        
        section.append("2. **Create Interface Views**")
        section.append("   - Start with basic interface views (I_* or ZI_*)")
        section.append("   - Define associations to related entities")
        section.append("   - Add semantic and metadata annotations")
        section.append("   - Implement authorization checks")
        section.append("")
        
        section.append("3. **Define Behavior**")
        section.append("   - Choose managed or unmanaged behavior")
        section.append("   - Define standard operations (create, update, delete)")
        section.append("   - Add validations and determinations")
        section.append("   - Implement custom actions if needed")
        section.append("")
        
        section.append("4. **Create Consumption Views**")
        section.append("   - Project interface views for UI consumption")
        section.append("   - Add UI annotations for Fiori Elements")
        section.append("   - Consider using metadata extensions")
        section.append("   - Test with Fiori Elements preview")
        section.append("")
        
        section.append("5. **Expose as Service**")
        section.append("   - Create service definition")
        section.append("   - Create service binding (OData V2 or V4)")
        section.append("   - Test with service preview")
        section.append("   - Document API for consumers")
        section.append("")
        
        section.append("### Development Workflow")
        section.append("")
        section.append("```")
        section.append("1. Define database table (if needed)")
        section.append("2. Create interface view (ZI_*)")
        section.append("3. Create behavior definition")
        section.append("4. Implement behavior class")
        section.append("5. Create consumption view (ZC_*)")
        section.append("6. Add UI annotations")
        section.append("7. Create service definition")
        section.append("8. Create service binding")
        section.append("9. Test and refine")
        section.append("```")
        section.append("")
        
        section.append("### Testing Strategy")
        section.append("")
        section.append("- **Unit Testing:** Test behavior implementation methods")
        section.append("- **Integration Testing:** Test service endpoints with OData requests")
        section.append("- **UI Testing:** Test Fiori Elements app with preview")
        section.append("- **Authorization Testing:** Verify access control works correctly")
        section.append("- **Performance Testing:** Test with realistic data volumes")
        section.append("")
        
        section.append("### Code Review Checklist")
        section.append("")
        section.append("- [ ] Naming conventions followed consistently")
        section.append("- [ ] All views have `@AccessControl.authorizationCheck`")
        section.append("- [ ] UI annotations only in consumption views/metadata extensions")
        section.append("- [ ] Associations have explicit cardinality and ON conditions")
        section.append("- [ ] Key fields are marked with `key` keyword")
        section.append("- [ ] All fields have meaningful labels")
        section.append("- [ ] Validations provide clear error messages")
        section.append("- [ ] Code is documented with comments where needed")
        section.append("- [ ] No hardcoded values (use constants or configuration)")
        section.append("- [ ] Performance considerations addressed")
        section.append("")
        
        return "\n".join(section)
    
    def _generate_guide_footer(self) -> str:
        """Generate guide footer."""
        footer = [
            "---",
            "",
            "## Additional Resources",
            "",
            "- [SAP RAP Documentation](https://help.sap.com/docs/abap-cloud/abap-rap)",
            "- [ABAP RESTful Application Programming Model](https://community.sap.com/topics/abap)",
            "- [Fiori Elements Documentation](https://ui5.sap.com/)",
            "",
            "---",
            "",
            "*This guide was automatically generated by SAP RAP Pattern Analyzer*",
            "",
            f"*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"
        ]
        return "\n".join(footer)

    def _collect_cds_patterns(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict]
    ) -> Dict:
        """Collect CDS patterns from all sources."""
        patterns = {
            "view_types": {},
            "common_annotations": {},
            "association_patterns": [],
            "examples": []
        }
        
        # Collect from official patterns
        if official_patterns and official_patterns.get("cds_patterns"):
            for cds in official_patterns["cds_patterns"]:
                view_type = cds.get("view_type", "unknown")
                patterns["view_types"][view_type] = patterns["view_types"].get(view_type, 0) + 1
                
                # Collect annotations
                for ann in cds.get("annotations", []):
                    ann_name = ann.get("name", "")
                    if ann_name:
                        patterns["common_annotations"][ann_name] = patterns["common_annotations"].get(ann_name, 0) + 1
                
                # Collect association patterns
                if cds.get("associations"):
                    patterns["association_patterns"].append({
                        "entity": cds.get("entity_name"),
                        "count": len(cds["associations"]),
                        "examples": cds["associations"][:2]
                    })
                
                # Add as example if it has good patterns
                if len(cds.get("annotations", [])) > 3 and cds.get("associations"):
                    patterns["examples"].append(cds)
        
        # Collect from custom patterns
        if custom_patterns and custom_patterns.get("cds_patterns"):
            for cds in custom_patterns["cds_patterns"]:
                view_type = cds.get("view_type", "unknown")
                patterns["view_types"][view_type] = patterns["view_types"].get(view_type, 0) + 1
        
        return patterns
    
    def _collect_behavior_patterns(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict]
    ) -> Dict:
        """Collect behavior patterns from all sources."""
        patterns = {
            "behavior_types": {},
            "common_features": {},
            "action_patterns": [],
            "validation_patterns": [],
            "examples": []
        }
        
        # Collect from official patterns
        if official_patterns and official_patterns.get("behavior_patterns"):
            for behavior in official_patterns["behavior_patterns"]:
                behavior_type = behavior.get("behavior_type", "unknown")
                patterns["behavior_types"][behavior_type] = patterns["behavior_types"].get(behavior_type, 0) + 1
                
                # Collect features
                for feature in behavior.get("features", []):
                    patterns["common_features"][feature] = patterns["common_features"].get(feature, 0) + 1
                
                # Collect action patterns
                if behavior.get("actions"):
                    patterns["action_patterns"].append({
                        "entity": behavior.get("entity_name"),
                        "count": len(behavior["actions"]),
                        "examples": behavior["actions"][:3]
                    })
                
                # Collect validation patterns
                if behavior.get("validations"):
                    patterns["validation_patterns"].append({
                        "entity": behavior.get("entity_name"),
                        "count": len(behavior["validations"]),
                        "examples": behavior["validations"][:2]
                    })
                
                # Add as example
                if behavior.get("actions") or behavior.get("validations"):
                    patterns["examples"].append(behavior)
        
        # Collect from custom patterns
        if custom_patterns and custom_patterns.get("behavior_patterns"):
            for behavior in custom_patterns["behavior_patterns"]:
                behavior_type = behavior.get("behavior_type", "unknown")
                patterns["behavior_types"][behavior_type] = patterns["behavior_types"].get(behavior_type, 0) + 1
        
        return patterns
    
    def _collect_ui_patterns(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict],
        fiori_patterns: Optional[Dict]
    ) -> Dict:
        """Collect UI patterns from all sources."""
        patterns = {
            "annotation_types": {},
            "line_item_patterns": [],
            "field_group_patterns": [],
            "facet_patterns": [],
            "examples": []
        }
        
        # Collect from all sources
        all_sources = []
        if official_patterns and official_patterns.get("ui_patterns"):
            all_sources.extend(official_patterns["ui_patterns"])
        if custom_patterns and custom_patterns.get("ui_patterns"):
            all_sources.extend(custom_patterns["ui_patterns"])
        if fiori_patterns and fiori_patterns.get("ui_patterns"):
            # Fiori patterns might have different structure
            for pattern_type, pattern_list in fiori_patterns["ui_patterns"].items():
                if isinstance(pattern_list, list):
                    all_sources.extend(pattern_list)
        
        for ui in all_sources:
            # Count annotation types
            for pattern_type in ui.get("patterns", []):
                patterns["annotation_types"][pattern_type] = patterns["annotation_types"].get(pattern_type, 0) + 1
            
            # Collect line item patterns
            if ui.get("ui_line_items"):
                patterns["line_item_patterns"].append({
                    "entity": ui.get("entity_name"),
                    "count": len(ui["ui_line_items"]),
                    "examples": ui["ui_line_items"][:3]
                })
            
            # Collect field group patterns
            if ui.get("ui_field_groups"):
                patterns["field_group_patterns"].append({
                    "entity": ui.get("entity_name"),
                    "count": len(ui["ui_field_groups"]),
                    "examples": ui["ui_field_groups"][:3]
                })
            
            # Collect facet patterns
            if ui.get("ui_facets"):
                patterns["facet_patterns"].append({
                    "entity": ui.get("entity_name"),
                    "count": len(ui["ui_facets"]),
                    "examples": ui["ui_facets"][:2]
                })
            
            # Add as example
            if ui.get("ui_line_items") or ui.get("ui_field_groups"):
                patterns["examples"].append(ui)
        
        return patterns

    def _format_cds_pattern_catalog(self, patterns: Dict) -> List[str]:
        """Format CDS patterns for the catalog."""
        lines = []
        
        # View type distribution
        if patterns.get("view_types"):
            lines.append("**View Type Distribution:**")
            lines.append("")
            for view_type, count in sorted(patterns["view_types"].items(), key=lambda x: x[1], reverse=True):
                lines.append(f"- **{view_type}**: {count} views")
            lines.append("")
        
        # Common annotations
        if patterns.get("common_annotations"):
            lines.append("**Most Common Annotations:**")
            lines.append("")
            top_annotations = sorted(patterns["common_annotations"].items(), key=lambda x: x[1], reverse=True)[:10]
            for ann_name, count in top_annotations:
                lines.append(f"- `@{ann_name}` ({count} occurrences)")
            lines.append("")
        
        # Association patterns
        if patterns.get("association_patterns"):
            lines.append("**Association Usage:**")
            lines.append("")
            lines.append(f"Found associations in {len(patterns['association_patterns'])} views")
            lines.append("")
            
            # Show example
            if patterns["association_patterns"]:
                example = patterns["association_patterns"][0]
                lines.append("Example:")
                lines.append("```abap")
                for assoc in example.get("examples", [])[:2]:
                    cardinality = assoc.get("cardinality", "0..1")
                    target = assoc.get("target_entity", "Entity")
                    alias = assoc.get("alias", "_Association")
                    lines.append(f"association [{cardinality}] to {target} as {alias}")
                lines.append("```")
                lines.append("")
        
        # Example view
        if patterns.get("examples"):
            lines.append("**Example CDS View Pattern:**")
            lines.append("")
            example = patterns["examples"][0]
            entity_name = example.get("entity_name", "EntityName")
            view_type = example.get("view_type", "basic")
            lines.append(f"Entity: `{entity_name}` (Type: {view_type})")
            lines.append("")
            
            annotations = example.get("annotations", [])
            if annotations:
                lines.append("Key annotations:")
                for ann in annotations[:5]:
                    lines.append(f"- `@{ann.get('name')}`: {ann.get('value', '')[:50]}")
                lines.append("")
        
        return lines
    
    def _format_behavior_pattern_catalog(self, patterns: Dict) -> List[str]:
        """Format behavior patterns for the catalog."""
        lines = []
        
        # Behavior type distribution
        if patterns.get("behavior_types"):
            lines.append("**Behavior Type Distribution:**")
            lines.append("")
            for behavior_type, count in sorted(patterns["behavior_types"].items(), key=lambda x: x[1], reverse=True):
                lines.append(f"- **{behavior_type}**: {count} definitions")
            lines.append("")
        
        # Common features
        if patterns.get("common_features"):
            lines.append("**Common Features:**")
            lines.append("")
            top_features = sorted(patterns["common_features"].items(), key=lambda x: x[1], reverse=True)[:10]
            for feature, count in top_features:
                lines.append(f"- `{feature}` ({count} occurrences)")
            lines.append("")
        
        # Action patterns
        if patterns.get("action_patterns"):
            total_actions = sum(p["count"] for p in patterns["action_patterns"])
            lines.append(f"**Actions:** {total_actions} total actions across {len(patterns['action_patterns'])} entities")
            lines.append("")
            
            # Show example
            if patterns["action_patterns"]:
                example = patterns["action_patterns"][0]
                lines.append("Example actions:")
                lines.append("```abap")
                for action in example.get("examples", [])[:3]:
                    action_name = action.get("name", "Action")
                    if action.get("is_internal"):
                        lines.append(f"internal action {action_name};")
                    elif action.get("is_factory"):
                        lines.append(f"factory action {action_name};")
                    else:
                        lines.append(f"action {action_name};")
                lines.append("```")
                lines.append("")
        
        # Validation patterns
        if patterns.get("validation_patterns"):
            total_validations = sum(p["count"] for p in patterns["validation_patterns"])
            lines.append(f"**Validations:** {total_validations} total validations")
            lines.append("")
            
            # Show example
            if patterns["validation_patterns"]:
                example = patterns["validation_patterns"][0]
                lines.append("Example validations:")
                lines.append("```abap")
                for val in example.get("examples", [])[:2]:
                    val_name = val.get("name", "Validation")
                    trigger = val.get("trigger", "save")
                    lines.append(f"validation {val_name} on {trigger} {{ field Field; }}")
                lines.append("```")
                lines.append("")
        
        return lines
    
    def _format_ui_pattern_catalog(self, patterns: Dict) -> List[str]:
        """Format UI patterns for the catalog."""
        lines = []
        
        # Annotation type distribution
        if patterns.get("annotation_types"):
            lines.append("**UI Annotation Types:**")
            lines.append("")
            top_types = sorted(patterns["annotation_types"].items(), key=lambda x: x[1], reverse=True)[:10]
            for ann_type, count in top_types:
                lines.append(f"- **{ann_type}**: {count} occurrences")
            lines.append("")
        
        # Line item patterns
        if patterns.get("line_item_patterns"):
            lines.append("**List Report Patterns (@UI.lineItem):**")
            lines.append("")
            lines.append(f"Found in {len(patterns['line_item_patterns'])} views")
            lines.append("")
            
            # Show example
            if patterns["line_item_patterns"]:
                example = patterns["line_item_patterns"][0]
                lines.append("Example:")
                lines.append("```abap")
                for item in example.get("examples", [])[:3]:
                    field = item.get("field", "Field")
                    position = item.get("position", 10)
                    importance = item.get("importance", "#HIGH")
                    lines.append(f"@UI.lineItem: [{{ position: {position}, importance: {importance} }}]")
                    lines.append(f"{field};")
                lines.append("```")
                lines.append("")
        
        # Field group patterns
        if patterns.get("field_group_patterns"):
            lines.append("**Object Page Patterns (@UI.fieldGroup):**")
            lines.append("")
            lines.append(f"Found in {len(patterns['field_group_patterns'])} views")
            lines.append("")
            
            # Show example
            if patterns["field_group_patterns"]:
                example = patterns["field_group_patterns"][0]
                lines.append("Example:")
                lines.append("```abap")
                for item in example.get("examples", [])[:3]:
                    field = item.get("field", "Field")
                    qualifier = item.get("qualifier", "GeneralData")
                    position = item.get("position", 10)
                    lines.append(f"@UI.fieldGroup: [{{ qualifier: '{qualifier}', position: {position} }}]")
                    lines.append(f"{field};")
                lines.append("```")
                lines.append("")
        
        # Facet patterns
        if patterns.get("facet_patterns"):
            lines.append("**Facet Patterns (@UI.facet):**")
            lines.append("")
            lines.append(f"Found in {len(patterns['facet_patterns'])} views")
            lines.append("")
        
        return lines

    def _extract_naming_conventions_data(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict]
    ) -> Dict:
        """Extract naming conventions data for JSON format."""
        data = {
            "entity_naming": {},
            "view_naming": {},
            "field_naming": {},
            "consistency": {}
        }
        
        if official_patterns:
            official_naming = official_patterns.get("naming_conventions", {})
            data["entity_naming"]["official"] = {
                "prefix": official_naming.get("entity_prefix", "unknown"),
                "patterns": official_naming.get("entity_patterns", {})
            }
            data["field_naming"]["official"] = {
                "pattern": official_naming.get("field_naming", "unknown"),
                "details": official_naming.get("field_patterns", {})
            }
        
        if custom_patterns:
            custom_naming = custom_patterns.get("naming_conventions", {})
            data["entity_naming"]["custom"] = {
                "prefix": custom_naming.get("entity_prefix", "unknown"),
                "patterns": custom_naming.get("entity_patterns", {})
            }
            data["field_naming"]["custom"] = {
                "pattern": custom_naming.get("field_naming", "unknown"),
                "details": custom_naming.get("field_patterns", {})
            }
            data["consistency"] = {
                "score": custom_naming.get("consistency_score", 0.0),
                "recommendations": custom_naming.get("recommendations", [])
            }
        
        return data
    
    def _extract_pattern_catalog_data(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict],
        fiori_patterns: Optional[Dict]
    ) -> Dict:
        """Extract pattern catalog data for JSON format."""
        data = {
            "cds_patterns": self._collect_cds_patterns(official_patterns, custom_patterns),
            "behavior_patterns": self._collect_behavior_patterns(official_patterns, custom_patterns),
            "ui_patterns": self._collect_ui_patterns(official_patterns, custom_patterns, fiori_patterns)
        }
        return data
    
    def _extract_best_practices_data(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict],
        fiori_patterns: Optional[Dict]
    ) -> Dict:
        """Extract best practices data for JSON format."""
        return {
            "cds_development": [
                "Use appropriate view types (I_* for interface, C_* for consumption)",
                "Organize annotations logically",
                "Define associations with explicit cardinality",
                "Only expose needed fields"
            ],
            "behavior_development": [
                "Choose appropriate behavior type (managed vs unmanaged)",
                "Use descriptive action names",
                "Implement validations for business rules",
                "Use determinations for automatic calculations"
            ],
            "ui_development": [
                "Use @UI.lineItem for list reports",
                "Organize fields with @UI.fieldGroup",
                "Configure @UI.headerInfo for object pages",
                "Separate UI annotations into metadata extensions"
            ],
            "general": [
                "Follow consistent naming conventions",
                "Document code with meaningful labels",
                "Implement proper authorization checks",
                "Test with realistic data volumes"
            ]
        }
    
    def _extract_anti_patterns_data(
        self,
        official_patterns: Optional[Dict],
        custom_patterns: Optional[Dict]
    ) -> Dict:
        """Extract anti-patterns data for JSON format."""
        anti_patterns = {
            "naming": [
                "Inconsistent prefixes",
                "Unclear abbreviations",
                "Mismatched view type and prefix"
            ],
            "cds": [
                "UI annotations in interface views",
                "Exposing all fields unnecessarily",
                "Missing access control",
                "Undefined association cardinality"
            ],
            "behavior": [
                "Overusing unmanaged behavior",
                "Complex validation logic",
                "Missing error messages",
                "Action overload"
            ],
            "ui": [
                "Hardcoded position values without gaps",
                "Missing labels",
                "Overusing high importance",
                "Inconsistent grouping"
            ]
        }
        
        # Add detected issues from custom patterns
        if custom_patterns:
            custom_naming = custom_patterns.get("naming_conventions", {})
            consistency = custom_naming.get("consistency_score", 1.0)
            
            if consistency < 0.7:
                anti_patterns["detected_issues"] = {
                    "low_consistency": True,
                    "consistency_score": consistency,
                    "recommendations": custom_naming.get("recommendations", [])
                }
        
        return anti_patterns
