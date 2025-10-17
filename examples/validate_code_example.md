# validate_generated_code Tool Example

This example demonstrates how to use the `validate_generated_code` MCP tool to validate generated SAP RAP code.

## Tool Overview

The `validate_generated_code` tool validates generated SAP RAP code against:
- SAP naming conventions
- Required annotations
- Best practices
- Code quality standards

It provides:
- Quality score (0-100)
- List of issues with severity levels (error, warning, info)
- Improvement suggestions
- Best practices compliance report

## Example 1: Validate CDS View

### Input

```json
{
  "code": "@EndUserText.label: 'Product View'\n@AccessControl.authorizationCheck: #CHECK\n@Metadata.allowExtensions: true\ndefine root view entity ZI_PRODUCT\n  as select from z_product\n{\n  key product_id as ProductId,\n      product_name as ProductName,\n      price as Price,\n      currency as Currency\n}",
  "code_type": "cds_view",
  "check_best_practices": true
}
```

### Output

```json
{
  "status": "success",
  "validation_result": {
    "is_valid": true,
    "quality_score": 92.0,
    "issues": [
      {
        "severity": "info",
        "message": "Field 'ProductId' should use CamelCase naming",
        "category": "naming",
        "suggestion": "Consider renaming to ProductId"
      }
    ],
    "suggestions": [
      "Consider adding @ObjectModel.semanticKey for better user experience"
    ],
    "best_practices_compliance": {
      "followed_practices": [
        "Using 'root view entity' for main entity",
        "Using proper 'as select from' syntax"
      ],
      "total_practices_checked": 2
    },
    "statistics": {
      "total_lines": 9,
      "total_issues": 1,
      "errors": 0,
      "warnings": 0,
      "info": 1,
      "code_type": "cds_view",
      "field_count": 4,
      "association_count": 0,
      "annotation_count": 3
    }
  }
}
```

## Example 2: Validate Behavior Definition

### Input

```json
{
  "code": "managed implementation in class zbp_i_product unique;\nstrict ( 2 );\n\ndefine behavior for ZI_PRODUCT alias Product\npersistent table z_product\nlock master\netag master last_changed_at\n{\n  create;\n  update;\n  delete;\n\n  field ( readonly ) product_id;\n  field ( mandatory ) product_name;\n\n  validation validatePrice on save { field price; }\n  determination setDefaultCurrency on modify { field currency; }\n\n  mapping for z_product\n  {\n    ProductId = product_id;\n    ProductName = product_name;\n    Price = price;\n    Currency = currency;\n  }\n}",
  "code_type": "behavior_definition",
  "check_best_practices": true
}
```

### Output

```json
{
  "status": "success",
  "validation_result": {
    "is_valid": true,
    "quality_score": 98.0,
    "issues": [],
    "suggestions": [],
    "best_practices_compliance": {
      "followed_practices": [
        "Using strict mode for behavior definition",
        "Using ETag for optimistic concurrency control",
        "Implementing lock master for concurrent access",
        "Using field controls for data integrity"
      ],
      "total_practices_checked": 4
    },
    "statistics": {
      "total_lines": 27,
      "total_issues": 0,
      "errors": 0,
      "warnings": 0,
      "info": 0,
      "code_type": "behavior_definition",
      "validation_count": 1,
      "determination_count": 1,
      "action_count": 0
    }
  }
}
```

## Example 3: Validate Service Definition with Issues

### Input

```json
{
  "code": "define service ZPRODUCT_SERVICE {\n  expose ZI_PRODUCT as Product;\n}",
  "code_type": "service_definition",
  "check_best_practices": true
}
```

### Output

