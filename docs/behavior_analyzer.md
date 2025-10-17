# Behavior Definition Analyzer

## Overview

The `BehaviorDefinitionAnalyzer` is a component of the SAP RAP Pattern Analyzer that analyzes behavior definition files (`.bdef`) and extracts patterns including behavior types, actions, validations, determinations, and features.

## Features

- **Behavior Type Detection**: Identifies managed, unmanaged, projection, and abstract behavior definitions
- **Action Extraction**: Extracts all actions including factory and internal actions with parameters and results
- **Validation Extraction**: Identifies validations with their triggers, fields, and operations
- **Determination Extraction**: Extracts determinations with their triggers and affected fields
- **Feature Detection**: Detects enabled features like draft, etag, lock, authorization, numbering, etc.

## Usage

### Basic Usage

```python
from src.analyzers.behavior_analyzer import BehaviorDefinitionAnalyzer

# Create analyzer instance
analyzer = BehaviorDefinitionAnalyzer()

# Analyze a behavior definition file
with open('path/to/behavior.bdef', 'r') as f:
    content = f.read()

result = analyzer.analyze(content, 'behavior.bdef')

# Access the results
print(f"Entity: {result['entity_name']}")
print(f"Type: {result['behavior_type']}")
print(f"Features: {result['features']}")
print(f"Actions: {len(result['actions'])}")
print(f"Validations: {len(result['validations'])}")
print(f"Determinations: {len(result['determinations'])}")
```

### Result Structure

The `analyze()` method returns a dictionary with the following structure:

```python
{
    "file_path": str,              # Path to the analyzed file
    "entity_name": str,            # Name of the entity (e.g., "ZI_TRAVEL_M")
    "behavior_type": str,          # Type: "managed", "unmanaged", "projection", "abstract", "unknown"
    "actions": [                   # List of actions
        {
            "name": str,           # Action name
            "is_internal": bool,   # Whether it's an internal action
            "is_factory": bool,    # Whether it's a factory action
            "parameters": str,     # Parameter type (optional)
            "result": str          # Result cardinality (optional)
        }
    ],
    "validations": [               # List of validations
        {
            "name": str,           # Validation name
            "trigger": str,        # Trigger: "save" or "modify"
            "fields": [str],       # List of field names
            "operations": [str]    # List of operations: "create", "update", "delete"
        }
    ],
    "determinations": [            # List of determinations
        {
            "name": str,           # Determination name
            "trigger": str,        # Trigger: "save" or "modify"
            "fields": [str],       # List of field names
            "operations": [str]    # List of operations
        }
    ],
    "features": [str],             # List of enabled features
    "error": str                   # Error message (optional, only if analysis failed)
}
```

## Behavior Types

### Managed Behavior

Managed behaviors provide automatic CRUD operations with framework-managed persistence.

```abap
managed implementation in class zbp_i_travel_m unique;
strict ( 2 );

define behavior for ZI_TRAVEL_M alias Travel
persistent table /dmo/travel
lock master
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;
}
```

**Detected as**: `"managed"`

### Unmanaged Behavior

Unmanaged behaviors require custom implementation for all operations.

```abap
unmanaged implementation in class zbp_i_custom unique;

define behavior for ZI_CUSTOM_ENTITY alias CustomEntity
{
  create;
  update;
  delete;
}
```

**Detected as**: `"unmanaged"`

### Projection Behavior

Projection behaviors are used for consumption views and delegate to underlying behaviors.

```abap
projection;

define behavior for ZC_TRAVEL_M alias TravelProjection
use etag
{
  use create;
  use update;
  use delete;
}
```

**Detected as**: `"projection"`

## Actions

Actions define operations that can be performed on entities.

### Standard Action

```abap
action acceptTravel;
```

**Extracted as**:

```python
{
    "name": "acceptTravel",
    "is_internal": False,
    "is_factory": False,
    "parameters": None,
    "result": None
}
```

### Action with Result

```abap
action acceptTravel result [1] $self;
```

**Extracted as**:

```python
{
    "name": "acceptTravel",
    "is_internal": False,
    "is_factory": False,
    "parameters": None,
    "result": "1"
}
```

### Action with Parameters and Result

```abap
action processData parameter ZI_PROCESS_PARAM result [0..*] ZI_RESULT;
```

**Extracted as**:

```python
{
    "name": "processData",
    "is_internal": False,
    "is_factory": False,
    "parameters": "ZI_PROCESS_PARAM",
    "result": "0..*"
}
```

### Internal Action

```abap
internal action recalculateTotalPrice;
```

**Extracted as**:

```python
{
    "name": "recalculateTotalPrice",
    "is_internal": True,
    "is_factory": False,
    "parameters": None,
    "result": None
}
```

### Factory Action

```abap
factory action createFromTemplate parameter ZI_TEMPLATE;
```

**Extracted as**:

```python
{
    "name": "createFromTemplate",
    "is_internal": False,
    "is_factory": True,
    "parameters": "ZI_TEMPLATE",
    "result": None
}
```

## Validations

Validations define checks that are executed at specific points in the lifecycle.

### Validation on Save

```abap
validation validateAgency on save { field AgencyID; create; }
```

**Extracted as**:

