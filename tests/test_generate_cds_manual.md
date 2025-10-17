# Manual Testing Guide for generate_cds_views Tool

## Prerequisites

Install required dependencies:

```bash
pip install -r requirements.txt
```

Or install specific dependencies:

```bash
pip install pydantic structlog
```

## Running Tests

### Option 1: Run the comprehensive test suite

```bash
python tests/test_generate_cds_standalone.py
```

This will run all test cases and generate JSON output files.

### Option 2: Run via MCP server

1. Start the MCP server:
```bash
python -m src.server
```

2. Call the tool via MCP protocol:
```json
{
  "tool": "generate_cds_views",
  "arguments": {
    "table_design": {
      "table_name": "Z_PRODUCT",
      "fields": [
        {
          "name": "product_id",
          "data_type": "abap.char(10)",
          "is_key": true,
          "not_null": true,
          "description": "Product ID"
        },
        {
          "name": "product_name",
          "data_type": "abap.char(100)",
          "not_null": true,
          "description": "Product Name"
        },
        {
          "name": "price",
          "data_type": "abap.dec(15,2)",
          "description": "Product Price"
        },
        {
          "name": "currency",
          "data_type": "abap.cuky(5)",
          "description": "Currency Key"
        }
      ]
    },
    "view_type": "both",
    "include_ui_annotations": true,
    "include_value_help": true
  }
}
```

## Test Cases

### Test Case 1: Generate Both Interface and Consumption Views

**Input:**
```json
{
  "table_design": {
    "table_name": "Z_PRODUCT",
    "fields": [
      {
        "name": "product_id",
        "data_type": "abap.char(10)",
        "is_key": true,
        "not_null": true,
        "description": "Product ID"
      },
      {
        "name": "product_name",
        "data_type": "abap.char(100)",
        "not_null": true,
        "description": "Product Name"
      },
      {
        "name": "price",
        "data_type": "abap.dec(15,2)",
        "description": "Product Price"
      },
      {
        "name": "currency",
        "data_type": "abap.cuky(5)",
        "description": "Currency Key"
      }
    ]
  },
  "view_type": "both",
  "include_ui_annotations": true,
  "include_value_help": true
}
```

**Expected Output:**
- Status: success
- views.interface_view with:
  - view_name: ZI_PRODUCT
  - CDS code generated
  - All fields from table
- views.consumption_view with:
  - view_name: ZC_PRODUCT
  - CDS code with UI annotations
  - Based on interface view

### Test Case 2: Generate Interface View Only

**Input:**
```json
{
  "table_design": {
    "table_name": "Z_SALES_ORDER",
    "fields": [
      {
        "name": "order_uuid",
        "data_type": "sysuuid_x16",
        "is_key": true,
        "not_null": true,
        "description": "Order UUID"
      },
      {
        "name": "order_number",
        "data_type": "abap.char(10)",
        "not_null": true,
        "description": "Order Number"
      },
      {
        "name": "customer_id",
        "data_type": "abap.char(10)",
        "description": "Customer ID"
      }
    ]
  },
  "view_type": "interface",
  "include_ui_annotations": false
}
```

**Expected Output:**
- Status: success
- views.interface_view only (no consumption_view)
- View name: ZI_SALES_ORDER
- No UI annotations

### Test Case 3: Generate Consumption View with Associations

**Input:**
```json
{
  "table_design": {
    "table_name": "Z_ORDER_ITEM",
    "fields": [
      {
        "name": "item_uuid",
        "data_type": "sysuuid_x16",
        "is_key": true,
        "not_null": true
      },
      {
        "name": "order_uuid",
        "data_type": "sysuuid_x16",
        "not_null": true
      },
      {
        "name": "product_id",
        "data_type": "abap.char(10)",
        "not_null": true
      },
      {
        "name": "quantity",
        "data_type": "abap.int4"
      }
    ]
  },
  "view_type": "both",
  "include_ui_annotations": true,
  "associations": [
    {
      "name": "_Order",
      "target": "ZI_SALES_ORDER",
      "foreign_key": "order_uuid"
    },
    {
      "name": "_Product",
      "target": "ZI_PRODUCT",
      "foreign_key": "product_id"
    }
  ]
}
```

**Expected Output:**
- Status: success
- Both views generated
- Associations included in views
- UI annotations with value help for foreign keys

### Test Case 4: Consumption View with Value Help Disabled

**Input:**
```json
{
  "table_design": {
    "table_name": "Z_EMPLOYEE",
    "fields": [
      {
        "name": "employee_id",
        "data_type": "abap.char(10)",
        "is_key": true,
        "not_null": true
      },
      {
        "name": "first_name",
        "data_type": "abap.char(40)",
        "not_null": true
      },
      {
        "name": "last_name",
        "data_type": "abap.char(40)",
        "not_null": true
      }
    ]
  },
  "view_type": "consumption",
  "include_ui_annotations": true,
  "include_value_help": false
}
```

**Expected Output:**
- Status: success
- Interface view auto-generated (dependency)
- Consumption view generated
- UI annotations present
- No value help definitions

### Test Case 5: Error Handling

**Test 5.1: Empty table_design**
```json
{
  "table_design": {},
  "view_type": "both"
}
```

**Expected:** Error with message "table_design must contain 'table_name'"

**Test 5.2: Missing table_name**
```json
{
  "table_design": {
    "fields": []
  },
  "view_type": "both"
}
```

