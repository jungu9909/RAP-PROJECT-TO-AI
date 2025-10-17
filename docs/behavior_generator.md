# BehaviorGenerator Documentation

## Overview

The `BehaviorGenerator` is a code generation component that creates Behavior Definitions and Behavior Implementations for SAP RAP (RESTful ABAP Programming) applications. It follows SAP best practices and standard naming conventions.

## Features

### 1. Behavior Definition Generation
- Managed and unmanaged scenarios
- Draft support
- ETag and lock master configuration
- Authorization master settings
- CRUD operations configuration
- Field controls (readonly, mandatory)
- Validations
- Determinations
- Actions

### 2. Behavior Implementation Generation
- Complete implementation class structure
- Validation method implementations
- Determination method implementations
- Action method implementations
- Early numbering support
- Lock master methods

### 3. Individual Method Generation
- Generate standalone validation methods
- Generate standalone determination methods
- Generate standalone action methods
- Generate early numbering methods

## Installation

The BehaviorGenerator is part of the `src/generators` package and requires:

```python
from src.generators import (
    BehaviorGenerator,
    ValidationDefinition,
    DeterminationDefinition,
    ActionDefinition
)
```

## Usage

### Basic Behavior Definition Generation

```python
from src.generators import BehaviorGenerator

# Sample CDS view
cds_view = {
    "view_name": "ZI_PRODUCT",
    "view_type": "interface",
    "code": "...",  # CDS view code
    "dependencies": ["z_product"]
}

# Business requirements
requirements = {
    "enable_draft": True,
    "enable_create": True,
    "enable_update": True,
    "enable_delete": True,
    "enable_etag": True,
    "enable_lock": True,
    "enable_authorization": True,
    "required_fields": ["product_name", "product_type", "price"],
    "actions": [
        {
            "name": "approve",
            "description": "Approve product for sale",
            "internal": False
        }
    ]
}

# Initialize generator
generator = BehaviorGenerator()

# Generate behavior definition
behavior_def = generator.generate_behavior_definition(
    cds_view=cds_view,
    scenario="managed",
    include_validations=True,
    include_determinations=True,
    include_actions=True,
    requirements=requirements
)

# Access generated code
print(behavior_def["code"])
```

### Behavior Implementation Generation

```python
# Generate behavior implementation from behavior definition
behavior_impl = generator.generate_behavior_implementation(
    behavior_definition=behavior_def,
    include_method_implementations=True
)

# Access generated implementation code
print(behavior_impl["code"])
```

### Individual Validation Method

```python
from src.generators import ValidationDefinition

# Define validation
validation = ValidationDefinition(
    name="validatePrice",
    field="Price",
    on_save=True,
    on_create=True,
    on_update=True,
    description="Validate that price is positive",
    error_message="Price must be greater than zero"
)

# Generate validation method
method_code = generator.generate_validation_method(
    validation=validation,
    entity_name="ZI_PRODUCT",
    alias="Product"
)

print(method_code)
```

### Individual Determination Method

```python
from src.generators import DeterminationDefinition

# Define determination
determination = DeterminationDefinition(
    name="setDefaultCurrency",
    field="Currency",
    on_modify=True,
    on_create=True,
    description="Set default currency to USD",
    target_fields=["Currency"]
)

# Generate determination method
method_code = generator.generate_determination_method(
    determination=determination,
    entity_name="ZI_PRODUCT",
    alias="Product"
)

print(method_code)
```

### Individual Action Method

```python
from src.generators import ActionDefinition

# Define action
action = ActionDefinition(
    name="approve",
    internal=False,
    description="Approve product for sale",
    update_fields=["Status", "ApprovedBy", "ApprovedAt"]
)

# Generate action method
method_code = generator.generate_action_method(
    action=action,
    entity_name="ZI_PRODUCT",
    alias="Product"
)

print(method_code)
```

### Early Numbering Method

```python
# Generate early numbering method
method_code = generator.generate_early_numbering(
    entity_name="ZI_PRODUCT",
    alias="Product",
    key_field="ProductId",
    number_range="01",
    object_name="ZPROD"
)

print(method_code)
```

## API Reference

### BehaviorGenerator Class

#### `__init__(patterns=None, templates=None)`
Initialize the Behavior Generator.

**Parameters:**
- `patterns` (Optional[Dict]): Optional dictionary of analyzed patterns for reference
- `templates` (Optional[Dict]): Optional dictionary of template strings

