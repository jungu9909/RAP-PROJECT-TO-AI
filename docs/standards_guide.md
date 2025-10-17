# StandardsGuideCompiler Documentation

## Overview

The `StandardsGuideCompiler` is a component of the SAP RAP Pattern Analyzer that compiles comprehensive standards guides by combining official SAP patterns, custom project patterns, and Fiori UI patterns into a unified reference document.

## Purpose

The compiler helps development teams:

- Establish consistent coding standards across projects
- Document best practices based on official SAP patterns
- Identify and avoid anti-patterns
- Create comprehensive reference guides for developers
- Compare custom implementations against official standards

## Class: StandardsGuideCompiler

### Initialization

```python
from src.reports.standards_guide import StandardsGuideCompiler

compiler = StandardsGuideCompiler()
```

### Main Methods

#### compile_guide()

Compiles a comprehensive standards guide from multiple pattern sources.

**Signature:**

```python
def compile_guide(
    self,
    official_patterns: Optional[Dict] = None,
    custom_patterns: Optional[Dict] = None,
    fiori_patterns: Optional[Dict] = None,
    output_format: str = "markdown"
) -> str
```

**Parameters:**

- `official_patterns` (Optional[Dict]): Analysis results from official SAP RAP repositories
- `custom_patterns` (Optional[Dict]): Analysis results from custom project repositories
- `fiori_patterns` (Optional[Dict]): Analysis results from Fiori showcase repositories
- `output_format` (str): Output format - "markdown" (default) or "json"

**Returns:**

- `str`: Compiled standards guide in the specified format

**Example:**

```python
compiler = StandardsGuideCompiler()

guide = compiler.compile_guide(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis,
    fiori_patterns=fiori_analysis,
    output_format="markdown"
)

print(guide)
```

#### create_naming_conventions_section()

Creates a comprehensive naming conventions section.

**Signature:**

```python
def create_naming_conventions_section(
    self,
    official_patterns: Optional[Dict],
    custom_patterns: Optional[Dict]
) -> str
```

**Parameters:**

- `official_patterns` (Optional[Dict]): Official SAP pattern analysis results
- `custom_patterns` (Optional[Dict]): Custom project pattern analysis results

**Returns:**

- `str`: Markdown formatted naming conventions section

**Features:**

- Entity naming conventions (I*\*, C*\*, Z prefixes)
- View type naming guidelines
- Field naming patterns (PascalCase, camelCase, etc.)
- Consistency scoring and recommendations
- Comparison between official and custom patterns

**Example:**

```python
section = compiler.create_naming_conventions_section(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis
)
```

#### create_pattern_catalog()

Creates a comprehensive catalog of detected patterns.

**Signature:**

```python
def create_pattern_catalog(
    self,
    official_patterns: Optional[Dict],
    custom_patterns: Optional[Dict],
    fiori_patterns: Optional[Dict]
) -> str
```

**Parameters:**

- `official_patterns` (Optional[Dict]): Official SAP pattern analysis results
- `custom_patterns` (Optional[Dict]): Custom project pattern analysis results
- `fiori_patterns` (Optional[Dict]): Fiori showcase pattern analysis results

**Returns:**

- `str`: Markdown formatted pattern catalog section

**Includes:**

- CDS view patterns (view types, annotations, associations)
- Behavior definition patterns (managed/unmanaged, actions, validations)
- UI annotation patterns (lineItem, fieldGroup, facets)
- Code examples for each pattern type

**Example:**

```python
catalog = compiler.create_pattern_catalog(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis,
    fiori_patterns=fiori_analysis
)
```

#### highlight_best_practices()

Highlights best practices derived from pattern analysis.

**Signature:**

```python
def highlight_best_practices(
    self,
    official_patterns: Optional[Dict],
    custom_patterns: Optional[Dict],
    fiori_patterns: Optional[Dict]
) -> str
```

**Parameters:**

- `official_patterns` (Optional[Dict]): Official SAP pattern analysis results
- `custom_patterns` (Optional[Dict]): Custom project pattern analysis results
- `fiori_patterns` (Optional[Dict]): Fiori showcase pattern analysis results

**Returns:**