```json
{
  "status": "success",
  "validation_result": {
    "is_valid": false,
    "quality_score": 75.0,
    "issues": [
      {
        "severity": "error",
        "message": "Service name 'ZPRODUCT_SERVICE' must start with Z_ or Y_",
        "category": "naming"
      },
      {
        "severity": "error",
        "message": "Missing required annotation: @EndUserText.label",
        "category": "annotations",
        "suggestion": "Add @EndUserText.label annotation"
      }
    ],
    "suggestions": [
      "Service name 'ZPRODUCT_SERVICE' should end with _O2 (OData V2) or _O4 (OData V4)"
    ],
    "best_practices_compliance": {
      "followed_practices": [
        "Using expose to publish entities",
        "Using aliases for user-friendly entity names"
      ],
      "total_practices_checked": 2
    },
    "statistics": {
      "total_lines": 3,
      "total_issues": 2,
      "errors": 2,
      "warnings": 0,
      "info": 0,
      "code_type": "service_definition"
    }
  }
}
```

## Example 4: Validate Code Without Best Practices Check

### Input

```json
{
  "code": "define view entity ZC_PRODUCT\n  as select from ZI_PRODUCT\n{\n  key ProductId,\n      ProductName,\n      Price,\n      Currency\n}",
  "code_type": "cds_view",
  "check_best_practices": false
}
```

### Output

```json
{
  "status": "success",
  "validation_result": {
    "is_valid": false,
    "quality_score": 80.0,
    "issues": [
      {
        "severity": "error",
        "message": "Missing required annotation: @AccessControl.authorizationCheck",
        "category": "annotations",
        "suggestion": "Add @AccessControl.authorizationCheck annotation"
      },
      {
        "severity": "error",
        "message": "Missing required annotation: @EndUserText.label",
        "category": "annotations",
        "suggestion": "Add @EndUserText.label annotation"
      }
    ],
    "suggestions": [],
    "best_practices_compliance": {
      "followed_practices": [],
      "total_practices_checked": 0
    },
    "statistics": {
      "total_lines": 8,
      "total_issues": 2,
      "errors": 2,
      "warnings": 0,
      "info": 0,
      "code_type": "cds_view",
      "field_count": 4,
      "association_count": 0,
      "annotation_count": 0
    }
  }
}
```

## Understanding the Output

### Quality Score
- **90-100**: Excellent - Follows all best practices with minimal issues
- **75-89**: Good - Minor improvements needed
- **60-74**: Fair - Several issues to address
- **Below 60**: Poor - Significant improvements required

### Issue Severity Levels
- **error**: Must be fixed - violates required standards
- **warning**: Should be fixed - deviates from best practices
- **info**: Optional improvement - suggestions for better code

### Best Practices Compliance
Lists all SAP RAP best practices that the code follows, helping you understand what's done well.

## Integration with Code Generation

The `validate_generated_code` tool is designed to work seamlessly with other code generation tools:

```
generate_cds_views → validate_generated_code
generate_behavior_definition → validate_generated_code
generate_service_definition → validate_generated_code
```

This allows you to verify the quality of generated code before deployment.

## Error Handling

### Invalid Code Type

```json
{
  "status": "error",
  "validation_result": {},
  "error": "Validation error: code_type must be one of ['cds_view', 'behavior_definition', 'behavior_implementation', 'service_definition', 'service_binding', 'table_definition']"
}
```

### Empty Code

```json
{
  "status": "error",
  "validation_result": {},
  "error": "Validation error: code cannot be empty"
}
```

## Tips for High-Quality Code

1. **Always include required annotations**: @EndUserText.label, @AccessControl.authorizationCheck
2. **Follow SAP naming conventions**: Use Z_ or Y_ prefix, ZI_ for interface views, ZC_ for consumption views
3. **Use strict mode in behavior definitions**: Ensures better error detection
4. **Implement ETag for concurrency control**: Prevents data conflicts
5. **Add field controls**: Use readonly, mandatory for data integrity
6. **Include validations and determinations**: Ensures data quality
7. **Use CamelCase for field names**: Improves readability
8. **Add metadata extensions support**: @Metadata.allowExtensions for consumption views
