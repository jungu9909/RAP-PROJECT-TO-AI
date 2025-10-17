# TemplateManager Documentation

## Overview

The `TemplateManager` class provides a simple yet powerful template engine for generating SAP RAP code artifacts. It supports Jinja2-style template syntax including variable substitution, conditionals, loops, and filters.

## Features

- **Variable Substitution**: `{{ variable }}`
- **Nested Data Access**: `{{ entity.name }}`
- **Filters**: `{{ text|upper }}`, `{{ text|lower }}`, `{{ text|title }}`
- **Conditionals**: `{% if condition %} ... {% endif %}`
- **Loops**: `{% for item in items %} ... {% endfor %}`
- **Template Caching**: Templates are loaded once and cached in memory
- **Hot Reload**: Templates can be reloaded without restarting

## Installation

```python
from src.generators.template_manager import TemplateManager

# Initialize with default template directory
tm = TemplateManager()

# Or specify custom directory
tm = TemplateManager(template_dir="my_templates")
```

## Available Templates

The following templates are included:

1. **interface_view.cds** - CDS Interface View (ZI_*)
2. **consumption_view.cds** - CDS Consumption View (ZC_*)
3. **behavior_definition.bdef** - Behavior Definition
4. **behavior_implementation.abap** - Behavior Implementation Class
5. **service_definition.srvd** - Service Definition
6. **service_binding.srvb** - Service Binding

## Usage Examples

### 1. Generate Interface View

```python
context = {
    "entity": {
        "description": "Travel Data",
        "view_name": "ZI_TRAVEL",
        "table_name": "ztravel",
        "fields": [
            {
                "is_key": True,
                "source_name": "travel_id",
                "cds_name": "TravelID",
                "description": "Travel ID"
            },
            {
                "is_key": False,
                "source_name": "agency_id",
                "cds_name": "AgencyID",
                "description": "Agency"
            }
        ],
        "associations": [
            {
                "cardinality": "0..1",
                "target_entity": "ZI_AGENCY",
                "alias": "_Agency",
                "source_field": "AgencyID",
                "target_field": "AgencyID"
            }
        ]
    }
}

result = tm.render_template("interface_view.cds", context)
print(result)
```

### 2. Generate Service Definition

```python
context = {
    "service": {
        "description": "Travel Service",
        "name": "ZUI_TRAVEL_O4",
        "entities": [
            {
                "view_name": "ZC_TRAVEL",
                "alias": "Travel"
            }
        ],
        "expose_associations": True,
        "associations": [
            {
                "entity_name": "ZC_AGENCY",
                "alias": "Agency"
            }
        ]
    }
}

result = tm.render_template("service_definition.srvd", context)
```

### 3. Generate Behavior Definition

```python
context = {
    "behavior": {
        "scenario": "managed",
        "entity_name": "ZI_TRAVEL",
        "alias": "Travel",
        "implementation_class": "zbp_i_travel",
        "persistent_table": "ztravel",
        "etag_master": "LocalLastChangedAt",
        "lock_master": "total",
        "with_draft": True,
        "draft_table": "ztravel_d",
        "create_enabled": True,
        "update_enabled": True,
        "delete_enabled": True,
        "mapping": True,
        "field_mappings": [
            {"cds_field": "TravelID", "db_field": "travel_id"},
            {"cds_field": "AgencyID", "db_field": "agency_id"}
        ],
        "readonly_fields": ["TravelID", "CreatedAt"],
        "mandatory_fields": ["AgencyID", "CustomerID"],
        "validations": [
            {
                "name": "validateAgency",
                "field": "AgencyID",
                "create": True,
                "update": True
            }
        ],
        "determinations": [
            {
                "name": "setTravelNumber",
                "modify": True,
                "create": True,
                "field": "TravelID"
            }
        ],
        "actions": [
            {
                "name": "acceptTravel",
                "internal": False,
                "parameter": None,
                "result": None
            }
        ]
    }
}

result = tm.render_template("behavior_definition.bdef", context)
```

### 4. Generate Behavior Implementation

```python
context = {
    "class": {
        "name": "zbp_i_travel",
        "entity_name": "ZI_TRAVEL",
        "alias": "Travel",
        "validations": [
            {
                "method_name": "validateAgency",
                "description": "Validate agency exists",
                "fields": "AgencyID",
                "field": "AgencyID",
                "error_message": "Agency does not exist"
            }
        ],
        "determinations": [
            {
                "method_name": "setTravelNumber",
                "description": "Set travel number from number range",
                "fields": "TravelID",
                "target_fields": "TravelID",
                "target_field": "TravelID",
                "logic": "get_next_number_from_range()"
            }
        ],
        "actions": [
            {
                "method_name": "acceptTravel",
                "description": "Accept travel booking",
                "name": "acceptTravel",
                "target_status": "A",
                "update_fields": "Status"
            }
        ],
        "early_numbering": {
            "method_name": "earlynumbering_create",
            "description": "Early numbering for travel ID",
            "number_range": "01",
            "object": "ZTRAVEL",
            "key_field": "TravelID"
        }
    }
}

result = tm.render_template("behavior_implementation.abap", context)
```

## Template Syntax Reference

### Variable Substitution

```
{{ variable_name }}
{{ nested.property }}
{{ item.field }}
```

### Filters

```
{{ text|upper }}    # HELLO WORLD
{{ text|lower }}    # hello world
{{ text|title }}    # Hello World
```

### Conditionals

```
{% if condition %}
  Content shown when condition is true
{% endif %}
```

### Loops

```
{% for item in items %}
  {{ item.name }}
{% endfor %}
```

### Complex Example

```
{% for field in entity.fields %}
  {% if field.is_key %}key {% endif %}{{ field.name }}
{% endfor %}
```

## API Reference

### TemplateManager Class

#### `__init__(template_dir: str = "templates")`
Initialize the template manager with a template directory.

#### `get_template(template_name: str) -> str`
Get a template by name (without .j2 extension).

#### `render_template(template_name: str, context: Dict[str, Any]) -> str`
Render a template with the given context.

#### `list_templates() -> list`
Get a list of all available template names.

#### `reload_templates() -> None`
Reload all templates from disk.

## Error Handling

The TemplateManager raises the following exceptions:

- `KeyError`: When a template is not found
- `ValueError`: When template syntax is invalid or rendering fails

Example:

```python
try:
    result = tm.render_template("my_template", context)
except KeyError as e:
    print(f"Template not found: {e}")
except ValueError as e:
    print(f"Rendering error: {e}")
```

## Best Practices

1. **Keep templates simple**: Complex logic should be in Python, not templates
2. **Use meaningful variable names**: Make templates self-documenting
3. **Add comments in templates**: Use CDS/ABAP comment syntax
4. **Test templates**: Always test with sample data before production use
5. **Version control templates**: Keep templates in source control
6. **Document context structure**: Document expected context structure for each template

## Testing

Run the included test to verify functionality:

```bash
python test_template_simple.py
```

## Performance

- Templates are loaded once and cached in memory
- Rendering is fast for typical SAP RAP artifacts
- No external dependencies required (pure Python)
- Suitable for generating hundreds of artifacts

## Limitations

- No template inheritance (unlike full Jinja2)
- Limited filter set (upper, lower, title only)
- No custom filter registration
- No template includes
- Simple expression evaluation only

For more complex templating needs, consider using full Jinja2 library.
