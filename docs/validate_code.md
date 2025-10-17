# validate_generated_code Tool Documentation

## Overview

The `validate_generated_code` MCP tool validates generated SAP RAP code against best practices, naming conventions, and quality standards. It provides comprehensive analysis including quality scores, issue identification, and improvement suggestions.

## Purpose

This tool ensures that generated SAP RAP code:
- Follows SAP naming conventions
- Includes all required annotations
- Adheres to RAP best practices
- Maintains high code quality standards
- Is ready for deployment

## Input Parameters

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `code` | string | The generated code to validate (must not be empty) |
| `code_type` | string | Type of code being validated (see supported types below) |

### Optional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `check_best_practices` | boolean | `true` | Whether to check for SAP RAP best practices compliance |

### Supported Code Types

- `cds_view` - CDS Data Definition (Interface or Consumption views)
- `behavior_definition` - Behavior Definition (.bdef)
- `behavior_implementation` - Behavior Implementation (ABAP class)
- `service_definition` - Service Definition (.srvd)
- `service_binding` - Service Binding (.srvb)
- `table_definition` - Database Table Definition

## Output Structure

```json
{
  "status": "success" | "error",
  "validation_result": {
    "is_valid": boolean,
    "quality_score": number,
    "issues": [
      {
        "severity": "error" | "warning" | "info",
        "message": string,
        "category": string,
        "line": number (optional),
        "suggestion": string (optional),
        "code": string (optional)
      }
    ],
    "suggestions": [string],
    "best_practices_compliance": {
      "followed_practices": [string],
      "total_practices_checked": number
    },
    "statistics": {
      "total_lines": number,
      "total_issues": number,
      "errors": number,
      "warnings": number,
      "info": number,
      "code_type": string,
      // Additional code-specific statistics
    }
  },
  "error": string (optional)
}
```

## Validation Checks

### 1. Naming Conventions

#### CDS Views
- Must start with Z or Y (customer namespace)
- Interface views should use ZI_ prefix
- Consumption views should use ZC_ prefix
- View names should be uppercase
- Field names should use CamelCase

#### Behavior Definitions
- Implementation class must start with ZBP_
- Should follow ZBP_I_ or ZBP_C_ pattern

#### Service Definitions
- Must start with Z_ or Y_
- Should end with _O2 (OData V2) or _O4 (OData V4)

#### Service Bindings
- Must follow service naming conventions
- Should indicate binding type in name

### 2. Required Annotations

#### CDS Views
- `@AccessControl.authorizationCheck` - Required for all views
- `@EndUserText.label` - Required for all views
- `@Metadata.allowExtensions` - Recommended for consumption views

#### Service Definitions
- `@EndUserText.label` - Required

#### Service Bindings
- `@EndUserText.label` - Required

### 3. Best Practices (when enabled)

#### CDS Views
- Use `root view entity` for main entities
- Use `as select from` syntax
- Implement associations for relationships
- Add value help definitions
- Enable search functionality with `@Search.searchable`
- Use semantic keys with `@ObjectModel.semanticKey`
- Implement draft for transactional processing

#### Behavior Definitions
- Use strict mode: `strict ( 2 );`
- Implement ETag for optimistic concurrency: `etag master`
- Use lock master for concurrent access: `lock master`
- Implement authorization checks: `authorization master`
- Use field controls: `field ( readonly )`, `field ( mandatory )`
- Add validations for data quality
- Add determinations for automatic field population

#### Service Definitions
- Use `expose` to publish entities
- Use aliases for user-friendly names

#### Service Bindings
- Specify explicit binding type
- Specify Fiori app type for UI bindings

## Quality Score Calculation

The quality score (0-100) is calculated based on:

### Deductions
- **Error**: -10 points per error
- **Warning**: -5 points per warning
- **Info**: -2 points per info issue

### Bonuses
- **@EndUserText.label**: +2 points
- **Associations in CDS views**: +3 points
- **Search support**: +2 points
- **Strict mode in behavior**: +5 points
- **ETag implementation**: +3 points

### Score Ranges
- **90-100**: Excellent - Production ready
- **75-89**: Good - Minor improvements recommended
- **60-74**: Fair - Several issues to address
- **Below 60**: Poor - Significant improvements required

## Issue Categories

| Category | Description |
|----------|-------------|
| `naming` | Naming convention violations |
| `annotations` | Missing or incorrect annotations |
| `best_practices` | Best practice recommendations |
| `structure` | Code structure issues |
| `general` | General code quality issues |

## Usage Examples

### Example 1: Validate CDS View