- `str`: Markdown formatted best practices section

**Covers:**

- CDS view development best practices
- Behavior definition best practices
- UI annotation best practices
- General development practices
- Code organization and documentation

**Example:**

```python
best_practices = compiler.highlight_best_practices(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis,
    fiori_patterns=fiori_analysis
)
```

## Input Data Structure

### Official/Custom Patterns Structure

```python
{
    "repository_url": "https://github.com/...",
    "branch": "main",
    "cds_patterns": [
        {
            "entity_name": "ZI_TravelTP",
            "view_type": "basic",
            "annotations": [
                {"name": "EndUserText.label", "value": "'Travel'"}
            ],
            "associations": [
                {
                    "cardinality": "0..1",
                    "target_entity": "/DMO/I_Agency",
                    "alias": "_Agency"
                }
            ],
            "fields": [
                {"name": "TravelID", "is_key": True}
            ]
        }
    ],
    "behavior_patterns": [
        {
            "entity_name": "ZI_TravelTP",
            "behavior_type": "managed",
            "features": ["draft", "etag"],
            "actions": [
                {"name": "acceptTravel", "is_internal": False}
            ],
            "validations": [
                {"name": "validateDates", "trigger": "save"}
            ]
        }
    ],
    "ui_patterns": [
        {
            "entity_name": "ZC_TravelTP",
            "patterns": ["lineItem", "fieldGroup"],
            "ui_line_items": [
                {"field": "TravelID", "position": 10, "importance": "#HIGH"}
            ]
        }
    ],
    "naming_conventions": {
        "entity_prefix": "sap_interface",
        "view_naming": "strict_sap_standard",
        "field_naming": "PascalCase",
        "consistency_score": 0.95,
        "entity_patterns": {...},
        "field_patterns": {...},
        "recommendations": [...]
    },
    "summary": {
        "total_files": 15,
        "cds_count": 10,
        "behavior_count": 5
    }
}
```

### Fiori Patterns Structure

```python
{
    "ui_patterns": {
        "list_report": [...],
        "object_page": [...],
        "header_patterns": [...],
        "content_patterns": [...]
    }
}
```

## Output Formats

### Markdown Format

The markdown format generates a comprehensive document with:

1. **Header** - Title, generation date, description
2. **Table of Contents** - Navigation links
3. **Executive Summary** - Analysis overview and key recommendations
4. **Naming Conventions** - Entity, view, and field naming standards
5. **Pattern Catalog** - Organized patterns by type with examples
6. **Best Practices** - Recommended practices for each artifact type
7. **Anti-Patterns** - Common mistakes to avoid
8. **Implementation Guidelines** - Step-by-step development workflow
9. **Footer** - Additional resources and metadata

### JSON Format

The JSON format provides structured data:

```json
{
    "metadata": {
        "generated_at": "2024-01-15T10:30:00",
        "version": "1.0",
        "sources": {
            "official": true,
            "custom": true,
            "fiori": true
        }
    },
    "naming_conventions": {...},
    "pattern_catalog": {...},
    "best_practices": {...},
    "anti_patterns": {...}
}
```

## Guide Sections

### 1. Naming Conventions

- **Entity Naming**: Prefix patterns (I*\*, C*_, Z_)
- **View Type Naming**: Interface vs consumption views
- **Field Naming**: PascalCase, camelCase, snake_case
- **Consistency Scoring**: Overall consistency metrics
- **Recommendations**: Specific improvement suggestions

### 2. Pattern Catalog

- **CDS Patterns**: View types, annotations, associations
- **Behavior Patterns**: Managed/unmanaged, actions, validations
- **UI Patterns**: List reports, object pages, facets
- **Code Examples**: Real-world pattern examples

### 3. Best Practices

- **CDS Development**: View organization, annotation usage
- **Behavior Development**: Action design, validation strategy
- **UI Development**: Annotation patterns, user experience
- **General Practices**: Code organization, documentation

### 4. Anti-Patterns

- **Naming Anti-Patterns**: Inconsistent prefixes, unclear abbreviations
- **CDS Anti-Patterns**: UI in interface views, missing access control
- **Behavior Anti-Patterns**: Overusing unmanaged, complex validations
- **UI Anti-Patterns**: Hardcoded positions, missing labels

