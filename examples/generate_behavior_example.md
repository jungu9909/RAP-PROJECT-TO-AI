# Generate Behavior Definition - Usage Examples

## Overview

This document provides practical examples for using the `generate_behavior_definition` MCP tool.

## Example 1: Basic Managed Scenario

### Input

```json
{
  "tool": "generate_behavior_definition",
  "arguments": {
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
        },
        {
          "name": "Currency",
          "data_type": "abap.cuky",
          "description": "Currency"
        }
      ],
      "table_name": "Z_PRODUCT"
    },
    "scenario": "managed",
    "include_validations": true,
    "include_determinations": true
  }
}
```

### Expected Output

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
    "code": "managed implementation in class ZBP_I_PRODUCT unique;\nstrict ( 2 );\nwith draft;\n\ndefine behavior for ZI_PRODUCT alias Product\npersistent table Z_PRODUCT\ndraft table Z_PRODUCT_D\netag master LocalLastChangedAt\nlock master total etag LastChangedAt\nauthorization master ( global )\n\n{\n  create;\n  update;\n  delete;\n\n  field ( readonly )\n    CreatedAt,\n    CreatedBy,\n    LastChangedAt,\n    LastChangedBy,\n    LocalLastChangedAt;\n\n  field ( numbering : managed )\n    ProductId;\n\n  validation validatePrice on save { field Price; }\n  determination setDefaultCurrency on modify { field Currency; }\n\n  draft action Edit;\n  draft action Activate optimized;\n  draft action Discard;\n  draft action Resume;\n  draft determine action Prepare;\n\n  mapping for Z_PRODUCT\n  {\n    ProductId = product_id;\n    ProductName = product_name;\n    Price = price;\n    Currency = currency;\n  }\n}",
    "validations": [
      {
        "name": "validatePrice",
        "trigger": "on save",
        "fields": ["Price"]
      }
    ],
    "determinations": [
      {
        "name": "setDefaultCurrency",
        "trigger": "on modify",
        "fields": ["Currency"]
      }
    ],
    "features": {
      "draft": true,
      "etag": true,
      "lock": true,
      "authorization": true
    }
  },
  "summary": {
    "entity_name": "ZI_PRODUCT",
    "alias": "Product",
    "scenario": "managed",
    "implementation_class": "ZBP_I_PRODUCT",
    "persistent_table": "Z_PRODUCT",
    "draft_table": "Z_PRODUCT_D",
    "total_validations": 1,
    "total_determinations": 1,
    "total_actions": 0,
    "enabled_features": ["draft", "etag", "lock", "authorization"],
    "has_draft": true,
    "has_etag": true,
    "has_lock": true
  }
}
```

## Example 2: Unmanaged Scenario

### Input

```json
{
  "tool": "generate_behavior_definition",
  "arguments": {
    "cds_view": {
      "view_name": "ZI_LEGACY_DATA",
      "view_type": "interface",
      "fields": [
        {
          "name": "DataId",
          "data_type": "abap.char(10)",
          "is_key": true
        },
        {
          "name": "DataValue",
          "data_type": "abap.char(255)"
        }
      ],
      "table_name": "Z_LEGACY_DATA"
    },
    "scenario": "unmanaged",
    "include_validations": false,
    "include_determinations": false
  }
}
```

### Expected Output

```json
{
  "status": "success",
  "behavior_definition": {
    "entity_name": "ZI_LEGACY_DATA",
    "alias": "LegacyData",
    "scenario": "unmanaged",
    "implementation_class": "ZBP_I_LEGACY_DATA",
    "persistent_table": "Z_LEGACY_DATA",
    "draft_table": null,
    "code": "unmanaged implementation in class ZBP_I_LEGACY_DATA unique;\nstrict ( 2 );\n\ndefine behavior for ZI_LEGACY_DATA alias LegacyData\nlock master\nauthorization master ( global )\netag master LocalLastChangedAt\n\n{\n  create;\n  update;\n  delete;\n\n  field ( readonly )\n    CreatedAt,\n    CreatedBy,\n    LastChangedAt,\n    LastChangedBy,\n    LocalLastChangedAt;\n}",
    "validations": [],
    "determinations": [],
    "features": {
      "draft": false,
      "etag": true,
      "lock": true,
      "authorization": true
    }
  },
  "summary": {
    "entity_name": "ZI_LEGACY_DATA",
    "scenario": "unmanaged",
    "total_validations": 0,
    "total_determinations": 0,
    "total_actions": 0,
    "has_draft": false,
    "has_etag": true,
    "has_lock": true
  }
}
```

## Example 3: With Custom Actions

### Input

```json
{
  "tool": "generate_behavior_definition",
  "arguments": {
    "cds_view": {
      "view_name": "ZI_PURCHASE_ORDER",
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
        },
        {
          "name": "TotalAmount",
          "data_type": "abap.curr(15,2)"
        }
      ],
      "table_name": "Z_PURCHASE_ORDER"
    },
    "scenario": "managed",
    "include_validations": true,
    "include_determinations": true,
    "include_actions": true,
    "requirements": {
      "enable_draft": true,
      "enable_etag": true,
      "required_fields": ["TotalAmount"],
      "actions": ["approve", "reject", "cancel"],
      "validations": [
        {
          "name": "validateAmount",
          "field": "TotalAmount",
          "condition": "TotalAmount > 0"
        }
      ]
    }
  }
}
```

### Expected Output

```json
{
  "status": "success",
  "behavior_definition": {
    "entity_name": "ZI_PURCHASE_ORDER",
    "alias": "PurchaseOrder",
    "scenario": "managed",
    "implementation_class": "ZBP_I_PURCHASE_ORDER",
    "actions": [
      {
        "name": "approve",
        "result": "[1] $self"
      },
      {
        "name": "reject",
        "result": "[1] $self"
      },
      {
        "name": "cancel",
        "result": "[1] $self"
      }
    ],
    "validations": [
      {
        "name": "validateAmount",
        "trigger": "on save",
        "fields": ["TotalAmount"]
      }
    ]
  },
  "summary": {
    "total_validations": 1,
    "total_determinations": 0,
    "total_actions": 3,
    "has_draft": true,
    "has_etag": true
  }
}
```

## Example 4: Generate Behavior Implementation

### Input

```json
{
  "tool": "generate_behavior_implementation",
  "arguments": {
    "behavior_definition": {
      "entity_name": "ZI_PRODUCT",
      "alias": "Product",
      "scenario": "managed",
      "implementation_class": "ZBP_I_PRODUCT",
      "validations": [
        {
          "name": "validatePrice",
          "field": "Price",
          "description": "Validate that price is positive",
          "error_message": "Price must be greater than zero"
        }
      ],
      "determinations": [
        {
          "name": "setDefaultValues",
          "field": "CreatedAt",
          "description": "Set default values for new entries"
        }
      ],
      "actions": [
        {
          "name": "approve",
          "description": "Approve product"
        }
      ],
      "features": {
        "draft": true,
        "etag": true,
        "lock": true
      }
    },
    "include_method_implementations": true
  }
}
```

### Expected Output

```json
{
  "status": "success",
  "implementation": {
    "class_name": "ZBP_I_PRODUCT",
    "entity_name": "ZI_PRODUCT",
    "code": "CLASS ZBP_I_PRODUCT DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF ZI_PRODUCT.\nENDCLASS.\n\nCLASS ZBP_I_PRODUCT IMPLEMENTATION.\n\n  METHOD validate_price.\n    \" Validation: Validate that price is positive\n    \n    \" Read entities to validate\n    READ ENTITIES OF ZI_PRODUCT IN LOCAL MODE\n      ENTITY Product\n        FIELDS ( Price ) WITH CORRESPONDING #( keys )\n      RESULT DATA(lt_entities).\n    \n    LOOP AT lt_entities INTO DATA(ls_entity).\n      \" TODO: Implement validation logic for Price\n      \" Example validation:\n      \" IF ls_entity-Price IS INITIAL.\n      \"   APPEND VALUE #(\n      \"     %tky = ls_entity-%tky\n      \"     %msg = new_message_with_text(\n      \"       severity = if_abap_behv_message=>severity-error\n      \"       text     = 'Price must be greater than zero'\n      \"     )\n      \"     %element-Price = if_abap_behv=>mk-on\n      \"   ) TO reported-product.\n      \"   \n      \"   APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-product.\n      \" ENDIF.\n    ENDLOOP.\n    \n  ENDMETHOD.\n\n  METHOD set_default_values.\n    \" Determination: Set default values for new entries\n    \n    \" Read entities\n    READ ENTITIES OF ZI_PRODUCT IN LOCAL MODE\n      ENTITY Product\n        FIELDS ( CreatedAt ) WITH CORRESPONDING #( keys )\n      RESULT DATA(lt_entities).\n    \n    \" Modify entities with determined values\n    MODIFY ENTITIES OF ZI_PRODUCT IN LOCAL MODE\n      ENTITY Product\n        UPDATE FIELDS ( CreatedAt )\n        WITH VALUE #(\n          FOR ls_entity IN lt_entities (\n            %tky = ls_entity-%tky\n            \" TODO: Set determined values\n            \" CreatedAt = \" TODO: Implement logic\"\n          )\n        ).\n    \n  ENDMETHOD.\n\n  METHOD approve.\n    \" Action: Approve product\n    \n    \" Read entities\n    READ ENTITIES OF ZI_PRODUCT IN LOCAL MODE\n      ENTITY Product\n        ALL FIELDS WITH CORRESPONDING #( keys )\n      RESULT DATA(lt_entities).\n    \n    LOOP AT lt_entities INTO DATA(ls_entity).\n      \" TODO: Implement action logic for approve\n      \" Example:\n      \" ls_entity-status = 'COMPLETED'.\n      \n      \" Update entity\n      MODIFY ENTITIES OF ZI_PRODUCT IN LOCAL MODE\n        ENTITY Product\n          UPDATE FIELDS ( Status )\n          WITH VALUE #( (\n            %tky = ls_entity-%tky\n            \" Add updated fields here\n          ) ).\n      \n      \" Set result\n      APPEND VALUE #(\n        %tky = ls_entity-%tky\n        %param = ls_entity\n      ) TO result.\n    ENDLOOP.\n    \n  ENDMETHOD.\n\n  METHOD earlynumbering_create.\n    \" Early Numbering: Assign unique IDs during create\n    \n    \" Get numbers from number range\n    DATA(lv_number_range) = '01'.\n    \n    LOOP AT entities INTO DATA(ls_entity).\n      \" TODO: Implement number range logic\n      \" Example using cl_numberrange_runtime:\n      \" TRY.\n      \"   cl_numberrange_runtime=>number_get(\n      \"     EXPORTING\n      \"       nr_range_nr = lv_number_range\n      \"       object      = 'ZRAP'\n      \"       quantity    = 1\n      \"     IMPORTING\n      \"       number      = DATA(lv_number)\n      \"   ).\n      \"   \n      \"   APPEND VALUE #(\n      \"     %cid = ls_entity-%cid\n      \"     Id = lv_number\n      \"   ) TO mapped-product.\n      \" CATCH cx_number_ranges INTO DATA(lx_number_range).\n      \"   APPEND VALUE #(\n      \"     %cid = ls_entity-%cid\n      \"     %msg = new_message_with_text(\n      \"       severity = if_abap_behv_message=>severity-error\n      \"       text     = lx_number_range->get_text( )\n      \"     )\n      \"   ) TO reported-product.\n      \"   \n      \"   APPEND VALUE #( %cid = ls_entity-%cid ) TO failed-product.\n      \" ENDTRY.\n    ENDLOOP.\n    \n  ENDMETHOD.\n\n  METHOD lock.\n    \" Lock Master: Lock entities for concurrent access control\n    \n    \" Read entities to lock\n    READ ENTITIES OF ZI_PRODUCT IN LOCAL MODE\n      ENTITY Product\n        ALL FIELDS WITH CORRESPONDING #( keys )\n      RESULT DATA(lt_entities).\n    \n    \" Set failed for entities that cannot be locked\n    \" This is typically handled automatically by the framework\n    \" based on the etag master field\n    \n  ENDMETHOD.\n\nENDCLASS.\n",
    "methods": [
      "validate_price",
      "set_default_values",
      "approve",
      "earlynumbering_create",
      "lock"
    ],
    "validations": [
      {
        "method_name": "validate_price",
        "description": "Validate that price is positive",
        "field": "Price",
        "fields": "Price",
        "error_message": "Price must be greater than zero"
      }
    ],
    "determinations": [
      {
        "method_name": "set_default_values",
        "description": "Set default values for new entries",
        "field": "CreatedAt",
        "fields": "CreatedAt",
        "target_fields": "CreatedAt",
        "target_field": "CreatedAt",
        "logic": "\" TODO: Implement logic\""
      }
    ],
    "actions": [
      {
        "method_name": "approve",
        "name": "approve",
        "description": "Approve product",
        "update_fields": "Status",
        "target_status": "COMPLETED"
      }
    ]
  },
  "summary": {
    "class_name": "ZBP_I_PRODUCT",
    "entity_name": "ZI_PRODUCT",
    "total_methods": 5,
    "total_validations": 1,
    "total_determinations": 1,
    "total_actions": 1,
    "method_names": [
      "validate_price",
      "set_default_values",
      "approve",
      "earlynumbering_create",
      "lock"
    ],
    "has_early_numbering": true,
    "has_lock_method": true
  }
}
```

## Example 5: Complete Workflow

### Step 1: Generate Table Design

```json
{
  "tool": "generate_table_design",
  "arguments": {
    "requirements": "공통코드 관리 시스템. 코드그룹과 공통코드를 관리합니다."
  }
}
```

### Step 2: Generate CDS Views

```json
{
  "tool": "generate_cds_views",
  "arguments": {
    "table_design": {
      "table_name": "Z_COMMON_CODE",
      "fields": [...]
    },
    "view_type": "both"
  }
}
```

### Step 3: Generate Behavior Definition

```json
{
  "tool": "generate_behavior_definition",
  "arguments": {
    "cds_view": {
      "view_name": "ZI_COMMON_CODE",
      "view_type": "interface",
      "fields": [
        { "name": "GroupCode", "is_key": true },
        { "name": "Code", "is_key": true },
        { "name": "CodeName" },
        { "name": "Description" }
      ],
      "table_name": "Z_COMMON_CODE"
    },
    "scenario": "managed",
    "include_validations": true,
    "requirements": {
      "required_fields": ["CodeName"]
    }
  }
}
```

### Step 4: Generate Behavior Implementation

```json
{
  "tool": "generate_behavior_implementation",
  "arguments": {
    "behavior_definition": {
      "entity_name": "ZI_COMMON_CODE",
      "implementation_class": "ZBP_I_COMMON_CODE",
      "validations": [...],
      "determinations": [...],
      "actions": [...]
    },
    "include_method_implementations": true
  }
}
```

## Tips and Best Practices

1. **Always use Interface views (ZI\_\*)** for behavior definitions, not Consumption views
2. **Choose managed scenario** for new developments (easier to maintain)
3. **Enable draft** for better user experience in Fiori apps
4. **Include validations** for data integrity
5. **Use determinations** for automatic field calculations
6. **Add actions** for business processes (approve, reject, etc.)

## Common Patterns

### Pattern 1: Master Data Entity

- Managed scenario
- Draft enabled
- Field validations
- No custom actions

### Pattern 2: Transactional Entity

- Managed scenario
- Draft enabled
- Multiple validations
- Status-based actions (submit, approve, reject)

### Pattern 3: Read-Only Entity

- Unmanaged scenario
- No draft
- Minimal validations
- No actions

## Troubleshooting

### Issue: "view*name should start with ZI* or ZC\_"

**Solution:** Ensure your CDS view name follows SAP naming conventions (ZI\_ for interface views)

### Issue: No validations generated

**Solution:** Set `include_validations: true` and provide `requirements` with validation rules

### Issue: Actions not appearing

**Solution:** Set `include_actions: true` and specify actions in `requirements.actions` array
