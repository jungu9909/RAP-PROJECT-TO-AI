# Task 5.5: Table Foreign Key Definition Implementation

## Summary

Task 5.5 has been successfully completed. The Table Definition template (`templates/tables/table_definition.tabl.j2`) already includes comprehensive Foreign Key (DD05M_TABLE) support that follows the zsport pattern.

## Implementation Details

### DD05M_TABLE Section

The template generates foreign key definitions in the DD05M_TABLE section with the following structure:

1. **CLIENT Foreign Key Entry** (for client-dependent tables)

   - Links the foreign key field to the CLIENT field of the check table
   - PRIMPOS: 0001 (first position in composite key)
   - DATATYPE: CLNT

2. **Field Foreign Key Entry**
   - Links the foreign key field to the actual key field of the check table
   - PRIMPOS: 0002 (second position in composite key)
   - Includes DOMNAME for domain reference
   - Includes DATATYPE for the field type

### Template Code

```jinja2
{%- if foreign_keys %}

   <!-- ========================================== -->
   <!-- FOREIGN KEY DEFINITIONS                    -->
   <!-- ========================================== -->

   <!-- Foreign Key Definitions -->
   <DD05M_TABLE>
{%- for fk in foreign_keys %}
{%- if clidep == 'X' %}
    <!-- Foreign Key: {{ fk.fieldname }} → {{ fk.checktable }} (CLIENT) -->
    <DD05M>
     <FIELDNAME>{{ fk.fieldname | upper }}</FIELDNAME>
     <FORTABLE>{{ table_name | upper }}</FORTABLE>
     <FORKEY>CLIENT</FORKEY>
     <CHECKTABLE>{{ fk.checktable | upper }}</CHECKTABLE>
     <CHECKFIELD>CLIENT</CHECKFIELD>
     <PRIMPOS>{{ '%04d' | format(fk.primpos_client | default(1)) }}</PRIMPOS>
     <DATATYPE>CLNT</DATATYPE>
    </DD05M>
{%- endif %}
    <!-- Foreign Key: {{ fk.fieldname }} → {{ fk.checktable }} ({{ fk.checkfield }}) -->
    <DD05M>
     <FIELDNAME>{{ fk.fieldname | upper }}</FIELDNAME>
     <FORTABLE>{{ table_name | upper }}</FORTABLE>
     <FORKEY>{{ fk.fieldname | upper }}</FORKEY>
     <CHECKTABLE>{{ fk.checktable | upper }}</CHECKTABLE>
     <CHECKFIELD>{{ fk.checkfield | upper }}</CHECKFIELD>
     <PRIMPOS>{{ '%04d' | format(fk.primpos | default(2)) }}</PRIMPOS>
{%- if fk.domname %}
     <DOMNAME>{{ fk.domname | upper }}</DOMNAME>
{%- endif %}
     <DATATYPE>{{ fk.datatype | upper }}</DATATYPE>
    </DD05M>
{%- endfor %}
   </DD05M_TABLE>
{%- endif %}
```

## Context Data Structure

### Foreign Key Definition

```json
{
  "foreign_keys": [
    {
      "fieldname": "MATCH_ID",
      "checktable": "ZMATCH",
      "checkfield": "MATCH_ID",
      "primpos": 2,
      "primpos_client": 1,
      "domname": "ZMATCH_ID",
      "datatype": "CHAR"
    }
  ]
}
```

### Field Properties

- `fieldname`: The field name in the current table that references another table
- `checktable`: The referenced table name (check table)
- `checkfield`: The field name in the check table
- `primpos`: Primary position for the field foreign key (default: 2)
- `primpos_client`: Primary position for the CLIENT foreign key (default: 1)
- `domname`: Domain name (optional, for domain-based data elements)
- `datatype`: Data type (CHAR, NUMC, etc.)

## Example Usage

### Simple Foreign Key

```json
{
  "table_name": "ZSPORT",
  "clidep": "X",
  "fields": [
    {
      "name": "CATEGORY_ID",
      "rollname": "ZCATEGORY_ID",
      "checktable": "ZCATEGORY",
      "shlporigin": "P"
    }
  ],
  "foreign_keys": [
    {
      "fieldname": "CATEGORY_ID",
      "checktable": "ZCATEGORY",
      "checkfield": "CATEGORY_ID",
      "primpos": 2,
      "domname": "ZCATEGORY_ID",
      "datatype": "CHAR"
    }
  ]
}
```

### Multiple Foreign Keys

