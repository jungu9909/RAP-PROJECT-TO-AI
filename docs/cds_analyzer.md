# CDS View Analyzer

## Overview

The CDS View Analyzer is a component of the SAP RAP Pattern Analyzer that extracts and analyzes patterns from CDS (Core Data Services) view files. It identifies entity names, view types, annotations, associations, fields, and naming conventions.

## Features

- **Entity Name Extraction**: Identifies the CDS entity name from view definitions
- **View Type Detection**: Classifies views as basic, composite, or consumption
- **Annotation Extraction**: Parses all annotations including UI, metadata, and access control
- **Association Analysis**: Extracts relationships between entities with cardinality and conditions
- **Field Parsing**: Identifies all fields including key fields, aliases, and association references
- **Naming Pattern Detection**: Recognizes SAP standard, custom Z, and namespace patterns

## Usage

### Basic Usage

```python
from src.analyzers import CDSViewAnalyzer

# Create analyzer instance
analyzer = CDSViewAnalyzer()

# Read CDS view content
with open('path/to/view.cds', 'r') as f:
    content = f.read()

# Analyze the view
result = analyzer.analyze(content, file_path='path/to/view.cds')

# Access results
print(f"Entity: {result['entity_name']}")
print(f"View Type: {result['view_type']}")
print(f"Annotations: {len(result['annotations'])}")
print(f"Associations: {len(result['associations'])}")
print(f"Fields: {len(result['fields'])}")
```

### Extract Specific Components

```python
# Extract only annotations
annotations = analyzer.extract_annotations(content)
for ann in annotations:
    print(f"{ann['name']}: {ann['value']}")

# Extract only associations
associations = analyzer.extract_associations(content)
for assoc in associations:
    print(f"{assoc['alias']} -> {assoc['target_entity']} [{assoc['cardinality']}]")
```

## Output Format

### Analysis Result

```python
{
    "file_path": str,              # Path to the CDS file
    "entity_name": str,            # Name of the CDS entity
    "view_type": str,              # "basic", "composite", or "consumption"
    "annotations": List[Dict],     # List of annotations
    "associations": List[Dict],    # List of associations
    "fields": List[Dict],          # List of fields
    "naming_pattern": str,         # Detected naming pattern
    "error": str                   # Error message (only if analysis failed)
}
```

### Annotation Structure

```python
{
    "name": str,                   # Annotation name (e.g., "EndUserText.label")
    "value": str,                  # Annotation value
    "parameters": Dict[str, str]   # Parsed parameters (if any)
}
```

### Association Structure

```python
{
    "cardinality": str,            # e.g., "0..1", "1..*"
    "target_entity": str,          # Target entity name
    "alias": str,                  # Association alias (e.g., "_Agency")
    "on_condition": str            # ON clause condition
}
```

### Field Structure

```python
{
    "name": str,                   # Field name/alias
    "source": str,                 # Source field name
    "alias": str,                  # Field alias
    "is_key": bool,                # Whether it's a key field
    "is_association": bool         # Whether it's an association reference
}
```

## View Type Detection

The analyzer detects three types of CDS views:

### Basic Views

- Interface views that provide basic data access
- Typically start with `I_` or `ZI_`
- Often marked with `define root view entity`
- Example: `ZI_TRAVEL_M`

### Composite Views

- Views that combine multiple data sources
- May include joins or multiple select statements
- Example: Views with complex data aggregation

### Consumption Views

- Views designed for UI consumption
- Typically start with `C_` or `ZC_`
- Often contain UI annotations
- Example: `ZC_TRAVEL_M`

## Naming Pattern Detection

The analyzer recognizes the following naming patterns:

- **sap_standard**: SAP standard entities (e.g., `I_Product`, `C_SalesOrder`)
- **custom_z**: Custom Z entities (e.g., `ZI_TRAVEL`, `ZC_BOOKING`)
- **namespace**: Namespaced entities (e.g., `/DMO/I_Travel`)
- **custom**: Generic custom entities starting with Z
- **other**: Other naming patterns

## Supported Annotations

The analyzer extracts all CDS annotations, including:

- **Metadata**: `@EndUserText.label`, `@Metadata.allowExtensions`
- **Access Control**: `@AccessControl.authorizationCheck`
- **Object Model**: `@ObjectModel.semanticKey`, `@ObjectModel.representativeKey`
- **UI**: `@UI.headerInfo`, `@UI.lineItem`, `@UI.fieldGroup`, `@UI.facet`
- **Search**: `@Search.searchable`, `@Search.defaultSearchElement`
- **Analytics**: `@Analytics.dataCategory`, `@Analytics.query`

## Example CDS Views

### Basic Interface View

```cds
@EndUserText.label: 'Travel View'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
define root view entity ZI_TRAVEL_M
  as select from /dmo/travel as Travel
  association [0..1] to /DMO/I_Agency as _Agency
    on $projection.AgencyID = _Agency.AgencyID
{
  key travel_id as TravelID,
      agency_id as AgencyID,
      customer_id as CustomerID,
      _Agency
}
```

### Consumption View with UI Annotations

```cds
@EndUserText.label: 'Travel Consumption View'
@UI.headerInfo: { typeName: 'Travel', typeNamePlural: 'Travels' }
define view entity ZC_TRAVEL_M
  as projection on ZI_TRAVEL_M
{
  key TravelID,
      @UI.lineItem: [{ position: 10, importance: #HIGH }]
      AgencyID,
      @UI.lineItem: [{ position: 20 }]
      CustomerID
}
```

## Error Handling

The analyzer handles errors gracefully:

- Returns partial results when possible
- Includes an `error` field in the result when entity name cannot be extracted
- Logs errors for debugging
- Never throws exceptions to the caller

## Testing

Run the test suite:

```bash
python -m pytest tests/test_cds_analyzer.py -v
```

## Requirements

- Python 3.10+
- No external dependencies (uses standard library only)

## Related Components

- **BehaviorDefinitionAnalyzer**: Analyzes behavior definitions
- **UIAnnotationAnalyzer**: Specialized UI annotation analysis
- **NamingConventionDetector**: Detects naming patterns across multiple files
