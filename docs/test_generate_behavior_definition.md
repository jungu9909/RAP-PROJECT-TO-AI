# Test Documentation: generate_behavior_definition Tool

## Overview

This document provides comprehensive test documentation for the `generate_behavior_definition` MCP tool, which generates SAP RAP Behavior Definitions from CDS views.

## Tool Information

**Tool Name:** `generate_behavior_definition`

**Purpose:** Generate SAP RAP Behavior Definition (BDEF) files from CDS views with support for managed/unmanaged scenarios, validations, determinations, and actions.

**Location:** `src/tools/generate_behavior.py`

**Dependencies:**
- `src/generators/behavior_generator.py` - BehaviorGenerator class
- CDS view output from `generate_cds_views` tool

## Input Parameters

### Required Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `cds_view` | Dict | CDS view dictionary from generate_cds_views tool | See examples below |

### Optional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `scenario` | String | "managed" | Behavior scenario: "managed" or "unmanaged" |
| `include_validations` | Boolean | true | Include validation definitions |
| `include_determinations` | Boolean | true | Include determination definitions |
| `include_actions` | Boolean | false | Include action definitions |
| `requirements` | Dict | null | Business requirements for behavior generation |

## Output Structure

```json
{
  "status": "success",
  "behavior_definition": {
    "entity_name": "ZI_PRODUCT",
    "alias": "Product",
    "scenario": "managed",
    "implementation_class": "ZBP_I_PRODUCT",
    "persistent_table": "Z_PRODUCT",
    "draft_table": "Z_PRODUCT_D",
    "code": "...",
    "validations": [...],
    "determinations": [...],
    "actions": [...],
    "features": {...}
  },
  "summary": {
    "entity_name": "ZI_PRODUCT",
    "scenario": "managed",
    "total_validations": 2,
    "total_determinations": 1,
    "total_actions": 0,
    "enabled_features": ["draft", "etag"],
    "has_draft": true,
    "has_etag": true
  }
}
```


## Test Cases

### Test Case 1: Basic Managed Scenario

**Objective:** Generate a basic managed behavior definition with default settings.

**Input:**
```json
{
  "cds_view": {
    "view_name": "ZI_PRODUCT",
    "view_type": "interface",
    "fields": [
      {
        "name": "ProductId",
        "data_type": "abap.char(10)",
        "is_key": true,
        "description": "Product ID"
      },
      {
        "name": "ProductName",
        "data_type": "abap.char(100)",
        "description": "Product Name"
      },
      {
        "name": "Price",
        "data_type": "abap.curr(15,2)",
        "description": "Price"
      }
    ],
    "table_name": "Z_PRODUCT"
  },
  "scenario": "managed",
  "include_validations": true,
  "include_determinations": true,
  "include_actions": false
}
```

**Expected Output:**
- Status: "success"
- Behavior definition with managed scenario
- Implementation class: "ZBP_I_PRODUCT"
- Persistent table: "Z_PRODUCT"
- Draft table: "Z_PRODUCT_D"
- At least 1 validation (for required fields)
- At least 1 determination (for field initialization)
- Standard CRUD operations enabled
- Draft and ETag features enabled

**Validation Points:**
- ✓ Behavior definition code is valid BDEF syntax
- ✓ Entity name matches CDS view name
- ✓ Implementation class follows naming convention (ZBP_I_*)
- ✓ Persistent table matches source table
- ✓ Draft table name follows convention (*_D)
- ✓ Validations are properly defined
- ✓ Determinations are properly defined


### Test Case 2: Unmanaged Scenario

**Objective:** Generate an unmanaged behavior definition.

**Input:**
```json
{
  "cds_view": {
    "view_name": "ZI_CUSTOMER",
    "view_type": "interface",
    "fields": [
      {
        "name": "CustomerId",
        "data_type": "abap.char(10)",
        "is_key": true
      },
      {
        "name": "CustomerName",
        "data_type": "abap.char(100)"
      }
    ],
    "table_name": "Z_CUSTOMER"
  },
  "scenario": "unmanaged",
  "include_validations": false,
  "include_determinations": false,
  "include_actions": false
}
```