```json
{
  "table_name": "ZMATCH_DETAIL",
  "clidep": "X",
  "fields": [
    {
      "name": "MATCH_ID",
      "rollname": "ZMATCH_ID",
      "key": true,
      "checktable": "ZMATCH"
    },
    {
      "name": "PLAYER_ID",
      "rollname": "ZPLAYER_ID",
      "checktable": "ZPLAYER"
    }
  ],
  "foreign_keys": [
    {
      "fieldname": "MATCH_ID",
      "checktable": "ZMATCH",
      "checkfield": "MATCH_ID",
      "primpos": 2,
      "domname": "ZMATCH_ID",
      "datatype": "CHAR"
    },
    {
      "fieldname": "PLAYER_ID",
      "checktable": "ZPLAYER",
      "checkfield": "PLAYER_ID",
      "primpos": 2,
      "domname": "ZPLAYER_ID",
      "datatype": "CHAR"
    }
  ]
}
```

## Generated Output

For a table with foreign keys, the template generates:

```xml
<DD05M_TABLE>
  <!-- Foreign Key: MATCH_ID → ZMATCH (CLIENT) -->
  <DD05M>
    <FIELDNAME>MATCH_ID</FIELDNAME>
    <FORTABLE>ZMATCH_DETAIL</FORTABLE>
    <FORKEY>CLIENT</FORKEY>
    <CHECKTABLE>ZMATCH</CHECKTABLE>
    <CHECKFIELD>CLIENT</CHECKFIELD>
    <PRIMPOS>0001</PRIMPOS>
    <DATATYPE>CLNT</DATATYPE>
  </DD05M>

  <!-- Foreign Key: MATCH_ID → ZMATCH (MATCH_ID) -->
  <DD05M>
    <FIELDNAME>MATCH_ID</FIELDNAME>
    <FORTABLE>ZMATCH_DETAIL</FORTABLE>
    <FORKEY>MATCH_ID</FORKEY>
    <CHECKTABLE>ZMATCH</CHECKTABLE>
    <CHECKFIELD>MATCH_ID</CHECKFIELD>
    <PRIMPOS>0002</PRIMPOS>
    <DOMNAME>ZMATCH_ID</DOMNAME>
    <DATATYPE>CHAR</DATATYPE>
  </DD05M>
</DD05M_TABLE>
```

## Verification

The implementation has been verified with:

1. **Template Rendering Test**: Successfully rendered table definitions with multiple foreign keys
2. **Pattern Compliance**: Matches the zsport pattern from `zsport/src/zmatch_detail.tabl.xml`
3. **Structure Validation**: Generates correct DD05M entries with CLIENT and field foreign keys
4. **Context Examples**: Created comprehensive test contexts in `tests/fixtures/template_contexts/`

### Test Files

- `tests/fixtures/template_contexts/table_definition_context.json` - Updated with foreign key example
- `tests/fixtures/template_contexts/table_with_foreign_keys_context.json` - Complex example with multiple foreign keys
- `verify_foreign_keys.py` - Verification script

### Verification Results

```
✓ DD05M_TABLE section found
✓ Found 4 DD05M entries (2 foreign keys × 2 entries each)
✓ Foreign key references to ZMATCH and ZPLAYER found
✓ CLIENT foreign key entries found
✓ Field foreign key entries found
✓ Foreign Key implementation is working correctly!
```

## Pattern Compliance

The implementation follows the zsport pattern:

1. **Two DD05M entries per foreign key**:

   - One for CLIENT field (in client-dependent tables)
   - One for the actual foreign key field

2. **PRIMPOS ordering**:

   - CLIENT: 0001
   - Field: 0002

3. **Required fields**:
   - FIELDNAME, FORTABLE, FORKEY
   - CHECKTABLE, CHECKFIELD
   - PRIMPOS, DATATYPE
   - DOMNAME (optional but recommended)

## Integration with Field Definitions

Foreign keys are defined in two places:

1. **Field Definition** (DD03P_TABLE):

   ```json
   {
     "name": "CATEGORY_ID",
     "rollname": "ZCATEGORY_ID",
     "checktable": "ZCATEGORY",
     "shlporigin": "P"
   }
   ```

2. **Foreign Key Definition** (DD05M_TABLE):
   ```json
   {
     "fieldname": "CATEGORY_ID",
     "checktable": "ZCATEGORY",
     "checkfield": "CATEGORY_ID",
     "primpos": 2,
     "domname": "ZCATEGORY_ID",
     "datatype": "CHAR"
   }
   ```

## Related Features

- **Task 5.6**: Table Cardinality Definition (DD08V_TABLE) - Already implemented
- **Field CHECKTABLE**: Defined in field properties for basic foreign key reference
- **SHLPORIGIN**: Search help origin ('P' for check table, 'F' for fixed values)

## Status

✅ **COMPLETED** - Foreign Key definition (DD05M_TABLE) is fully implemented and verified.

---

**Date**: 2025-10-20  
**Task**: 5.5 Table Foreign Key 정의  
**Requirements**: 1.1
