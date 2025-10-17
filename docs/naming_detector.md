# Naming Convention Detector Documentation

## Overview

The `NamingConventionDetector` class analyzes naming conventions across SAP RAP projects to identify patterns, measure consistency, and provide recommendations for improvement.

## Features

- **Entity Prefix Detection**: Identifies common entity prefixes (ZI*, ZC*, I*, C*, namespace patterns)
- **View Naming Analysis**: Detects view layer conventions (interface, consumption, projection)
- **Field Naming Patterns**: Analyzes field naming cases (PascalCase, camelCase, snake_case)
- **Consistency Scoring**: Calculates an overall consistency score (0.0 to 1.0)
- **Recommendations**: Provides actionable recommendations for improving naming consistency

## Usage

### Basic Usage

```python
from analyzers.naming_detector import NamingConventionDetector

# Initialize the detector
detector = NamingConventionDetector()

# Prepare file analysis results
files = [
    {
        "entity_name": "ZI_TRAVEL_M",
        "view_type": "basic",
        "fields": [
            {"name": "TravelID", "is_key": True},
            {"name": "AgencyID", "is_key": False},
            {"name": "CustomerID", "is_key": False}
        ]
    },
    {
        "entity_name": "ZC_TRAVEL_M",
        "view_type": "consumption",
        "fields": [
            {"name": "TravelID", "is_key": True},
            {"name": "AgencyName", "is_key": False}
        ]
    }
]

# Detect naming patterns
result = detector.detect_patterns(files)

print(f"Entity Prefix: {result['entity_prefix']}")
print(f"View Naming: {result['view_naming']}")
print(f"Field Naming: {result['field_naming']}")
print(f"Consistency Score: {result['consistency_score']}")
print(f"Recommendations: {result['recommendations']}")
```

## Input Format

The `detect_patterns` method expects a list of dictionaries, where each dictionary represents a file analysis result:

```python
{
    "entity_name": str,          # Name of the CDS entity
    "view_type": str,            # Type of view (basic, composite, consumption)
    "fields": List[Dict],        # List of field definitions
    "file_path": str             # Optional: path to the file
}
```

Each field in the `fields` list should have:

```python
{
    "name": str,                 # Field name or alias
    "alias": str,                # Field alias (optional)
    "is_key": bool,              # Whether it's a key field
    "is_association": bool       # Whether it's an association reference
}
```

## Output Format

The method returns a dictionary with the following structure:

```python
{
    "entity_prefix": str,              # Dominant entity prefix pattern
    "view_naming": str,                # View naming convention
    "field_naming": str,               # Dominant field naming case
    "consistency_score": float,        # Overall consistency (0.0 to 1.0)
    "entity_patterns": {
        "dominant_prefix": str,
        "prefix_counts": Dict[str, int],
        "prefix_consistency": float,
        "total_entities": int,
        "view_type_mapping": Dict[str, str]
    },
    "field_patterns": {
        "dominant_case": str,
        "case_counts": Dict[str, int],
        "case_consistency": float,
        "total_fields": int,
        "common_prefixes": List[Dict],
        "common_suffixes": List[Dict]
    },
    "recommendations": List[str]
}
```

## Detected Patterns

### Entity Prefix Patterns

- **ZI\_**, **ZC\_**, **ZP\_**: Custom Z prefix with layer indicator
- **I\_**, **C\_**, **P\_**: SAP standard with layer indicator
- **/NAMESPACE/I\_**, **/NAMESPACE/C\_**: Namespace with layer
- **Z**: Generic custom prefix
- **none**: No clear prefix pattern

### View Naming Conventions

- **custom_z_with_layers**: Uses ZI*/ZC* prefixes for interface and consumption views
- **sap_standard_with_layers**: Uses I*/C* prefixes for interface and consumption views
- **interface_only**: Only interface views detected
- **consumption_only**: Only consumption views detected
- **unknown**: No clear convention detected

### Field Naming Cases

- **PascalCase**: FirstName, TravelID
- **camelCase**: firstName, travelId
- **snake_case**: first_name, travel_id
- **UPPER_CASE**: FIRST_NAME, TRAVEL_ID
- **lowercase**: firstname, travelid
- **mixed**: Inconsistent casing

