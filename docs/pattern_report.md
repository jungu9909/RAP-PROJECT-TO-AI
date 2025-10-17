# Pattern Report Generator

## Overview

The `PatternReportGenerator` class generates comprehensive markdown reports from SAP RAP pattern analysis results. It formats analysis data from CDS views, behavior definitions, UI annotations, and naming conventions into readable documentation.

## Features

- **Comprehensive Reports**: Generates complete markdown reports with all analysis results
- **Pattern Sections**: Formats different pattern types (CDS, Behavior, UI, Naming) consistently
- **Code Examples**: Automatically generates code examples based on detected patterns
- **Summary Statistics**: Includes summary information and metrics
- **Recommendations**: Incorporates naming convention recommendations

## Class: PatternReportGenerator

### Methods

#### `__init__()`

Initialize the Pattern Report Generator.

```python
generator = PatternReportGenerator()
```

#### `generate_report(analysis_results: Dict) -> str`

Generate a comprehensive markdown report from analysis results.

**Parameters:**

- `analysis_results` (Dict): Dictionary containing:
  - `repository_url`: URL of the analyzed repository
  - `branch`: Branch name
  - `analyzed_at`: Timestamp of analysis (optional)
  - `cds_patterns`: List of CDS view analysis results
  - `behavior_patterns`: List of behavior definition analysis results
  - `ui_patterns`: List of UI annotation analysis results
  - `naming_conventions`: Naming convention analysis results
  - `summary`: Summary statistics (optional)

**Returns:**

- `str`: Markdown formatted report

**Example:**

```python
analysis_results = {
    "repository_url": "https://github.com/SAP-samples/abap-platform-rap-workshops",
    "branch": "main",
    "analyzed_at": "2024-01-15T10:30:00",
    "cds_patterns": [...],
    "behavior_patterns": [...],
    "ui_patterns": [...],
    "naming_conventions": {...},
    "summary": {
        "total_files": 25,
        "cds_count": 10,
        "behavior_count": 8,
        "ui_count": 7,
        "patterns_found": 45
    }
}

report = generator.generate_report(analysis_results)
print(report)
```

#### `format_pattern_section(title: str, patterns: List[Dict], pattern_type: str) -> str`

Format a pattern section with consistent styling.

**Parameters:**

- `title` (str): Section title
- `patterns` (List[Dict]): List of pattern dictionaries
- `pattern_type` (str): Type of pattern ('cds', 'behavior', 'ui', 'naming')

**Returns:**

- `str`: Formatted markdown section

**Example:**

```python
cds_patterns = [
    {
        "entity_name": "ZI_TRAVEL_M",
        "view_type": "basic",
        "annotations": [...],
        "associations": [...],
        "fields": [...]
    }
]

section = generator.format_pattern_section(
    "CDS View Patterns",
    cds_patterns,
    "cds"
)
```

#### `add_code_examples(pattern: Dict, pattern_type: str = "cds") -> str`

Add code examples to a pattern description.

**Parameters:**

- `pattern` (Dict): Pattern dictionary containing pattern details
- `pattern_type` (str): Type of pattern ('cds', 'behavior', 'ui')

**Returns:**

- `str`: Formatted code example section

**Example:**

```python
pattern = {
    "entity_name": "ZI_TRAVEL_M",
    "view_type": "basic",
    "annotations": [
        {"name": "EndUserText.label", "value": "'Travel'"}
    ],
    "fields": [
        {"name": "TravelID", "is_key": True}
    ]
}

code_example = generator.add_code_examples(pattern, "cds")
```

## Report Structure

The generated report includes the following sections:

### 1. Header

- Repository information
- Branch name
- Analysis timestamp

### 2. Summary

- Total files analyzed
- Count by pattern type
- Pattern categories found

### 3. CDS View Patterns

- Entity name and view type
- Annotations found
- Associations defined
- Field information
- Code examples

### 4. Behavior Definition Patterns

- Entity name and behavior type
- Features enabled (draft, etag, lock, etc.)
- Actions defined
- Validations and determinations
- Code examples

### 5. UI Annotation Patterns

- Detected UI patterns
- Line items configuration
- Field groups and facets
- Header information
- Code examples

### 6. Naming Conventions

- Entity prefix patterns
- View naming conventions
- Field naming patterns
- Consistency score
- Detailed pattern distribution
- Recommendations for improvement

### 7. Footer

- Report generation attribution

## Example Report Output

```markdown
# SAP RAP Pattern Analysis Report

## Repository Information

- **Repository:** https://github.com/SAP-samples/abap-platform-rap-workshops
- **Branch:** main
- **Analysis Date:** 2024-01-15T10:30:00

## Summary

- **Total Files Analyzed:** 25
- **CDS Views:** 10
- **Behavior Definitions:** 8
- **UI Annotations:** 7
- **Patterns Found:** 45

## CDS View Patterns

Found 10 cds pattern(s).

### 1. ZI_TRAVEL_M (basic)

**File:** `src/zi_travel_m.ddls.asddls`

**View Type:** basic
**Naming Pattern:** custom_z

**Annotations:** 5 found

- `@EndUserText.label`: 'Travel View'
- `@AccessControl.authorizationCheck`: #CHECK
  ...

**Code Example:**

\`\`\`abap
@EndUserText.label: 'Travel View'
@AccessControl.authorizationCheck: #CHECK
define root view entity ZI_TRAVEL_M
as select from /dmo/travel
{
key travel_id as TravelID,
agency_id as AgencyID
}
\`\`\`

...
```

## Usage Tips

1. **Complete Analysis Results**: Ensure all analyzer results are included in the analysis_results dictionary for a comprehensive report

2. **Custom Sections**: Use `format_pattern_section()` to create custom sections with consistent formatting

3. **Code Examples**: Code examples are automatically generated based on the patterns detected in your analysis

4. **Error Handling**: The generator includes error handling and will return an error report if generation fails

5. **Large Reports**: For large repositories with many patterns, the report may be extensive. Consider filtering patterns before generating the report.

## Integration

The PatternReportGenerator integrates with:

- **CDSViewAnalyzer**: Formats CDS view analysis results
- **BehaviorDefinitionAnalyzer**: Formats behavior definition results
- **UIAnnotationAnalyzer**: Formats UI annotation results
- **NamingConventionDetector**: Formats naming convention analysis

## Error Handling

The generator includes comprehensive error handling:

- Logs errors using the logging module
- Returns error report if generation fails
- Handles missing or incomplete data gracefully
- Provides default values for optional fields

## Performance Considerations

- Report generation is synchronous
- Large analysis results may take time to format
- Consider limiting the number of examples shown per pattern
- The generator limits examples to 5 items per section by default
