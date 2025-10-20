# Foreign Key Definition Example

## Overview

This example demonstrates how to use the Table Definition template to generate tables with foreign key relationships.

## Context Data

### Simple Foreign Key Example

```json
{
  "table_name": "ZSPORT",
  "description": "Sport Master Data",
  "clidep": "X",
  "fields": [
    {
      "name": "SPORT_ID",
      "rollname": "ZSPORT_ID",
      "key": true,
      "not_null": true
    },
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
  ],
  "cardinalities": [
    {
      "fieldname": "CATEGORY_ID",
      "checktable": "ZCATEGORY",
      "card": "CN",
      "cardleft": "1"
    }
  ]
}
```

### Multiple Foreign Keys Example

```json
{
  "table_name": "ZMATCH_DETAIL",
  "description": "Match Detail (Child Table)",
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

### DD05M_TABLE Section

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

  <!-- Foreign Key: PLAYER_ID → ZPLAYER (CLIENT) -->
  <DD05M>
    <FIELDNAME>PLAYER_ID</FIELDNAME>
    <FORTABLE>ZMATCH_DETAIL</FORTABLE>
    <FORKEY>CLIENT</FORKEY>
    <CHECKTABLE>ZPLAYER</CHECKTABLE>
    <CHECKFIELD>CLIENT</CHECKFIELD>
    <PRIMPOS>0001</PRIMPOS>
    <DATATYPE>CLNT</DATATYPE>
  </DD05M>

  <!-- Foreign Key: PLAYER_ID → ZPLAYER (PLAYER_ID) -->
  <DD05M>
    <FIELDNAME>PLAYER_ID</FIELDNAME>
    <FORTABLE>ZMATCH_DETAIL</FORTABLE>
    <FORKEY>PLAYER_ID</FORKEY>
    <CHECKTABLE>ZPLAYER</CHECKTABLE>
    <CHECKFIELD>PLAYER_ID</CHECKFIELD>
    <PRIMPOS>0002</PRIMPOS>
    <DOMNAME>ZPLAYER_ID</DOMNAME>
    <DATATYPE>CHAR</DATATYPE>
  </DD05M>
</DD05M_TABLE>
```

## Usage with Template Manager

```python
from src.tools.template_manager import TemplateManager

# Initialize template manager
tm = TemplateManager("templates")

# Load context
context = {
    "table_name": "ZMATCH_DETAIL",
    "clidep": "X",
    "fields": [...],
    "foreign_keys": [...]
}

# Render template
output = tm.render_template("tables/table_definition.tabl.j2", context)

# Save to file
with open("ZMATCH_DETAIL.tabl.xml", "w") as f:
    f.write(output)
```

## Key Points

1. **Two Entries Per Foreign Key**: Each foreign key generates two DD05M entries:

   - One for CLIENT field (in client-dependent tables)
   - One for the actual foreign key field

2. **PRIMPOS Values**:

   - CLIENT: 0001 (first position)
   - Field: 0002 (second position)

3. **Required Fields**:

   - `fieldname`: Field name in current table
   - `checktable`: Referenced table name
   - `checkfield`: Field name in referenced table
   - `primpos`: Primary position (default: 2)
   - `datatype`: Data type (CHAR, NUMC, etc.)

4. **Optional Fields**:
   - `domname`: Domain name (recommended for domain-based fields)
   - `primpos_client`: Primary position for CLIENT (default: 1)

## Related Features

- **Field CHECKTABLE**: Set in field definition for basic foreign key reference
- **SHLPORIGIN**: 'P' for check table search help
- **Cardinality (DD08V_TABLE)**: Defines relationship cardinality (1:1, 1:N, etc.)

## Pattern Source

Based on zsport pattern: `zsport/src/zmatch_detail.tabl.xml`

---

**Template**: `templates/tables/table_definition.tabl.j2`  
**Test Contexts**: `tests/fixtures/template_contexts/table_*_context.json`