#### `generate_behavior_definition(cds_view, scenario="managed", include_validations=True, include_determinations=True, include_actions=False, requirements=None)`
Generate a Behavior Definition for a CDS view.

**Parameters:**
- `cds_view` (Dict): CDS view dictionary from CDSViewGenerator
- `scenario` (str): "managed" or "unmanaged" (default: "managed")
- `include_validations` (bool): Whether to include validation definitions
- `include_determinations` (bool): Whether to include determination definitions
- `include_actions` (bool): Whether to include action definitions
- `requirements` (Optional[Dict]): Optional business requirements

**Returns:**
- Dict containing behavior definition information

#### `generate_behavior_implementation(behavior_definition, include_method_implementations=True)`
Generate a Behavior Implementation class based on behavior definition.

**Parameters:**
- `behavior_definition` (Dict): Behavior definition dictionary
- `include_method_implementations` (bool): Whether to include method body templates

**Returns:**
- Dict containing behavior implementation information

#### `generate_validation_method(validation, entity_name, alias)`
Generate a validation method implementation.

**Parameters:**
- `validation` (ValidationDefinition): Validation definition
- `entity_name` (str): Entity name
- `alias` (str): Entity alias

**Returns:**
- str: Validation method code

#### `generate_determination_method(determination, entity_name, alias)`
Generate a determination method implementation.

**Parameters:**
- `determination` (DeterminationDefinition): Determination definition
- `entity_name` (str): Entity name
- `alias` (str): Entity alias

**Returns:**
- str: Determination method code

#### `generate_action_method(action, entity_name, alias)`
Generate an action method implementation.

**Parameters:**
- `action` (ActionDefinition): Action definition
- `entity_name` (str): Entity name
- `alias` (str): Entity alias

**Returns:**
- str: Action method code

#### `generate_early_numbering(entity_name, alias, key_field="Id", number_range="01", object_name="ZRAP")`
Generate an early numbering method implementation.

**Parameters:**
- `entity_name` (str): Entity name
- `alias` (str): Entity alias
- `key_field` (str): Key field to populate (default: "Id")
- `number_range` (str): Number range ID (default: "01")
- `object_name` (str): Number range object name (default: "ZRAP")

**Returns:**
- str: Early numbering method code

### Data Classes

#### ValidationDefinition
```python
@dataclass
class ValidationDefinition:
    name: str                    # Validation name (e.g., "validatePrice")
    field: str                   # Field to validate
    on_save: bool = True         # Trigger on save
    on_create: bool = True       # Trigger on create
    on_update: bool = True       # Trigger on update
    description: str = ""        # Validation description
    error_message: str = ""      # Error message to display
```

#### DeterminationDefinition
```python
@dataclass
class DeterminationDefinition:
    name: str                         # Determination name
    field: str                        # Trigger field
    on_modify: bool = True            # Trigger on modify
    on_save: bool = False             # Trigger on save
    on_create: bool = True            # Trigger on create
    on_update: bool = False           # Trigger on update
    description: str = ""             # Determination description
    target_fields: List[str] = []     # Fields to be updated
```

#### ActionDefinition
```python
@dataclass
class ActionDefinition:
    name: str                         # Action name
    internal: bool = False            # Internal action flag
    parameter: Optional[str] = None   # Action parameter type
    result: Optional[str] = None      # Action result type
    description: str = ""             # Action description
    update_fields: List[str] = []     # Fields to be updated
```

## Generated Code Examples

### Sample Behavior Definition Output

```abap
managed implementation in class ZBP_I_PRODUCT unique;
strict ( 2 );
with draft;

define behavior for ZI_PRODUCT alias Product
persistent table z_product
draft table z_product_d
etag master LocalLastChangedAt
lock master total etag LastChangedAt
{
  create;
  update;
  delete;

  field ( readonly )
   CreatedBy,
   CreatedAt,
   LastChangedBy,
   LastChangedAt,
   LocalLastChangedAt;

  field ( mandatory )
   ProductName,
   ProductType,
   Price;

  validation validateProductName on save { create; update; field ProductName; }
  validation validateProductType on save { create; update; field ProductType; }
  validation validatePrice on save { create; update; field Price; }

  determination setDefaultValues on modify { create; field CreatedAt; }

  action approve;
}
```

### Sample Behavior Implementation Output

