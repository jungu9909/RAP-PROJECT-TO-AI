# CDS View Generator Documentation

## Overview

The `CDSViewGenerator` class generates SAP CDS (Core Data Services) views based on table designs, following RAP (RESTful ABAP Programming) best practices and naming conventions.

## Features

- **Interface View Generation**: Creates ZI_* views that provide direct projections on database tables
- **Consumption View Generation**: Creates ZC_* views with UI annotations for Fiori Elements
- **Association Management**: Automatically generates and manages associations between entities
- **Value Help Support**: Adds value help annotations for dropdown fields
- **Template-Based**: Uses Jinja2-style templates for consistent code generation
- **Fallback Generation**: Provides manual code generation when templates are unavailable

## Class Structure

### CDSViewGenerator

Main class for generating CDS views.

#### Constructor

```python
def __init__(self, patterns: Optional[Dict] = None, templates: Optional[Dict] = None)
```

**Parameters:**
- `patterns`: Optional dictionary of analyzed patterns for reference
- `templates`: Optional dictionary of template strings

**Example:**
```python
from src.generators.cds_generator import CDSViewGenerator

generator = CDSViewGenerator()
```

## Main Methods

### generate_interface_view

Generates an Interface view (ZI_*) from a table design.

```python
def generate_interface_view(
    self,
    table_design: Dict,
    naming_prefix: str = "ZI"
) -> Dict
```

**Parameters:**
- `table_design`: Table design dictionary from TableDesigner
- `naming_prefix`: Prefix for view name (default: "ZI")

**Returns:**
Dictionary containing:
- `view_name`: Generated view name
- `view_type`: "interface"
- `code`: Generated CDS view code
- `annotations`: List of annotation dictionaries
- `associations`: List of association dictionaries
- `dependencies`: List of dependent entities

**Example:**
```python
table_design = {
    "table_name": "Z_COMMON_CODE",
    "description": "Common Code Table",
    "fields": [
        {
            "field_name": "CLIENT",
            "data_type": "CLNT",
            "length": 3,
            "is_key": True,
            "description": "Client"
        },
        {
            "field_name": "GROUP_CODE",
            "data_type": "CHAR",
            "length": 10,
            "is_key": True,
            "description": "Group Code"
        },
        {
            "field_name": "CODE",
            "data_type": "CHAR",
            "length": 10,
            "is_key": True,
            "description": "Code"
        },
        {
            "field_name": "CODE_NAME",
            "data_type": "CHAR",
            "length": 40,
            "description": "Code Name"
        }
    ],
    "relationships": []
}

interface_view = generator.generate_interface_view(table_design)
print(interface_view["code"])
```

**Output:**
```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Common Code Table'
define root view entity ZI_COMMON_CODE
  as select from Z_COMMON_CODE
{
  key client as Client, // Client
  key group_code as GroupCode, // Group Code
  key code as Code, // Code
  code_name as CodeName, // Code Name
  created_by as CreatedBy, // Created By
  created_at as CreatedAt, // Created At
  last_changed_by as LastChangedBy, // Last Changed By
  last_changed_at as LastChangedAt, // Last Changed At
  local_last_changed_at as LocalLastChangedAt // Local Last Changed At
}
```

### generate_consumption_view

Generates a Consumption view (ZC_*) with UI annotations.

```python
def generate_consumption_view(
    self,
    interface_view: Dict,
    ui_requirements: Optional[Dict] = None,
    naming_prefix: str = "ZC"
) -> Dict
```

**Parameters:**
- `interface_view`: Interface view dictionary from generate_interface_view
- `ui_requirements`: Optional UI requirements and annotations
- `naming_prefix`: Prefix for view name (default: "ZC")

**Returns:**
Dictionary containing:
- `view_name`: Generated view name
- `view_type`: "consumption"
- `code`: Generated CDS view code
- `annotations`: List of annotation dictionaries
- `associations`: List of association dictionaries
- `dependencies`: List of dependent entities
- `ui_annotations`: List of UI-specific annotations

**Example:**
```python
ui_requirements = {
    "search_enabled": True,
    "type_name": "Common Code",
    "type_name_plural": "Common Codes"
}

consumption_view = generator.generate_consumption_view(
    interface_view,
    ui_requirements
)
print(consumption_view["code"])
```

**Output:**
```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Common Code Table'
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_COMMON_CODE
  as projection on ZI_COMMON_CODE
{
  key Client @UI.hidden: true, // Client
  key GroupCode @Search.defaultSearchElement: true, // Group Code
  key Code @Search.defaultSearchElement: true, // Code
  CodeName, // Code Name
  CreatedBy @UI.hidden: true, // Created By
  CreatedAt @UI.hidden: true, // Created At
  LastChangedBy @UI.hidden: true, // Last Changed By
  LastChangedAt @UI.hidden: true, // Last Changed At
  LocalLastChangedAt @UI.hidden: true // Local Last Changed At
}
```

### add_associations

Adds associations to an existing CDS view code.

```python
def add_associations(
    self,
    view_code: str,
    relationships: List[Dict]
) -> str
```

**Parameters:**
- `view_code`: Existing CDS view code
- `relationships`: List of relationship dictionaries

**Returns:**
Updated CDS view code with associations

**Example:**
```python
relationships = [
    {
        "type": "association",
        "target_table": "Z_CODE_GROUP",
        "cardinality": "0..1"
    }
]

updated_code = generator.add_associations(interface_view["code"], relationships)
```

### add_value_help

Adds value help annotation to a field in CDS view code.