```python
{
    "name": "validateAgency",
    "trigger": "save",
    "fields": ["AgencyID"],
    "operations": ["create"]
}
```

### Validation with Multiple Fields

```abap
validation validateDates on save {
    field BeginDate, EndDate, BookingDate;
    create;
    update;
}
```

**Extracted as**:

```python
{
    "name": "validateDates",
    "trigger": "save",
    "fields": ["BeginDate", "EndDate", "BookingDate"],
    "operations": ["create", "update"]
}
```

## Determinations

Determinations define automatic field calculations or updates.

### Determination on Modify

```abap
determination calculateTotalPrice on modify { field BookingFee, CurrencyCode; }
```

**Extracted as**:

```python
{
    "name": "calculateTotalPrice",
    "trigger": "modify",
    "fields": ["BookingFee", "CurrencyCode"],
    "operations": []
}
```

### Determination on Save

```abap
determination setInitialStatus on save { create; }
```

**Extracted as**:

```python
{
    "name": "setInitialStatus",
    "trigger": "save",
    "fields": [],
    "operations": ["create"]
}
```

## Features

The analyzer detects the following features:

| Feature            | Detection Pattern           | Description                  |
| ------------------ | --------------------------- | ---------------------------- |
| `draft`            | `use draft` or `with draft` | Draft handling enabled       |
| `etag`             | `etag master` or `use etag` | Optimistic locking with ETag |
| `lock`             | `lock master`               | Pessimistic locking          |
| `authorization`    | `authorization master`      | Authorization checks         |
| `numbering`        | `numbering managed`         | Managed numbering            |
| `strict`           | `strict (`                  | Strict mode enabled          |
| `persistent_table` | `persistent table`          | Persistent table specified   |
| `early_numbering`  | `early numbering`           | Early numbering strategy     |
| `late_numbering`   | `late numbering`            | Late numbering strategy      |
| `side_effects`     | `side effects`              | Side effects defined         |

### Example with Multiple Features

```abap
managed implementation in class zbp_i_booking unique;
strict ( 2 );
with draft;

define behavior for ZI_BOOKING_M alias Booking
persistent table /dmo/booking
draft table /dmo/booking_d
lock master
authorization master ( instance )
etag master LocalLastChangedAt
early numbering
{
  create;
  update;
  delete;

  side effects { field CarrierID affects field FlightPrice; }
}
```

**Detected features**:

```python
[
    "draft",
    "etag",
    "lock",
    "authorization",
    "strict",
    "persistent_table",
    "early_numbering",
    "side_effects"
]
```

## Error Handling

The analyzer includes comprehensive error handling:

```python
result = analyzer.analyze(invalid_content, "test.bdef")

if "error" in result and result["error"]:
    print(f"Analysis failed: {result['error']}")
else:
    print("Analysis successful")
```

Common error scenarios:

- Empty or invalid content
- Missing entity name
- Malformed behavior definition syntax

## Integration with Other Components

The `BehaviorDefinitionAnalyzer` is designed to work alongside other analyzers:

```python
from src.analyzers import CDSViewAnalyzer, BehaviorDefinitionAnalyzer

cds_analyzer = CDSViewAnalyzer()
behavior_analyzer = BehaviorDefinitionAnalyzer()

# Analyze CDS view
cds_result = cds_analyzer.analyze(cds_content, "view.cds")

# Analyze corresponding behavior definition
behavior_result = behavior_analyzer.analyze(behavior_content, "behavior.bdef")

# Compare entity names
if cds_result["entity_name"] == behavior_result["entity_name"]:
    print("CDS view and behavior definition match")
```

## Best Practices

1. **Always check for errors**: Verify the `error` field in the result before processing
2. **Use file paths**: Provide meaningful file paths for better traceability
3. **Handle missing data**: Check if lists are empty before iterating
4. **Log analysis results**: Use the built-in logger for debugging

## Example: Complete Analysis

```python
from src.analyzers.behavior_analyzer import BehaviorDefinitionAnalyzer

analyzer = BehaviorDefinitionAnalyzer()

behavior_content = """
managed implementation in class zbp_i_travel_m unique;
strict ( 2 );

define behavior for ZI_TRAVEL_M alias Travel
persistent table /dmo/travel
lock master
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  action acceptTravel result [1] $self;
  internal action recalculateTotalPrice;

  validation validateAgency on save { field AgencyID; create; }
  determination calculateTotalPrice on modify { field BookingFee; }
}
"""

result = analyzer.analyze(behavior_content, "zi_travel_m.bdef")

# Print summary
print(f"Behavior Definition Analysis for {result['entity_name']}")
print(f"Type: {result['behavior_type']}")
print(f"\nFeatures: {', '.join(result['features'])}")
print(f"\nActions: {len(result['actions'])}")
for action in result['actions']:
    print(f"  - {action['name']}")

print(f"\nValidations: {len(result['validations'])}")
for validation in result['validations']:
    print(f"  - {validation['name']} (on {validation['trigger']})")

print(f"\nDeterminations: {len(result['determinations'])}")
for determination in result['determinations']:
    print(f"  - {determination['name']} (on {determination['trigger']})")
```

## See Also

- [CDS View Analyzer](cds_analyzer.md)
- [GitHub Client](github_client.md)
- [File Fetcher](file_fetcher.md)