## Consistency Scoring

The consistency score is calculated based on three factors:

1. **Entity Prefix Consistency** (35% weight): How consistently entity prefixes are used
2. **View Naming Convention** (30% weight): Whether a clear view layer convention is followed
3. **Field Naming Consistency** (35% weight): How consistently field naming cases are used

### Score Interpretation

- **0.8 - 1.0**: Excellent consistency
- **0.6 - 0.79**: Good consistency with minor improvements needed
- **0.0 - 0.59**: Poor consistency, standardization recommended

## Examples

### Example 1: Well-Structured Project

```python
files = [
    {"entity_name": "ZI_PRODUCT", "view_type": "basic",
     "fields": [{"name": "ProductID"}, {"name": "ProductName"}]},
    {"entity_name": "ZI_CUSTOMER", "view_type": "basic",
     "fields": [{"name": "CustomerID"}, {"name": "CustomerName"}]},
    {"entity_name": "ZC_PRODUCT", "view_type": "consumption",
     "fields": [{"name": "ProductID"}, {"name": "ProductName"}]},
    {"entity_name": "ZC_CUSTOMER", "view_type": "consumption",
     "fields": [{"name": "CustomerID"}, {"name": "CustomerName"}]}
]

result = detector.detect_patterns(files)
# Result:
# {
#     "entity_prefix": "ZI_",
#     "view_naming": "custom_z_with_layers",
#     "field_naming": "PascalCase",
#     "consistency_score": 0.95,
#     "recommendations": [
#         "Excellent naming consistency! Your project follows clear conventions."
#     ]
# }
```

### Example 2: Inconsistent Project

```python
files = [
    {"entity_name": "ZI_PRODUCT", "view_type": "basic",
     "fields": [{"name": "product_id"}, {"name": "ProductName"}]},
    {"entity_name": "ZCUSTOMER", "view_type": "basic",
     "fields": [{"name": "customerId"}, {"name": "customer_name"}]},
    {"entity_name": "I_ORDER", "view_type": "basic",
     "fields": [{"name": "OrderID"}, {"name": "order_date"}]}
]

result = detector.detect_patterns(files)
# Result:
# {
#     "entity_prefix": "ZI_",
#     "view_naming": "interface_only",
#     "field_naming": "snake_case",
#     "consistency_score": 0.45,
#     "recommendations": [
#         "Naming consistency needs improvement. Consider standardizing conventions.",
#         "Consider standardizing entity prefixes...",
#         "Field naming case is inconsistent...",
#         "Consider implementing both interface and consumption view layers..."
#     ]
# }
```

## Integration with Other Analyzers

The naming detector works best when combined with results from other analyzers:

```python
from analyzers.cds_analyzer import CDSViewAnalyzer
from analyzers.naming_detector import NamingConventionDetector

cds_analyzer = CDSViewAnalyzer()
naming_detector = NamingConventionDetector()

# Analyze multiple CDS files
cds_results = []
for file_path, file_content in cds_files:
    result = cds_analyzer.analyze(file_content, file_path)
    cds_results.append(result)

# Detect naming patterns across all files
naming_patterns = naming_detector.detect_patterns(cds_results)
```

## Best Practices

1. **Analyze Multiple Files**: The detector works best with at least 5-10 files for accurate pattern detection
2. **Include All View Types**: Include both interface and consumption views for comprehensive analysis
3. **Regular Analysis**: Run naming convention analysis regularly to maintain consistency
4. **Follow Recommendations**: Use the generated recommendations to improve project consistency

## Error Handling

The detector handles errors gracefully:

```python
result = detector.detect_patterns([])
# Returns: {"entity_prefix": "unknown", ..., "recommendations": ["No files provided for analysis"]}

result = detector.detect_patterns([{"invalid": "data"}])
# Returns: {"entity_prefix": "unknown", ..., "consistency_score": 0.0}
```

## Logging

The detector uses Python's logging module:

```python
import logging

logging.basicConfig(level=logging.INFO)
detector = NamingConventionDetector()
# Logs will be output for any errors during analysis
```