```python
def add_value_help(
    self,
    view_code: str,
    field: Dict,
    value_help_config: Optional[Dict] = None
) -> str
```

**Parameters:**
- `view_code`: Existing CDS view code
- `field`: Field dictionary with name and properties
- `value_help_config`: Optional value help configuration

**Returns:**
Updated CDS view code with value help annotation

**Example:**
```python
field = {"cds_name": "GroupCode"}
value_help_config = {
    "entity": "ZI_CODE_GROUP",
    "element": "GroupCode"
}

updated_code = generator.add_value_help(
    consumption_view["code"],
    field,
    value_help_config
)
```

## Data Classes

### CDSField

Represents a field in a CDS view.

**Attributes:**
- `source_name`: Source field name from table
- `cds_name`: CDS field name (CamelCase)
- `data_type`: ABAP data type
- `is_key`: Whether field is a key field
- `description`: Field description
- `ui_hidden`: Whether field should be hidden in UI
- `search_default_element`: Whether field is a default search element
- `value_help_definition`: Optional value help configuration

### CDSAssociation

Represents an association in a CDS view.

**Attributes:**
- `alias`: Association alias (e.g., "_CodeGroup")
- `target_entity`: Target entity name
- `cardinality`: Association cardinality (e.g., "0..1", "1..*")
- `source_field`: Source field for join condition
- `target_field`: Target field for join condition
- `description`: Association description

### CDSView

Represents a complete CDS view definition.

**Attributes:**
- `view_name`: View name
- `view_type`: "interface" or "consumption"
- `code`: Generated CDS code
- `annotations`: List of annotations
- `associations`: List of associations
- `dependencies`: List of dependent entities
- `description`: View description

## Naming Conventions

### View Names

- **Interface Views**: `ZI_<ENTITY_NAME>`
  - Example: `ZI_COMMON_CODE`, `ZI_CODE_GROUP`
  
- **Consumption Views**: `ZC_<ENTITY_NAME>`
  - Example: `ZC_COMMON_CODE`, `ZC_CODE_GROUP`

### Field Names

- Table fields (snake_case): `group_code`, `code_name`
- CDS fields (CamelCase): `GroupCode`, `CodeName`

### Association Aliases

- Format: `_<EntityName>`
- Example: `_CodeGroup`, `_CommonCode`

## Best Practices

1. **Always generate Interface views first**: Consumption views depend on Interface views
2. **Use meaningful descriptions**: Helps with auto-generated UI labels
3. **Hide technical fields**: Client, audit fields should be hidden in consumption views
4. **Enable search on key fields**: Makes entities searchable in Fiori apps
5. **Add value helps for code fields**: Improves user experience with dropdowns
6. **Use associations for relationships**: Enables navigation between entities

## Integration with Other Components

### With TableDesigner

```python
from src.generators.table_designer import TableDesigner
from src.generators.cds_generator import CDSViewGenerator

# Design table
designer = TableDesigner()
tables = designer.design_tables(entities)

# Generate CDS views
generator = CDSViewGenerator()
for table in tables:
    interface_view = generator.generate_interface_view(table)
    consumption_view = generator.generate_consumption_view(interface_view)
```

### With TemplateManager

The generator automatically uses TemplateManager if available:

```python
from src.generators.template_manager import TemplateManager
from src.generators.cds_generator import CDSViewGenerator

# TemplateManager is automatically initialized
generator = CDSViewGenerator()

# Templates are loaded from templates/ directory
# - interface_view.cds.j2
# - consumption_view.cds.j2
```

## Error Handling

The generator includes comprehensive error handling:

```python
try:
    interface_view = generator.generate_interface_view(table_design)
except Exception as e:
    logger.error(f"Error generating interface view: {e}")
    # Handle error appropriately
```

Common errors:
- Missing required fields in table_design
- Invalid template syntax
- Template file not found

## Logging

The generator uses Python's logging module:

```python
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# Generate views with detailed logs
generator = CDSViewGenerator()
interface_view = generator.generate_interface_view(table_design)
```

## Complete Example

```python
from src.generators.requirements_parser import RequirementsParser
from src.generators.table_designer import TableDesigner
from src.generators.cds_generator import CDSViewGenerator

# Parse requirements
parser = RequirementsParser()
requirements = """
공통코드 관리 시스템을 개발하고 싶습니다.
코드그룹은 그룹코드, 그룹명, 설명을 가집니다.
공통코드는 그룹코드, 코드, 코드명, 설명, 정렬순서를 가집니다.
"""
parsed = parser.parse(requirements)

# Design tables
designer = TableDesigner()
tables = designer.design_tables(parsed["entities"])

# Generate CDS views
generator = CDSViewGenerator()
views = []

for table in tables:
    # Generate interface view
    interface_view = generator.generate_interface_view(table)
    views.append(interface_view)
    
    # Generate consumption view
    consumption_view = generator.generate_consumption_view(
        interface_view,
        ui_requirements={"search_enabled": True}
    )
    views.append(consumption_view)
    
    print(f"Generated views for {table['table_name']}:")
    print(f"  - {interface_view['view_name']}")
    print(f"  - {consumption_view['view_name']}")
```

## See Also

- [Table Designer Documentation](table_designer.md)
- [Template Manager Documentation](template_manager.md)
- [Requirements Parser Documentation](requirements_parser.md)
- [SAP RAP Best Practices](https://help.sap.com/docs/btp/sap-abap-restful-application-programming-model/abap-restful-application-programming-model)