```python
result = await validate_generated_code(
    code="""
@EndUserText.label: 'Product View'
@AccessControl.authorizationCheck: #CHECK
define root view entity ZI_PRODUCT
  as select from z_product
{
  key product_id as ProductId,
      product_name as ProductName
}
""",
    code_type="cds_view",
    check_best_practices=True
)

print(f"Quality Score: {result['validation_result']['quality_score']}")
print(f"Is Valid: {result['validation_result']['is_valid']}")
```

### Example 2: Validate Behavior Definition

```python
result = await validate_generated_code(
    code="""
managed implementation in class zbp_i_product unique;
strict ( 2 );

define behavior for ZI_PRODUCT alias Product
persistent table z_product
lock master
etag master last_changed_at
{
  create;
  update;
  delete;
  
  field ( readonly ) product_id;
  validation validatePrice on save { field price; }
}
""",
    code_type="behavior_definition",
    check_best_practices=True
)
```

### Example 3: Quick Validation (No Best Practices)

```python
result = await validate_generated_code(
    code=service_definition_code,
    code_type="service_definition",
    check_best_practices=False  # Only check required standards
)
```

## Integration with Code Generation

The validator is designed to work with all code generation tools:

```
┌─────────────────────┐
│ generate_table_     │
│ design              │
└──────────┬──────────┘
           │
           ↓
┌─────────────────────┐      ┌─────────────────────┐
│ generate_cds_views  │─────→│ validate_generated_ │
└──────────┬──────────┘      │ code                │
           │                 └─────────────────────┘
           ↓
┌─────────────────────┐      ┌─────────────────────┐
│ generate_behavior_  │─────→│ validate_generated_ │
│ definition          │      │ code                │
└──────────┬──────────┘      └─────────────────────┘
           │
           ↓
┌─────────────────────┐      ┌─────────────────────┐
│ generate_service_   │─────→│ validate_generated_ │
│ definition          │      │ code                │
└─────────────────────┘      └─────────────────────┘
```

## Error Handling

### Validation Errors

```json
{
  "status": "error",
  "validation_result": {},
  "error": "Validation error: code cannot be empty"
}
```

### Invalid Code Type

```json
{
  "status": "error",
  "validation_result": {},
  "error": "Validation error: code_type must be one of ['cds_view', 'behavior_definition', ...]"
}
```

### General Errors

```json
{
  "status": "error",
  "validation_result": {},
  "error": "Code validation failed: <error details>"
}
```

## Statistics by Code Type

### CDS View Statistics
- `field_count` - Number of fields in the view
- `association_count` - Number of associations
- `annotation_count` - Number of annotations

### Behavior Definition Statistics
- `validation_count` - Number of validations defined
- `determination_count` - Number of determinations defined
- `action_count` - Number of actions defined

## Best Practices Checklist

### CDS Views
- ✓ Use `root view entity` for main entities
- ✓ Include `@AccessControl.authorizationCheck`
- ✓ Include `@EndUserText.label`
- ✓ Use `@Metadata.allowExtensions` for consumption views
- ✓ Implement associations for relationships
- ✓ Add value help with `@Consumption.valueHelpDefinition`
- ✓ Enable search with `@Search.searchable`
- ✓ Use semantic keys with `@ObjectModel.semanticKey`

### Behavior Definitions
- ✓ Use `strict ( 2 );` mode
- ✓ Implement `etag master` for concurrency control
- ✓ Implement `lock master` for concurrent access
- ✓ Use field controls (readonly, mandatory)
- ✓ Add validations for data quality
- ✓ Add determinations for automatic values
- ✓ Implement authorization checks

### Service Definitions
- ✓ Include `@EndUserText.label`
- ✓ Use `expose` to publish entities
- ✓ Use meaningful aliases
- ✓ Follow naming convention (Z_*_O2 or Z_*_O4)

### Service Bindings
- ✓ Include `@EndUserText.label`
- ✓ Specify binding type explicitly
- ✓ Specify app type for UI bindings
- ✓ Follow naming conventions

## Performance Considerations

- Validation is performed synchronously
- Large code files (>10,000 lines) may take longer to validate
- Best practices checking adds minimal overhead
- Results are not cached (validate each time)

## Limitations

- Does not validate ABAP syntax (only patterns and conventions)
- Does not check database table existence
- Does not validate association targets
- Does not perform semantic analysis of business logic
- Limited to pattern matching and convention checking

## Related Tools

- `generate_cds_views` - Generate CDS views
- `generate_behavior_definition` - Generate behavior definitions
- `generate_service_definition` - Generate service definitions
- `generate_full_rap_program` - Generate complete RAP program

## Requirements

This tool implements requirements:
- 15.1: Code validation against official patterns
- 15.2: Naming convention compliance checking
- 15.3: Required annotation verification
- 15.4: Structural pattern compliance
- 15.5: Quality score calculation
- 15.6: Best practice violation detection with suggestions