**Expected:** Error with message "table_design must contain 'table_name'"

**Test 5.3: Empty fields list**
```json
{
  "table_design": {
    "table_name": "Z_TEST",
    "fields": []
  },
  "view_type": "both"
}
```

**Expected:** Error with message "table_design must have at least one field"

**Test 5.4: Invalid view_type**
```json
{
  "table_design": {
    "table_name": "Z_TEST",
    "fields": [
      {"name": "id", "data_type": "abap.char(10)", "is_key": true}
    ]
  },
  "view_type": "invalid"
}
```

**Expected:** Error with message "view_type must be one of ['interface', 'consumption', 'both']"

## Verification Checklist

- [ ] Tool is registered in server.py
- [ ] Tool appears in list_tools() output
- [ ] Input validation works correctly
- [ ] table_design validation checks table_name
- [ ] table_design validation checks fields list
- [ ] view_type validation accepts only valid values
- [ ] CDSViewGenerator is called correctly
- [ ] Interface view generation works
- [ ] Consumption view generation works
- [ ] Both views can be generated together
- [ ] UI annotations are included when requested
- [ ] Value help is included when requested
- [ ] Associations are processed correctly
- [ ] Output follows the defined schema
- [ ] Error handling works for invalid inputs
- [ ] Summary statistics are calculated correctly

## Expected Generated CDS View Format

### Interface View (ZI_*)

The generated interface view should follow this format:

```sql
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Product'
define root view entity ZI_PRODUCT
  as select from z_product
{
  key product_id as ProductId,
      product_name as ProductName,
      price as Price,
      currency as Currency,
      created_by as CreatedBy,
      created_at as CreatedAt,
      last_changed_by as LastChangedBy,
      last_changed_at as LastChangedAt
}
```

### Consumption View (ZC_*)

The generated consumption view should follow this format:

```sql
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Product'
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_PRODUCT
  provider contract transactional_query
  as projection on ZI_PRODUCT
{
  @UI.facet: [
    {
      id: 'ProductDetails',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: 'Product Details',
      position: 10
    }
  ]

  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  @UI.identification: [{ position: 10 }]
  @Search.defaultSearchElement: true
  key ProductId,

  @UI.lineItem: [{ position: 20, importance: #HIGH }]
  @UI.identification: [{ position: 20 }]
  @Search.defaultSearchElement: true
  ProductName,

  @UI.lineItem: [{ position: 30 }]
  @UI.identification: [{ position: 30 }]
  Price,

  @UI.lineItem: [{ position: 40 }]
  @UI.identification: [{ position: 40 }]
  Currency
}
```

## Output Structure

The tool returns a JSON object with the following structure:

```json
{
  "status": "success",
  "views": {
    "interface_view": {
      "view_name": "ZI_PRODUCT",
      "view_type": "interface",
      "source_table": "z_product",
      "fields": [...],
      "annotations": [...],
      "associations": [...],
      "cds_code": "..."
    },
    "consumption_view": {
      "view_name": "ZC_PRODUCT",
      "view_type": "consumption",
      "source_view": "ZI_PRODUCT",
      "fields": [...],
      "annotations": [...],
      "ui_annotations": [...],
      "value_help": [...],
      "cds_code": "..."
    }
  },
  "summary": {
    "total_views": 2,
    "view_types": ["Interface View", "Consumption View"],
    "total_fields": 8,
    "total_annotations": 25,
    "total_associations": 0,
    "has_ui_annotations": true,
    "has_value_help": true,
    "source_table": "Z_PRODUCT"
  }
}
```

## Troubleshooting

### Issue: ModuleNotFoundError: No module named 'pydantic'

**Solution:** Install dependencies:
```bash
pip install pydantic
```

### Issue: ModuleNotFoundError: No module named 'structlog'

**Solution:** Install dependencies:
```bash
pip install structlog
```

### Issue: Tool not found in MCP server

**Solution:** Verify that:
1. generate_cds.py is in src/tools/
2. Tool is imported in src/server.py
3. Tool is registered in register_tools() function
4. Server has been restarted

### Issue: CDSViewGenerator not found

**Solution:** Ensure that:
1. src/generators/cds_generator.py exists
2. CDSViewGenerator class is implemented
3. Task 22 (CDS View Generator) was completed

### Issue: Invalid table_design format

**Solution:** Ensure table_design contains:
- table_name (string)
- fields (list with at least one field)
- Each field has: name, data_type

## Integration with Other Tools

The generate_cds_views tool is the second step in the RAP code generation workflow:

1. generate_table_design
2. **generate_cds_views** ← You are here
3. generate_behavior_definition
4. generate_behavior_implementation
5. generate_service_definition
6. generate_service_binding
7. validate_generated_code

### Example Workflow

```python
# Step 1: Generate table design
table_result = await generate_table_design(
    requirements="Create a product table with ID, name, and price",
    naming_prefix="Z_",
    include_audit_fields=True
)

# Step 2: Generate CDS views from table design
cds_result = await generate_cds_views(
    table_design=table_result,  # Use output from step 1
    view_type="both",
    include_ui_annotations=True
)

# Step 3: Use interface_view for behavior definition (next task)
behavior_result = await generate_behavior_definition(
    interface_view=cds_result['views']['interface_view']
)
```

## Next Steps

After testing this tool, proceed to implement:
- Task 27: generate_behavior_definition MCP tool
- Task 28: generate_behavior_implementation MCP tool
- And so on...