```abap
CLASS zbp_i_product DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF ZI_PRODUCT.
ENDCLASS.

CLASS zbp_i_product IMPLEMENTATION.

  METHOD validate_product_name.
    " Validation: Validate that product_name is provided

    " Read entities to validate
    READ ENTITIES OF ZI_PRODUCT IN LOCAL MODE
      ENTITY Product
        FIELDS ( ProductName ) WITH CORRESPONDING #( keys )
      RESULT DATA(lt_entities).

    LOOP AT lt_entities INTO DATA(ls_entity).
      IF ls_entity-ProductName IS INITIAL.
        APPEND VALUE #(
          %tky = ls_entity-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text     = 'product_name is required'
          )
          %element-ProductName = if_abap_behv=>mk-on
        ) TO reported-product.

        APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-product.
      ENDIF.
    ENDLOOP.

  ENDMETHOD.

  METHOD set_default_values.
    " Determination: Set default values for new entries

    " Read entities
    READ ENTITIES OF ZI_PRODUCT IN LOCAL MODE
      ENTITY Product
        FIELDS ( CreatedAt ) WITH CORRESPONDING #( keys )
      RESULT DATA(lt_entities).

    " Modify entities with determined values
    MODIFY ENTITIES OF ZI_PRODUCT IN LOCAL MODE
      ENTITY Product
        UPDATE FIELDS ( CreatedAt CreatedBy )
        WITH VALUE #(
          FOR ls_entity IN lt_entities (
            %tky = ls_entity-%tky
            " TODO: Set determined values
          )
        ).

  ENDMETHOD.

  METHOD approve.
    " Action: Approve product for sale

    " Read entities
    READ ENTITIES OF ZI_PRODUCT IN LOCAL MODE
      ENTITY Product
        ALL FIELDS WITH CORRESPONDING #( keys )
      RESULT DATA(lt_entities).

    LOOP AT lt_entities INTO DATA(ls_entity).
      " TODO: Implement action logic for approve

      " Update entity
      MODIFY ENTITIES OF ZI_PRODUCT IN LOCAL MODE
        ENTITY Product
          UPDATE FIELDS ( Status )
          WITH VALUE #( (
            %tky = ls_entity-%tky
            " Add updated fields here
          ) ).

      " Set result
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %param = ls_entity
      ) TO result.
    ENDLOOP.

  ENDMETHOD.

ENDCLASS.
```

## Testing

The module includes comprehensive test cases in `tests/test_behavior_generator.py`:

1. **test_generate_behavior_definition** - Tests behavior definition generation
2. **test_generate_behavior_implementation** - Tests behavior implementation generation
3. **test_generate_validation_method** - Tests validation method generation
4. **test_generate_determination_method** - Tests determination method generation
5. **test_generate_action_method** - Tests action method generation
6. **test_generate_early_numbering** - Tests early numbering method generation

### Running Tests

```bash
python tests/test_behavior_generator.py
```

## Best Practices

1. **Always provide clear descriptions** for validations, determinations, and actions
2. **Use meaningful field names** following SAP naming conventions
3. **Enable draft support** for managed scenarios with user interaction
4. **Include ETag and lock master** for concurrent access control
5. **Define readonly fields** for technical audit fields
6. **Define mandatory fields** for business-critical data
7. **Use early numbering** for automatic key generation in managed scenarios
8. **Provide comprehensive error messages** for validations

## Integration with Other Generators

The BehaviorGenerator works seamlessly with other generators:

1. **TableDesigner** - Design tables first
2. **CDSViewGenerator** - Generate CDS views from table designs
3. **BehaviorGenerator** - Generate behavior definitions and implementations (current)
4. **ServiceGenerator** - Generate service definitions and bindings (future)

## Troubleshooting

### Common Issues

1. **Template not found**: Ensure templates folder exists and contains required .j2 files
2. **Missing TemplateManager**: The generator will use fallback code generation
3. **Invalid CDS view structure**: Ensure CDS view dictionary has required fields (view_name, code, dependencies)

## Contributing

When extending the BehaviorGenerator:

1. Add new features to the appropriate method
2. Update test cases
3. Update this documentation
4. Follow existing code style and patterns
5. Add logging for debugging

## Related Documentation

- [CDS View Generator](cds_generator.md)
- [Template Manager](template_manager.md)
- [SAP RAP Best Practices](https://help.sap.com/docs/SAP_S4HANA_CLOUD/f62fd8bbe8e8437488b61dccc76f4611/289477a81eec4d4e84c0302fb6835035.html)

## Version History

- **v1.0.0** (2025-10-17): Initial implementation with full behavior definition and implementation generation support