### 5. Implementation Guidelines

- **Getting Started**: Step-by-step RAP development
- **Development Workflow**: From data model to service
- **Testing Strategy**: Unit, integration, UI testing
- **Code Review Checklist**: Quality assurance points

## Usage Examples

### Example 1: Complete Standards Guide

```python
from src.reports.standards_guide import StandardsGuideCompiler

compiler = StandardsGuideCompiler()

# Compile complete guide with all sources
guide = compiler.compile_guide(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis,
    fiori_patterns=fiori_analysis,
    output_format="markdown"
)

# Save to file
with open("standards_guide.md", "w", encoding="utf-8") as f:
    f.write(guide)
```

### Example 2: Naming Conventions Only

```python
compiler = StandardsGuideCompiler()

# Generate just naming conventions section
naming_section = compiler.create_naming_conventions_section(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis
)

print(naming_section)
```

### Example 3: JSON Output for API

```python
compiler = StandardsGuideCompiler()

# Generate JSON for API consumption
guide_json = compiler.compile_guide(
    official_patterns=official_analysis,
    output_format="json"
)

# Parse and use
import json
guide_data = json.loads(guide_json)
consistency_score = guide_data["naming_conventions"]["consistency"]["score"]
```

### Example 4: Best Practices Reference

```python
compiler = StandardsGuideCompiler()

# Generate best practices for team reference
best_practices = compiler.highlight_best_practices(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis,
    fiori_patterns=fiori_analysis
)

# Share with team
with open("best_practices.md", "w", encoding="utf-8") as f:
    f.write(best_practices)
```

## Integration with MCP Tools

The StandardsGuideCompiler is designed to work with MCP tools:

```python
# In MCP tool: generate_standards_guide
from src.reports.standards_guide import StandardsGuideCompiler

@mcp.tool()
async def generate_standards_guide(
    include_official: bool = True,
    include_custom: bool = True,
    include_fiori: bool = True,
    output_format: str = "markdown"
):
    """Generate comprehensive standards guide."""

    compiler = StandardsGuideCompiler()

    # Collect patterns from previous analyses
    official = get_official_patterns() if include_official else None
    custom = get_custom_patterns() if include_custom else None
    fiori = get_fiori_patterns() if include_fiori else None

    # Compile guide
    guide = compiler.compile_guide(
        official_patterns=official,
        custom_patterns=custom,
        fiori_patterns=fiori,
        output_format=output_format
    )

    return {
        "status": "success",
        "guide_content": guide,
        "format": output_format
    }
```

## Best Practices for Using the Compiler

1. **Provide Multiple Sources**: Include official, custom, and Fiori patterns for comprehensive guides
2. **Regular Updates**: Regenerate guides as projects evolve
3. **Team Distribution**: Share guides with development teams
4. **Customize Recommendations**: Adapt recommendations to team needs
5. **Version Control**: Track guide changes over time
6. **Integration**: Integrate with CI/CD for automated standards checking

## Error Handling

The compiler handles errors gracefully:

```python
try:
    guide = compiler.compile_guide(
        official_patterns=patterns,
        output_format="markdown"
    )
except Exception as e:
    # Returns error message in guide format
    print(f"Error: {e}")
```

## Performance Considerations

- **Large Pattern Sets**: Compiler efficiently handles large pattern collections
- **Memory Usage**: Patterns are processed incrementally
- **Output Size**: Markdown guides typically 50-200KB, JSON smaller
- **Generation Time**: Usually < 1 second for typical pattern sets

## Related Components

- **PatternReportGenerator**: Generates individual pattern reports
- **NamingConventionDetector**: Detects naming patterns
- **CDSViewAnalyzer**: Analyzes CDS views
- **BehaviorDefinitionAnalyzer**: Analyzes behavior definitions
- **UIAnnotationAnalyzer**: Analyzes UI annotations

## See Also

- [Pattern Report Generator Documentation](pattern_report.md)
- [Naming Convention Detector Documentation](naming_detector.md)
- [Examples](../examples/standards_guide_example.py)
