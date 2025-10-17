"""
Pattern Report Generator for SAP RAP Pattern Analysis

This module provides functionality to generate markdown reports from
pattern analysis results, including CDS views, behavior definitions,
UI annotations, and naming conventions.
"""

from typing import Dict, List, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class PatternReportGenerator:
    """Generator for pattern analysis reports in markdown format."""
    
    def __init__(self):
        """Initialize the Pattern Report Generator."""
        self.logger = logger
    
    def generate_report(self, analysis_results: Dict) -> str:
        """
        Generate a comprehensive markdown report from analysis results.
        
        Args:
            analysis_results: Dictionary containing analysis results with keys:
                - repository_url: URL of the analyzed repository
                - branch: Branch name
                - analyzed_at: Timestamp of analysis (optional)
                - cds_patterns: List of CDS view analysis results
                - behavior_patterns: List of behavior definition analysis results
                - ui_patterns: List of UI annotation analysis results
                - naming_conventions: Naming convention analysis results
                - summary: Summary statistics (optional)
                
        Returns:
            Markdown formatted report string
        """
        try:
            report_sections = []
            
            # Header
            report_sections.append(self._generate_header(analysis_results))
            
            # Summary section
            if analysis_results.get("summary"):
                report_sections.append(self._generate_summary_section(analysis_results["summary"]))
            
            # CDS Patterns section
            if analysis_results.get("cds_patterns"):
                report_sections.append(self._generate_cds_section(analysis_results["cds_patterns"]))
            
            # Behavior Patterns section
            if analysis_results.get("behavior_patterns"):
                report_sections.append(self._generate_behavior_section(analysis_results["behavior_patterns"]))
            
            # UI Patterns section
            if analysis_results.get("ui_patterns"):
                report_sections.append(self._generate_ui_section(analysis_results["ui_patterns"]))
            
            # Naming Conventions section
            if analysis_results.get("naming_conventions"):
                report_sections.append(self._generate_naming_section(analysis_results["naming_conventions"]))
            
            # Footer
            report_sections.append(self._generate_footer())
            
            return "\n\n".join(report_sections)
            
        except Exception as e:
            self.logger.error(f"Error generating report: {str(e)}")
            return f"# Error Generating Report\n\n{str(e)}"
    
    def format_pattern_section(self, title: str, patterns: List[Dict], pattern_type: str) -> str:
        """
        Format a pattern section with consistent styling.
        
        Args:
            title: Section title
            patterns: List of pattern dictionaries
            pattern_type: Type of pattern (cds, behavior, ui, naming)
            
        Returns:
            Formatted markdown section
        """
        if not patterns:
            return f"## {title}\n\nNo {pattern_type} patterns found."
        
        section = [f"## {title}\n"]
        section.append(f"Found {len(patterns)} {pattern_type} pattern(s).\n")
        
        for idx, pattern in enumerate(patterns, 1):
            section.append(f"### {idx}. {self._get_pattern_title(pattern, pattern_type)}\n")
            section.append(self._format_pattern_details(pattern, pattern_type))
        
        return "\n".join(section)
    
    def add_code_examples(self, pattern: Dict, pattern_type: str = "cds") -> str:
        """
        Add code examples to a pattern description.
        
        Args:
            pattern: Pattern dictionary containing pattern details
            pattern_type: Type of pattern (cds, behavior, ui)
            
        Returns:
            Formatted code example section
        """
        examples = []
        
        if pattern_type == "cds":
            examples.append(self._generate_cds_example(pattern))
        elif pattern_type == "behavior":
            examples.append(self._generate_behavior_example(pattern))
        elif pattern_type == "ui":
            examples.append(self._generate_ui_example(pattern))
        
        if examples:
            return "\n\n**Code Example:**\n\n" + "\n\n".join(examples)
        
        return ""
    
    def _generate_header(self, analysis_results: Dict) -> str:
        """Generate report header with metadata."""
        repo_url = analysis_results.get("repository_url", "Unknown")
        branch = analysis_results.get("branch", "main")
        analyzed_at = analysis_results.get("analyzed_at", datetime.now().isoformat())
        
        header = [
            "# SAP RAP Pattern Analysis Report",
            "",
            "## Repository Information",
            "",
            f"- **Repository:** {repo_url}",
            f"- **Branch:** {branch}",
            f"- **Analysis Date:** {analyzed_at}",
        ]
        
        return "\n".join(header)
    
    def _generate_summary_section(self, summary: Dict) -> str:
        """Generate summary statistics section."""
        section = [
            "## Summary",
            "",
            f"- **Total Files Analyzed:** {summary.get('total_files', 0)}",
            f"- **CDS Views:** {summary.get('cds_count', 0)}",
            f"- **Behavior Definitions:** {summary.get('behavior_count', 0)}",
            f"- **UI Annotations:** {summary.get('ui_count', 0)}",
            f"- **Patterns Found:** {summary.get('patterns_found', 0)}",
        ]
        
        if summary.get('categories'):
            section.append("")
            section.append("**Pattern Categories:**")
            for category in summary['categories']:
                section.append(f"- {category}")
        
        return "\n".join(section)
    
    def _generate_cds_section(self, cds_patterns: List[Dict]) -> str:
        """Generate CDS patterns section."""
        return self.format_pattern_section("CDS View Patterns", cds_patterns, "cds")
    
    def _generate_behavior_section(self, behavior_patterns: List[Dict]) -> str:
        """Generate behavior patterns section."""
        return self.format_pattern_section("Behavior Definition Patterns", behavior_patterns, "behavior")
    
    def _generate_ui_section(self, ui_patterns: List[Dict]) -> str:
        """Generate UI patterns section."""
        return self.format_pattern_section("UI Annotation Patterns", ui_patterns, "ui")
    
    def _generate_naming_section(self, naming_conventions: Dict) -> str:
        """Generate naming conventions section."""
        section = [
            "## Naming Conventions",
            "",
            f"- **Entity Prefix Pattern:** {naming_conventions.get('entity_prefix', 'unknown')}",
            f"- **View Naming Convention:** {naming_conventions.get('view_naming', 'unknown')}",
            f"- **Field Naming Pattern:** {naming_conventions.get('field_naming', 'unknown')}",
            f"- **Consistency Score:** {naming_conventions.get('consistency_score', 0.0):.2f}",
        ]
        
        # Add entity patterns details
        entity_patterns = naming_conventions.get('entity_patterns', {})
        if entity_patterns.get('patterns'):
            section.append("")
            section.append("### Entity Naming Patterns")
            section.append("")
            for pattern_name, pattern_data in entity_patterns['patterns'].items():
                count = pattern_data.get('count', 0)
                percentage = pattern_data.get('percentage', 0)
                section.append(f"- **{pattern_name}:** {count} entities ({percentage}%)")
                
                examples = pattern_data.get('examples', [])
                if examples:
                    section.append(f"  - Examples: {', '.join(examples[:3])}")
        
        # Add field patterns details
        field_patterns = naming_conventions.get('field_patterns', {})
        if field_patterns.get('patterns'):
            section.append("")
            section.append("### Field Naming Patterns")
            section.append("")
            for pattern_name, pattern_data in field_patterns['patterns'].items():
                count = pattern_data.get('count', 0)
                percentage = pattern_data.get('percentage', 0)
                section.append(f"- **{pattern_name}:** {count} fields ({percentage}%)")
                
                examples = pattern_data.get('examples', [])
                if examples:
                    section.append(f"  - Examples: {', '.join(examples[:3])}")
        
        # Add recommendations
        recommendations = naming_conventions.get('recommendations', [])
        if recommendations:
            section.append("")
            section.append("### Recommendations")
            section.append("")
            for rec in recommendations:
                section.append(f"- {rec}")
        
        return "\n".join(section)
    
    def _generate_footer(self) -> str:
        """Generate report footer."""
        return "---\n\n*Report generated by SAP RAP Pattern Analyzer*"
    
    def _get_pattern_title(self, pattern: Dict, pattern_type: str) -> str:
        """Get a descriptive title for a pattern."""
        if pattern_type == "cds":
            entity_name = pattern.get('entity_name', 'Unknown')
            view_type = pattern.get('view_type', 'unknown')
            return f"{entity_name} ({view_type})"
        
        elif pattern_type == "behavior":
            entity_name = pattern.get('entity_name', 'Unknown')
            behavior_type = pattern.get('behavior_type', 'unknown')
            return f"{entity_name} ({behavior_type})"
        
        elif pattern_type == "ui":
            entity_name = pattern.get('entity_name', 'Unknown')
            patterns = pattern.get('patterns', [])
            pattern_str = ', '.join(patterns[:2]) if patterns else 'UI annotations'
            return f"{entity_name} ({pattern_str})"
        
        return "Pattern"
    
    def _format_pattern_details(self, pattern: Dict, pattern_type: str) -> str:
        """Format detailed pattern information."""
        details = []
        
        if pattern.get('file_path'):
            details.append(f"**File:** `{pattern['file_path']}`\n")
        
        if pattern_type == "cds":
            details.append(self._format_cds_details(pattern))
        elif pattern_type == "behavior":
            details.append(self._format_behavior_details(pattern))
        elif pattern_type == "ui":
            details.append(self._format_ui_details(pattern))
        
        # Add code example
        code_example = self.add_code_examples(pattern, pattern_type)
        if code_example:
            details.append(code_example)
        
        return "\n".join(details)
    
    def _format_cds_details(self, pattern: Dict) -> str:
        """Format CDS pattern details."""
        details = []
        
        details.append(f"**View Type:** {pattern.get('view_type', 'unknown')}")
        details.append(f"**Naming Pattern:** {pattern.get('naming_pattern', 'unknown')}")
        
        # Annotations
        annotations = pattern.get('annotations', [])
        if annotations:
            details.append(f"\n**Annotations:** {len(annotations)} found")
            for ann in annotations[:5]:  # Show first 5
                details.append(f"- `@{ann.get('name')}`: {ann.get('value', '')[:50]}")
            if len(annotations) > 5:
                details.append(f"- ... and {len(annotations) - 5} more")
        
        # Associations
        associations = pattern.get('associations', [])
        if associations:
            details.append(f"\n**Associations:** {len(associations)} found")
            for assoc in associations[:5]:
                cardinality = assoc.get('cardinality', '')
                target = assoc.get('target_entity', '')
                alias = assoc.get('alias', '')
                details.append(f"- `{alias}` [{cardinality}] → {target}")
            if len(associations) > 5:
                details.append(f"- ... and {len(associations) - 5} more")
        
        # Fields
        fields = pattern.get('fields', [])
        if fields:
            key_fields = [f for f in fields if f.get('is_key')]
            details.append(f"\n**Fields:** {len(fields)} total ({len(key_fields)} key fields)")
        
        return "\n".join(details)
    
    def _format_behavior_details(self, pattern: Dict) -> str:
        """Format behavior pattern details."""
        details = []
        
        details.append(f"**Behavior Type:** {pattern.get('behavior_type', 'unknown')}")
        
        # Features
        features = pattern.get('features', [])
        if features:
            details.append(f"\n**Features:** {', '.join(features)}")
        
        # Actions
        actions = pattern.get('actions', [])
        if actions:
            details.append(f"\n**Actions:** {len(actions)} defined")
            for action in actions[:5]:
                action_name = action.get('name', '')
                is_internal = " (internal)" if action.get('is_internal') else ""
                is_factory = " (factory)" if action.get('is_factory') else ""
                details.append(f"- `{action_name}`{is_internal}{is_factory}")
            if len(actions) > 5:
                details.append(f"- ... and {len(actions) - 5} more")
        
        # Validations
        validations = pattern.get('validations', [])
        if validations:
            details.append(f"\n**Validations:** {len(validations)} defined")
            for val in validations[:5]:
                val_name = val.get('name', '')
                trigger = val.get('trigger', '')
                details.append(f"- `{val_name}` (on {trigger})")
            if len(validations) > 5:
                details.append(f"- ... and {len(validations) - 5} more")
        
        # Determinations
        determinations = pattern.get('determinations', [])
        if determinations:
            details.append(f"\n**Determinations:** {len(determinations)} defined")
            for det in determinations[:5]:
                det_name = det.get('name', '')
                trigger = det.get('trigger', '')
                details.append(f"- `{det_name}` (on {trigger})")
            if len(determinations) > 5:
                details.append(f"- ... and {len(determinations) - 5} more")
        
        return "\n".join(details)
    
    def _format_ui_details(self, pattern: Dict) -> str:
        """Format UI pattern details."""
        details = []
        
        patterns_list = pattern.get('patterns', [])
        if patterns_list:
            details.append(f"**Detected Patterns:** {', '.join(patterns_list)}")
        
        # Line Items
        line_items = pattern.get('ui_line_items', [])
        if line_items:
            details.append(f"\n**Line Items:** {len(line_items)} defined")
            for item in line_items[:5]:
                field = item.get('field', '')
                position = item.get('position', '')
                importance = item.get('importance', '')
                details.append(f"- `{field}` (position: {position}, importance: {importance})")
            if len(line_items) > 5:
                details.append(f"- ... and {len(line_items) - 5} more")
        
        # Field Groups
        field_groups = pattern.get('ui_field_groups', [])
        if field_groups:
            qualifiers = set(fg.get('qualifier') for fg in field_groups if fg.get('qualifier'))
            details.append(f"\n**Field Groups:** {len(field_groups)} fields in {len(qualifiers)} group(s)")
            for qualifier in list(qualifiers)[:5]:
                group_fields = [fg for fg in field_groups if fg.get('qualifier') == qualifier]
                details.append(f"- `{qualifier}`: {len(group_fields)} fields")
        
        # Facets
        facets = pattern.get('ui_facets', [])
        if facets:
            details.append(f"\n**Facets:** {len(facets)} defined")
            for facet in facets[:5]:
                facet_id = facet.get('id', '')
                facet_type = facet.get('type', '')
                details.append(f"- `{facet_id}` (type: {facet_type})")
            if len(facets) > 5:
                details.append(f"- ... and {len(facets) - 5} more")
        
        # Header Info
        header_info = pattern.get('ui_header_info')
        if header_info:
            details.append(f"\n**Header Info:** Defined")
            if header_info.get('typeName'):
                details.append(f"- Type Name: {header_info['typeName']}")
            if header_info.get('title'):
                details.append(f"- Title: {header_info['title']}")
        
        return "\n".join(details)
    
    def _generate_cds_example(self, pattern: Dict) -> str:
        """Generate a CDS code example based on pattern."""
        entity_name = pattern.get('entity_name', 'EntityName')
        view_type = pattern.get('view_type', 'basic')
        
        example = ["```abap"]
        
        # Add sample annotations
        annotations = pattern.get('annotations', [])
        if annotations:
            for ann in annotations[:3]:
                example.append(f"@{ann.get('name')}: {ann.get('value', '#VALUE')}")
        else:
            example.append("@EndUserText.label: 'Entity Label'")
            example.append("@AccessControl.authorizationCheck: #CHECK")
        
        # Define view
        if view_type == "basic":
            example.append(f"define root view entity {entity_name}")
        else:
            example.append(f"define view entity {entity_name}")
        
        example.append("  as select from data_source")
        
        # Add associations
        associations = pattern.get('associations', [])
        if associations:
            for assoc in associations[:2]:
                alias = assoc.get('alias', '_Association')
                cardinality = assoc.get('cardinality', '0..1')
                target = assoc.get('target_entity', 'TargetEntity')
                example.append(f"  association [{cardinality}] to {target} as {alias}")
                example.append(f"    on $projection.Field = {alias}.Field")
        
        # Add fields
        example.append("{")
        fields = pattern.get('fields', [])
        if fields:
            for field in fields[:5]:
                key_prefix = "key " if field.get('is_key') else "    "
                source = field.get('source', 'field')
                alias = field.get('alias', field.get('name', 'Field'))
                example.append(f"  {key_prefix}{source} as {alias},")
        else:
            example.append("  key id as ID,")
            example.append("      field as Field")
        
        # Add associations to projection
        if associations:
            for assoc in associations[:2]:
                alias = assoc.get('alias', '_Association')
                example.append(f"      {alias}")
        
        example.append("}")
        example.append("```")
        
        return "\n".join(example)
    
    def _generate_behavior_example(self, pattern: Dict) -> str:
        """Generate a behavior definition code example based on pattern."""
        entity_name = pattern.get('entity_name', 'EntityName')
        behavior_type = pattern.get('behavior_type', 'managed')
        
        example = ["```abap"]
        
        # Behavior definition header
        if behavior_type == "managed":
            example.append(f"{behavior_type} implementation in class zbp_{entity_name.lower()} unique;")
        else:
            example.append(f"{behavior_type};")
        
        example.append("")
        example.append(f"define behavior for {entity_name}")
        
        # Add features
        features = pattern.get('features', [])
        if features:
            if "persistent_table" in features:
                example.append("persistent table ztable")
            if "lock" in features:
                example.append("lock master")
            if "etag" in features:
                example.append("etag master LastChangedAt")
        
        example.append("{")
        
        # Add actions
        actions = pattern.get('actions', [])
        if actions:
            example.append("  // Actions")
            for action in actions[:3]:
                action_name = action.get('name', 'Action')
                if action.get('is_internal'):
                    example.append(f"  internal action {action_name};")
                elif action.get('is_factory'):
                    example.append(f"  factory action {action_name};")
                else:
                    example.append(f"  action {action_name};")
        
        # Add validations
        validations = pattern.get('validations', [])
        if validations:
            example.append("")
            example.append("  // Validations")
            for val in validations[:2]:
                val_name = val.get('name', 'Validation')
                trigger = val.get('trigger', 'save')
                example.append(f"  validation {val_name} on {trigger} {{ field Field; }}")
        
        # Add determinations
        determinations = pattern.get('determinations', [])
        if determinations:
            example.append("")
            example.append("  // Determinations")
            for det in determinations[:2]:
                det_name = det.get('name', 'Determination')
                trigger = det.get('trigger', 'save')
                example.append(f"  determination {det_name} on {trigger} {{ field Field; }}")
        
        example.append("}")
        example.append("```")
        
        return "\n".join(example)
    
    def _generate_ui_example(self, pattern: Dict) -> str:
        """Generate a UI annotation code example based on pattern."""
        entity_name = pattern.get('entity_name', 'EntityName')
        
        example = ["```abap"]
        example.append("@Metadata.layer: #CORE")
        example.append(f"annotate view {entity_name} with")
        example.append("{")
        
        # Add header info
        header_info = pattern.get('ui_header_info')
        if header_info:
            example.append("  @UI.headerInfo: {")
            if header_info.get('typeName'):
                example.append(f"    typeName: '{header_info['typeName']}',")
            if header_info.get('title'):
                example.append(f"    title: {{ value: 'Field' }}")
            example.append("  }")
        
        # Add line items
        line_items = pattern.get('ui_line_items', [])
        if line_items:
            example.append("")
            example.append("  // List Report")
            for item in line_items[:3]:
                field = item.get('field', 'Field')
                position = item.get('position', 10)
                importance = item.get('importance', '#HIGH')
                example.append(f"  @UI.lineItem: [{{ position: {position}, importance: {importance} }}]")
                example.append(f"  {field};")
        
        # Add field groups
        field_groups = pattern.get('ui_field_groups', [])
        if field_groups:
            example.append("")
            example.append("  // Object Page")
            qualifiers = set(fg.get('qualifier') for fg in field_groups if fg.get('qualifier'))
            for qualifier in list(qualifiers)[:2]:
                group_fields = [fg for fg in field_groups if fg.get('qualifier') == qualifier]
                for fg in group_fields[:2]:
                    field = fg.get('field', 'Field')
                    position = fg.get('position', 10)
                    example.append(f"  @UI.fieldGroup: [{{ qualifier: '{qualifier}', position: {position} }}]")
                    example.append(f"  {field};")
        
        example.append("}")
        example.append("```")
        
        return "\n".join(example)
