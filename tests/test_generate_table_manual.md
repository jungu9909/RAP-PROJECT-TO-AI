# Manual Testing Guide for generate_table_design Tool

## Prerequisites

Install required dependencies:

```bash
pip install -r requirements.txt
```

Or install specific dependencies:

```bash
pip install pydantic structlog httpx
```

## Running Tests

### Option 1: Run the comprehensive test suite

```bash
python tests/test_generate_table_standalone.py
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
  "tool": "generate_table_design",
  "arguments": {
    "requirements": "Create a product master table with product ID, name, description, price, and currency",
    "naming_prefix": "Z_",
    "include_audit_fields": true,
    "include_uuid_key": false
  }
}
```

## Test Cases

### Test Case 1: Basic Product Table

**Input:**
```json
{
  "requirements": "Create a product master table with product ID, name, description, price, and currency",
  "naming_prefix": "Z_",
  "include_audit_fields": true
}
```

**Expected Output:**
- Status: success
- Table name: Z_PRODUCT
- DDL code generated
- Audit fields included (created_by, created_at, etc.)

### Test Case 2: UUID Key Table

**Input:**
```json
{
  "requirements": "Create a sales order table with order number, customer, and total amount",
  "naming_prefix": "Z_",
  "include_uuid_key": true
}
```

**Expected Output:**
- Status: success
- UUID field as primary key
- DDL code with UUID type

### Test Case 3: Custom Table Name

**Input:**
```json
{
  "requirements": "Create an employee table with ID, name, and department",
  "naming_prefix": "Z_",
  "table_name": "Z_EMPLOYEE_MST"
}
```

**Expected Output:**
- Status: success
- Table name: Z_EMPLOYEE_MST (as specified)

### Test Case 4: Error Handling

**Test 4.1: Empty requirements**
```json
{
  "requirements": "",
  "naming_prefix": "Z_"
}
```

**Expected:** Error with message "requirements cannot be empty"

**Test 4.2: Invalid naming prefix**
```json
{
  "requirements": "Create a test table",
  "naming_prefix": "X_"
}
```

**Expected:** Error with message "naming_prefix must start with Z or Y"

**Test 4.3: Invalid table name**
```json
{
  "requirements": "Create a test table",
  "table_name": "INVALID_NAME"
}
```

**Expected:** Error with message "table_name must start with Z or Y"

## Verification Checklist

- [ ] Tool is registered in server.py
- [ ] Tool appears in list_tools() output
- [ ] Input validation works correctly
- [ ] RequirementsParser is called correctly
- [ ] TableDesigner is called correctly
- [ ] DDL code is generated
- [ ] Output follows the defined schema
- [ ] Error handling works for invalid inputs
- [ ] Audit fields are included when requested
- [ ] UUID key is included when requested
- [ ] Custom table names are respected

## Expected Generated DDL Format

The generated DDL should follow this format:

```sql
@EndUserText.label : 'Product'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table z_product {
  key product_id : abap.char(10) not null;
  product_name : abap.char(100) not null;
  product_description : abap.char(255);
  price : abap.dec(15,2);
  currency : abap.cuky(5);
  created_by : abap.char(12);
  created_at : abp_creation_tstmpl;
  last_changed_by : abap.char(12);
  last_changed_at : abp_locinst_lastchange_tstmpl;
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
1. generate_table.py is in src/tools/
2. Tool is imported in src/server.py
3. Tool is registered in register_tools() function
4. Server has been restarted

## Integration with Other Tools

The generate_table_design tool is the first step in the RAP code generation workflow:

1. **generate_table_design** ← You are here
2. generate_cds_views (uses table design as input)
3. generate_behavior_definition
4. generate_behavior_implementation
5. generate_service_definition
6. generate_service_binding
7. validate_generated_code

## Next Steps

After testing this tool, proceed to implement:
- Task 26: generate_cds_views MCP tool
- Task 27: generate_behavior_definition MCP tool
- And so on...
