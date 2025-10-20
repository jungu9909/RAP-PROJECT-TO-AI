# SAP RAP Templates

## Overview

This directory contains Jinja2 templates for generating SAP RAP (RESTful ABAP Programming) artifacts. The templates are based on patterns extracted from three major sources:

1. **zsport** - SAP Private Cloud implementation patterns
2. **eAccounting** - Real-world BTP enterprise application patterns
3. **Fiori Feature Showcase** - SAP official UI feature patterns

## Template Categories

### CDS Views (`cds/`)

- **interface_view.cds.j2** - Interface views (ZI\_\*) with VDM annotations
- **root_view.cds.j2** - Root views (ZR\_\*) with compositions and associations
- **consumption_view.cds.j2** - Consumption views (ZC\_\*) with UI annotations
- **value_help_view.cds.j2** - Value help views (\*\_STDVH) with search support
- **abstract_entity.ddls.j2** - Abstract entities for action parameters

### Tables (`tables/`)

- **table_definition.tabl.j2** - Active table definitions with ABP fields
- **draft_table.tabl.j2** - Draft table definitions
- **text_table.tabl.j2** - Text tables for multilingual support

### Behavior (`behavior/`)

- **behavior_definition.bdef.j2** - Behavior definitions with all advanced patterns
- **projection_behavior.bdef.j2** - Projection behavior definitions
- **behavior_implementation.abap.j2** - Behavior implementation classes

### Service (`service/`)

- **service_definition.srvd.j2** - Service definitions
- **service_binding.srvb.j2** - Service bindings (OData V2/V4)

### ABAP Classes (`abap/`)

- **calculator_class.abap.j2** - Virtual element calculator classes

### Macros (`_macros/`)

Reusable template snippets:

- **abp_fields.j2** - Standard ABP audit fields
- **annotations.j2** - Common CDS annotations
- **associations.j2** - Association and composition patterns
- **fields.j2** - Field definition patterns
- **sap_associations.j2** - Standard SAP entity associations
- **eaccounting_ui.j2** - eAccounting UI patterns

## Supported Patterns

### Fiori Feature Showcase Patterns ✓

Our templates support **100% of patterns** from the SAP Fiori Feature Showcase:

#### Value Help Patterns (4/4)

- ✓ Basic value help
- ✓ Dependent filter (`usage: #FILTER`)
- ✓ Collective value help (`usage: #RESULT`)
- ✓ Validation value help (`useForValidation: true`)

#### Side Effects (8/8)

- ✓ Field affects field
- ✓ Field affects entity
- ✓ Action affects field
- ✓ Action affects permissions
- ✓ Action affects $self
- ✓ Determine action affects messages
- ✓ $self affects permissions
- ✓ Cross-entity side effects

#### Actions (7/7)

- ✓ Internal actions
- ✓ Instance actions
- ✓ Factory actions
- ✓ Actions with deep parameters
- ✓ Actions with result `[1] $self`
- ✓ Actions with default functions
- ✓ Determine actions

#### Draft Patterns

- ✓ Draft determine action with validations
- ✓ Cross-entity validations
- ✓ Optimized activation
- ✓ Draft associations with `with draft`

#### Field Controls

- ✓ Complex combinations (`mandatory : create, readonly : update`)
- ✓ Instance-based features
- ✓ Numbering with readonly
- ✓ Multiple fields in one statement

#### Advanced Features

- ✓ Strict mode (2)
- ✓ Cast with `preserving type`
- ✓ Timezone semantics
- ✓ Large object (attachment) support
- ✓ Search with fuzzy matching
- ✓ Data points and visualizations

See [Integration Test Results](../tests/integration/test_fiori_showcase_integration.md) for detailed validation.

## Quick Start

### 1. Basic Usage

```python
from src.tools.template_manager import TemplateManager

# Initialize template manager
tm = TemplateManager(base_template_dir='templates')

# Load context data
context = {
    "entity": {
        "view_name": "ZI_MYENTITY",
        "description": "My Entity",
        "table_name": "zmyentity",
        "fields": [...]
    }
}

# Render template
output = tm.render_template('cds/interface_view.cds.j2', context)
```

### 2. Generate Complete RAP Application

```python
# See examples/fiori_feature_showcase_example.md for complete example
from examples.generate_complete_app import generate_complete_rap_app

generate_complete_rap_app()
```

### 3. Using MCP Tools

```python
# Via MCP server
{
  "tool": "generate_full_rap_program",
  "arguments": {
    "requirements": "Create a travel booking application with...",
    "naming_prefix": "Z_TRAVEL_",
    "scenario": "managed"
  }
}
```

## Context Data Structure

### Root View Context

```json
{
  "entity": {
    "view_name": "ZR_ENTITY",
    "description": "Entity Root View",
    "table_name": "zentity",
    "vdm_type": "TRANSACTIONAL",
    "semantic_key": ["EntityID"],
    "fields": [
      {
        "source_name": "entity_id",
        "cds_name": "EntityID",
        "is_key": true,
        "data_type": "CHAR",
        "length": 10,
        "value_help": {
          "entity": "ZI_ENTITY_VH",
          "element": "EntityID",
          "use_for_validation": true,
          "additional_binding": [
            {
              "element": "Country",
              "local_element": "Country",
              "usage": "FILTER"
            }
          ]
        }
      }
    ],
    "compositions": [
      {
        "alias": "_Child",
        "target_entity": "ZR_CHILD",
        "cardinality": "0..*"
      }
    ],
    "associations": [
      {
        "alias": "_Lookup",
        "target_entity": "ZI_LOOKUP",
        "cardinality": "0..1",
        "source_field": "LookupID",
        "target_field": "LookupID"
      }
    ]
  }
}
```