**Expected Output:**
- Status: "success"
- Behavior definition with unmanaged scenario
- Implementation class: "ZBP_I_CUSTOMER"
- No draft table (unmanaged doesn't support draft)
- No validations (disabled)
- No determinations (disabled)
- Lock master required for unmanaged

**Validation Points:**
- ✓ Scenario is "unmanaged"
- ✓ No draft table generated
- ✓ Lock master is defined
- ✓ No validations in output
- ✓ No determinations in output
- ✓ Implementation class is correct

### Test Case 3: With Custom Actions

**Objective:** Generate behavior definition with custom actions.

**Input:**
```json
{
  "cds_view": {
    "view_name": "ZI_ORDER",
    "view_type": "interface",
    "fields": [
      {
        "name": "OrderId",
        "data_type": "abap.char(10)",
        "is_key": true
      },
      {
        "name": "Status",
        "data_type": "abap.char(1)"
      }
    ],
    "table_name": "Z_ORDER"
  },
  "scenario": "managed",
  "include_validations": true,
  "include_determinations": true,
  "include_actions": true,
  "requirements": {
    "actions": ["approve", "reject", "cancel"],
    "enable_draft": true,
    "enable_etag": true
  }
}
```

**Expected Output:**
- Status: "success"
- 3 custom actions defined: approve, reject, cancel
- Actions have proper signatures
- Draft and ETag enabled
- Validations and determinations included

**Validation Points:**
- ✓ All 3 actions are defined
- ✓ Action names match requirements
- ✓ Actions have result parameters
- ✓ Draft feature is enabled
- ✓ ETag feature is enabled


### Test Case 4: With Business Requirements

**Objective:** Generate behavior definition based on detailed business requirements.

**Input:**
```json
{
  "cds_view": {
    "view_name": "ZI_INVOICE",
    "view_type": "interface",
    "fields": [
      {
        "name": "InvoiceId",
        "data_type": "abap.char(10)",
        "is_key": true
      },
      {
        "name": "Amount",
        "data_type": "abap.curr(15,2)"
      },
      {
        "name": "Status",
        "data_type": "abap.char(1)"
      },
      {
        "name": "DueDate",
        "data_type": "abap.dats"
      }
    ],
    "table_name": "Z_INVOICE"
  },
  "scenario": "managed",
  "include_validations": true,
  "include_determinations": true,
  "include_actions": true,
  "requirements": {
    "enable_draft": true,
    "enable_etag": true,
    "required_fields": ["Amount", "DueDate"],
    "validations": [
      {
        "name": "validateAmount",
        "field": "Amount",
        "condition": "Amount > 0"
      },
      {
        "name": "validateDueDate",
        "field": "DueDate",
        "condition": "DueDate >= today"
      }
    ],
    "determinations": [
      {
        "name": "calculateTax",
        "trigger": "on_modify",
        "fields": ["Amount"]
      }
    ],
    "actions": ["submit", "approve", "reject"]
  }
}
```

**Expected Output:**
- Status: "success"
- 2 validations: validateAmount, validateDueDate
- 1 determination: calculateTax
- 3 actions: submit, approve, reject
- Required fields marked as mandatory
- Draft and ETag enabled

**Validation Points:**
- ✓ All specified validations are generated
- ✓ Validation names match requirements
- ✓ Determination is generated with correct trigger
- ✓ All actions are defined
- ✓ Required fields have mandatory constraint


### Test Case 5: Error Handling - Invalid CDS View

**Objective:** Test error handling for invalid CDS view input.

**Input:**
```json
{
  "cds_view": {
    "view_name": "INVALID_VIEW",
    "fields": []
  },
  "scenario": "managed"
}
```

**Expected Output:**
- Status: "error"
- Error message: "Validation error: view_name should start with ZI_ or ZC_"

**Validation Points:**
- ✓ Status is "error"
- ✓ Error message is descriptive
- ✓ No behavior definition generated

### Test Case 6: Error Handling - Invalid Scenario

**Objective:** Test error handling for invalid scenario type.

**Input:**
```json
{
  "cds_view": {
    "view_name": "ZI_PRODUCT",
    "fields": [
      {"name": "ProductId", "is_key": true}
    ]
  },
  "scenario": "invalid_scenario"
}
```

**Expected Output:**
- Status: "error"
- Error message: "Validation error: scenario must be one of ['managed', 'unmanaged']"

**Validation Points:**
- ✓ Status is "error"
- ✓ Error message indicates valid scenarios
- ✓ No behavior definition generated

### Test Case 7: Minimal Input

**Objective:** Test with minimal required input only.

**Input:**
```json
{
  "cds_view": {
    "view_name": "ZI_MINIMAL",
    "view_type": "interface",
    "fields": [
      {
        "name": "Id",
        "data_type": "abap.char(10)",
        "is_key": true
      }
    ],
    "table_name": "Z_MINIMAL"
  }
}
```

**Expected Output:**
- Status: "success"
- Default scenario: "managed"
- Default validations: enabled
- Default determinations: enabled
- Default actions: disabled
- Basic CRUD operations enabled

**Validation Points:**
- ✓ Uses default values for optional parameters
- ✓ Generates valid behavior definition
- ✓ Includes standard features


## Integration Test Scenarios

### Scenario 1: End-to-End RAP Generation

**Objective:** Test complete flow from requirements to behavior definition.

**Steps:**
1. Call `generate_table_design` with business requirements
2. Call `generate_cds_views` with table design output
3. Call `generate_behavior_definition` with CDS view output

**Input (Step 1 - Requirements):**
```
공통코드 관리 시스템을 개발하고 싶습니다.
공통코드는 그룹코드, 코드, 코드명, 설명을 가집니다.
```

**Expected Flow:**
- Step 1 generates table design for Z_COMMON_CODE
- Step 2 generates ZI_COMMON_CODE and ZC_COMMON_CODE views
- Step 3 generates behavior definition for ZI_COMMON_CODE

**Validation Points:**
- ✓ All steps complete successfully
- ✓ Output from each step is valid input for next step
- ✓ Final behavior definition references correct entities
- ✓ All generated code follows SAP conventions

### Scenario 2: Multiple Entities with Associations

**Objective:** Test behavior generation for related entities.

**Steps:**
1. Generate CDS views for parent entity (CodeGroup)
2. Generate CDS views for child entity (CommonCode) with association
3. Generate behavior definitions for both entities
4. Verify association handling in behavior definitions

**Expected Results:**
- Both behavior definitions generated successfully
- Association is properly handled in child entity
- Parent-child relationship is maintained
- Cascade delete/update rules are defined


## Performance Test Cases

### Test Case P1: Large Entity

**Objective:** Test performance with large number of fields.

**Input:**
- CDS view with 50+ fields
- Include validations and determinations
- Managed scenario with draft

**Expected Performance:**
- Generation completes in < 2 seconds
- Memory usage remains reasonable
- Output is properly formatted

### Test Case P2: Multiple Validations

**Objective:** Test with many validation rules.

**Input:**
- CDS view with 10 fields
- 20+ validation rules
- Complex validation logic

**Expected Performance:**
- All validations are generated
- Code remains readable
- Generation time scales linearly

## Manual Testing Guide

### Prerequisites

1. MCP server is running
2. Kiro is configured to connect to the server
3. Previous tools (generate_table_design, generate_cds_views) are working

### Test Execution Steps

#### Step 1: Basic Test

```bash
# In Kiro, call the tool with minimal input
{
  "tool": "generate_behavior_definition",
  "arguments": {
    "cds_view": {
      "view_name": "ZI_TEST",
      "view_type": "interface",
      "fields": [
        {"name": "Id", "data_type": "abap.char(10)", "is_key": true}
      ],
      "table_name": "Z_TEST"
    }
  }
}
```

**Expected:** Success response with behavior definition code

#### Step 2: Test with Validations

```bash
{
  "tool": "generate_behavior_definition",
  "arguments": {
    "cds_view": {
      "view_name": "ZI_PRODUCT",
      "view_type": "interface",
      "fields": [
        {"name": "ProductId", "is_key": true},
        {"name": "ProductName", "data_type": "abap.char(100)"},
        {"name": "Price", "data_type": "abap.curr(15,2)"}
      ],
      "table_name": "Z_PRODUCT"
    },
    "scenario": "managed",
    "include_validations": true,
    "requirements": {
      "required_fields": ["ProductName", "Price"]
    }
  }
}
```

**Expected:** Behavior definition with validations for required fields


#### Step 3: Test with Actions

```bash
{
  "tool": "generate_behavior_definition",
  "arguments": {
    "cds_view": {
      "view_name": "ZI_ORDER",
      "view_type": "interface",
      "fields": [
        {"name": "OrderId", "is_key": true},
        {"name": "Status", "data_type": "abap.char(1)"}
      ],
      "table_name": "Z_ORDER"
    },
    "scenario": "managed",
    "include_actions": true,
    "requirements": {
      "actions": ["approve", "reject"]
    }
  }
}
```

**Expected:** Behavior definition with approve and reject actions

#### Step 4: Test Unmanaged Scenario

```bash
{
  "tool": "generate_behavior_definition",
  "arguments": {
    "cds_view": {
      "view_name": "ZI_LEGACY",
      "view_type": "interface",
      "fields": [
        {"name": "Id", "is_key": true}
      ],
      "table_name": "Z_LEGACY"
    },
    "scenario": "unmanaged"
  }
}
```

**Expected:** Unmanaged behavior definition with lock master

### Verification Checklist

After running each test, verify:

- [ ] Response status is "success" (or "error" for error tests)
- [ ] Behavior definition code is present
- [ ] Entity name matches CDS view name
- [ ] Implementation class follows naming convention
- [ ] Scenario matches input parameter
- [ ] Validations are included (if requested)
- [ ] Determinations are included (if requested)
- [ ] Actions are included (if requested)
- [ ] Code is properly formatted
- [ ] Summary statistics are accurate

## Known Issues and Limitations

### Current Limitations

1. **Association Handling:** Complex associations may require manual adjustment
2. **Custom Validation Logic:** Only basic validation patterns are generated
3. **Action Implementation:** Action method bodies need manual implementation
4. **Authorization:** Authorization checks need to be added manually

### Workarounds

1. **For Complex Associations:** Generate basic structure, then manually add association-specific behavior
2. **For Custom Logic:** Use generated code as template and add business logic
3. **For Authorization:** Add authorization annotations after generation


## Automated Test Suite

### Unit Tests

Location: `tests/test_generate_behavior.py`

```python
import pytest
from src.tools.generate_behavior import generate_behavior_definition

@pytest.mark.asyncio
async def test_basic_managed_scenario():
    """Test basic managed behavior definition generation."""
    cds_view = {
        "view_name": "ZI_TEST",
        "view_type": "interface",
        "fields": [
            {"name": "Id", "data_type": "abap.char(10)", "is_key": True}
        ],
        "table_name": "Z_TEST"
    }
    
    result = await generate_behavior_definition(
        cds_view=cds_view,
        scenario="managed"
    )
    
    assert result["status"] == "success"
    assert result["behavior_definition"]["entity_name"] == "ZI_TEST"
    assert result["behavior_definition"]["scenario"] == "managed"
    assert "ZBP_I_TEST" in result["behavior_definition"]["implementation_class"]

@pytest.mark.asyncio
async def test_unmanaged_scenario():
    """Test unmanaged behavior definition generation."""
    cds_view = {
        "view_name": "ZI_LEGACY",
        "view_type": "interface",
        "fields": [{"name": "Id", "is_key": True}],
        "table_name": "Z_LEGACY"
    }
    
    result = await generate_behavior_definition(
        cds_view=cds_view,
        scenario="unmanaged"
    )
    
    assert result["status"] == "success"
    assert result["behavior_definition"]["scenario"] == "unmanaged"
    assert result["behavior_definition"]["draft_table"] is None

@pytest.mark.asyncio
async def test_with_validations():
    """Test behavior definition with validations."""
    cds_view = {
        "view_name": "ZI_PRODUCT",
        "view_type": "interface",
        "fields": [
            {"name": "ProductId", "is_key": True},
            {"name": "ProductName", "data_type": "abap.char(100)"}
        ],
        "table_name": "Z_PRODUCT"
    }
    
    result = await generate_behavior_definition(
        cds_view=cds_view,
        include_validations=True,
        requirements={"required_fields": ["ProductName"]}
    )
    
    assert result["status"] == "success"
    assert result["summary"]["total_validations"] > 0

@pytest.mark.asyncio
async def test_invalid_view_name():
    """Test error handling for invalid view name."""
    cds_view = {
        "view_name": "INVALID",
        "fields": []
    }
    
    result = await generate_behavior_definition(cds_view=cds_view)
    
    assert result["status"] == "error"
    assert "view_name should start with ZI_ or ZC_" in result["error"]
```

### Integration Tests

```python
@pytest.mark.asyncio
async def test_end_to_end_generation():
    """Test complete flow from table to behavior definition."""
    from src.tools.generate_table import generate_table_design
    from src.tools.generate_cds import generate_cds_views
    
    # Step 1: Generate table
    table_result = await generate_table_design(
        requirements="Product management with ID and name"
    )
    assert table_result["status"] == "success"
    
    # Step 2: Generate CDS views
    cds_result = await generate_cds_views(
        table_design=table_result["tables"][0],
        view_type="interface"
    )
    assert cds_result["status"] == "success"
    
    # Step 3: Generate behavior definition
    behavior_result = await generate_behavior_definition(
        cds_view=cds_result["views"]["interface_view"]
    )
    assert behavior_result["status"] == "success"
    assert behavior_result["behavior_definition"]["entity_name"] is not None
```

## Test Results Template

### Test Execution Report

**Date:** [Date]
**Tester:** [Name]
**Environment:** [Development/Staging/Production]

| Test Case | Status | Notes |
|-----------|--------|-------|
| TC1: Basic Managed | ✓ Pass | |
| TC2: Unmanaged | ✓ Pass | |
| TC3: With Actions | ✓ Pass | |
| TC4: With Requirements | ✓ Pass | |
| TC5: Invalid CDS View | ✓ Pass | |
| TC6: Invalid Scenario | ✓ Pass | |
| TC7: Minimal Input | ✓ Pass | |

**Overall Result:** [Pass/Fail]
**Issues Found:** [Number]
**Recommendations:** [List any recommendations]

## Troubleshooting Guide

### Common Issues

**Issue 1: "view_name should start with ZI_ or ZC_"**
- **Cause:** Invalid CDS view name format
- **Solution:** Ensure view name starts with ZI_ or ZC_

**Issue 2: "Behavior definition generation failed"**
- **Cause:** Missing required fields in CDS view
- **Solution:** Verify CDS view has all required fields (view_name, fields, table_name)

**Issue 3: Empty validations/determinations**
- **Cause:** Features disabled or no requirements provided
- **Solution:** Set include_validations/include_determinations to true and provide requirements

**Issue 4: Actions not generated**
- **Cause:** include_actions is false or no actions in requirements
- **Solution:** Set include_actions to true and specify actions in requirements

## References

- [SAP RAP Behavior Definition Documentation](https://help.sap.com/docs/btp/sap-abap-restful-application-programming-model/behavior-definition)
- [Managed vs Unmanaged Scenarios](https://help.sap.com/docs/btp/sap-abap-restful-application-programming-model/managed-business-object)
- [Behavior Implementation Guide](https://help.sap.com/docs/btp/sap-abap-restful-application-programming-model/behavior-implementation)