### Behavior Definition Context

```json
{
  "behavior": {
    "entity_name": "ZR_ENTITY",
    "alias": "Entity",
    "scenario": "managed",
    "strict_mode": 2,
    "with_draft": true,
    "actions": [
      {
        "name": "copyInstance",
        "type": "factory",
        "features": "instance",
        "cardinality": "[1]"
      },
      {
        "name": "changeStatus",
        "type": "instance",
        "parameter": "Z_S_CHANGE_STATUS_P",
        "result": "[1] $self"
      }
    ],
    "side_effects": [
      {
        "type": "field_affects_field",
        "source_field": "Status",
        "target_fields": ["StatusText", "StatusCriticality"]
      },
      {
        "type": "action_affects_permissions",
        "action": "approve",
        "target_fields": ["Status"],
        "permissions": ["action approve"]
      }
    ]
  }
}
```

See [Fiori Feature Showcase Example](../examples/fiori_feature_showcase_example.md) for complete context examples.

## Pattern Selection Guide

### Choose zsport Patterns When:

- Working on SAP Private Cloud (7.56+)
- Need simple, straightforward RAP applications
- Draft tables with PascalCase naming required
- Learning RAP fundamentals

### Choose eAccounting Patterns When:

- Working on SAP BTP enterprise applications
- Need module-based organization (COMM, BUDG, etc.)
- Require workflow actions (approve, reject, activate)
- Need authorization at instance level
- Business process focus

### Choose Fiori Feature Showcase Patterns When:

- Need all possible UI features
- Require advanced value helps (dependent filters, collective)
- Need complex side effects (8 types)
- Want factory actions and deep parameters
- Require determine actions
- Need cross-entity validations
- Want optimized draft activation
- Need large object (attachment) support

See [Pattern Comparison](./docs/pattern_comparison.md) for detailed comparison.

## Requirements Gathering

Before generating code, gather requirements systematically:

1. **Business Entities** - Identify main entities and relationships
2. **UI Requirements** - Define List Report and Object Page needs
3. **Business Logic** - Specify validations, determinations, actions
4. **Data Model** - Define fields, types, associations
5. **Authorization** - Specify field and action level permissions

See [Requirements Gathering Guide](./docs/requirements_gathering_guide.md) for step-by-step process.

## Documentation

### User Guides

- [Requirements Gathering Guide](./docs/requirements_gathering_guide.md) - Step-by-step requirements collection
- [Pattern Comparison](./docs/pattern_comparison.md) - zsport vs eAccounting vs Fiori Showcase
- [Fiori Feature Showcase Patterns](./docs/fiori_feature_showcase_patterns.md) - All UI patterns explained

### Examples

- [Fiori Feature Showcase Example](../examples/fiori_feature_showcase_example.md) - Complete application example
- [Advanced Value Help Example](../examples/advanced_value_help_example.md) - All value help patterns
- [Side Effects Example](../examples/side_effects_comprehensive_example.md) - All side effect patterns
- [Behavior Advanced Patterns](../examples/behavior_advanced_patterns_example.md) - All action types

### Technical Documentation

- [Template Manager](../docs/template_manager.md) - Template management API
- [CDS Generator](../docs/cds_generator.md) - CDS view generation
- [Behavior Generator](../docs/behavior_generator.md) - Behavior generation
- [Validate Code](../docs/validate_code.md) - Code validation

### Test Results

- [Integration Test Results](../tests/integration/test_fiori_showcase_integration.md) - 100% pattern coverage validation

## Template Development

### Adding New Templates

1. Create template file in appropriate category folder
2. Add inline documentation (description, required variables)
3. Create metadata file in `metadata/` folder
4. Add usage example in `examples/` folder
5. Update this README

### Template Best Practices

- Use descriptive variable names
- Include inline comments for complex logic
- Support optional features with conditionals
- Use macros for reusable patterns
- Validate required variables
- Provide default values where appropriate

### Testing Templates

```python
# Manual rendering test
from src.tools.template_manager import TemplateManager

tm = TemplateManager(base_template_dir='templates')
context = load_test_context()
output = tm.render_template('cds/root_view.cds.j2', context)

# Compare with expected output
assert_matches_pattern(output, expected_patterns)
```

## Troubleshooting

### Common Issues

**Missing Required Variables**

```
Error: Missing required variable 'entity.view_name'
Solution: Check context data structure matches template requirements
```

**Template Not Found**

```
Error: Template 'cds/my_view.cds.j2' not found
Solution: Verify template path and file extension
```

**Jinja2 Syntax Error**

```
Error: Unexpected end of template
Solution: Check for unclosed {% %} blocks
```

### Getting Help

1. Check [examples/](../examples/) for usage patterns
2. Review [docs/](./docs/) for detailed guides
3. See [tests/integration/](../tests/integration/) for validation examples
4. Open an issue on GitHub

## Version History

### v1.0.0 (2025-10-20)

- ✓ Complete Fiori Feature Showcase pattern support (100%)
- ✓ All 12 templates implemented
- ✓ Macro library for reusable patterns
- ✓ Comprehensive documentation
- ✓ Integration tests with validation
- ✓ Requirements gathering guide
- ✓ Pattern comparison guide

## Contributing

Contributions are welcome! Please:

1. Follow existing template structure
2. Add inline documentation
3. Create usage examples
4. Update this README
5. Add tests for new patterns

## License

MIT

---

**Last Updated**: 2025-10-20  
**Template Count**: 12 core templates + 7 macro libraries  
**Pattern Coverage**: 100% Fiori Feature Showcase  
**Status**: Production Ready ✓
