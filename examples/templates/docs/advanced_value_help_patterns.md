# Advanced Value Help Patterns

## Overview

This document describes the advanced value help patterns supported in the SAP RAP templates, based on the SAP Fiori Feature Showcase. These patterns enable sophisticated user interactions including dependent filters, collective value helps, and validation.

## Pattern Types

### 1. Basic Value Help

**Purpose**: Simple value help without additional features

**Pattern**:

```cds
@Consumption.valueHelpDefinition: [{ entity: { name: 'I_CurrencyStdVH', element: 'Currency' } }]
Currency
```

**Context Structure**:

```json
{
  "consumption_value_help": {
    "entity": "I_CurrencyStdVH",
    "element": "Currency"
  }
}
```

**Use Case**: Standard dropdown selection from a value help entity

---

### 2. Dependent Filter Pattern

**Purpose**: Filter value help results based on another field's value

**Pattern**:

```cds
@Consumption.valueHelpDefinition: [{ entity: { name: '/DMO/FSA_I_Contact', element: 'ID' },
                                     label: 'Contacts',
                                     additionalBinding: [{ element: 'Country',
                                                           localElement: 'Country',
                                                           usage: #FILTER }] }]
ContactID
```

**Context Structure**:

```json
{
  "consumption_value_help": {
    "entity": "/DMO/FSA_I_Contact",
    "element": "ID",
    "label": "Contacts",
    "additional_binding": [
      {
        "element": "Country",
        "local_element": "Country",
        "usage": "FILTER"
      }
    ]
  }
}
```

**Use Case**:

- Show only contacts from the selected country
- The value help is filtered by the `Country` field value
- `usage: #FILTER` means the binding is used for filtering

**Key Features**:

- `label`: Custom label for the value help dialog
- `additionalBinding`: Array of field bindings
- `element`: Field in the value help entity
- `localElement`: Field in the current entity
- `usage: #FILTER`: Use for filtering the value help results

---

### 3. Collective Value Help Pattern

**Purpose**: Populate multiple fields from a single value help selection

**Pattern**:

```cds
@Consumption.valueHelpDefinition: [{ entity: { name: '/DMO/FSA_D_CountryCVH', element: 'Country' },
                                     additionalBinding: [{ element: 'Region',
                                                           localElement: 'Region' }] }]
Country
```

**Context Structure**:

```json
{
  "consumption_value_help": {
    "entity": "/DMO/FSA_D_CountryCVH",
    "element": "Country",
    "additional_binding": [
      {
        "element": "Region",
        "local_element": "Region"
      }
    ]
  }
}
```

**Use Case**:

- When user selects a country, the region field is automatically populated
- No `usage` specified means `usage: #RESULT` (default)
- Multiple fields can be populated from one selection

**Key Features**:

- Omitting `usage` defaults to `#RESULT`
- Automatically fills related fields
- Reduces user input effort

---

### 4. useForValidation Pattern

**Purpose**: Validate user input against value help entries

**Pattern**:

```cds
@Consumption.valueHelpDefinition: [{ entity: { name: 'I_RegionVH', element: 'Region' },
                                     qualifier: 'RegionValueHelp',
                                     useForValidation: true,
                                     additionalBinding: [{ element: 'Country',
                                                           localElement: 'Country' }] }]
Region
```

**Context Structure**:

```json
{
  "consumption_value_help": {
    "entity": "I_RegionVH",
    "element": "Region",
    "qualifier": "RegionValueHelp",
    "use_for_validation": true,
    "additional_binding": [
      {
        "element": "Country",
        "local_element": "Country"
      }
    ]
  }
}
```

**Use Case**:

- User can type a region code directly
- System validates the entered value against the value help
- Shows error if invalid value is entered
- Can be combined with dependent filters

**Key Features**:

- `useForValidation: true`: Enable validation
- `qualifier`: Unique identifier when multiple value helps exist for the same field
- Allows free-text entry with validation

---

### 5. Multiple Value Helps with Qualifiers

**Purpose**: Define multiple value helps for the same field

**Pattern**:

```cds
@Consumption.valueHelpDefinition: [
  { entity: { name: 'I_RegionVH', element: 'Region' },
    qualifier: 'RegionByCountry',
    additionalBinding: [{ element: 'Country', localElement: 'Country' }] },
  { entity: { name: 'I_RegionStdVH', element: 'Region' },
    qualifier: 'AllRegions' }
]
Region
```

**Context Structure**:

```json
{
  "consumption_value_help": [
    {
      "entity": "I_RegionVH",
      "element": "Region",
      "qualifier": "RegionByCountry",
      "additional_binding": [
        {
          "element": "Country",
          "local_element": "Country"
        }
      ]
    },
    {
      "entity": "I_RegionStdVH",
      "element": "Region",
      "qualifier": "AllRegions"
    }
  ]
}
```

**Use Case**:

- Provide different value help options for the same field
- User can choose which value help to use
- Each qualifier represents a different value help dialog

**Key Features**:

- Array of value help definitions
- Each must have a unique `qualifier`
- UI shows multiple value help buttons

---

### 6. Result Binding Pattern

**Purpose**: Populate target field from value help selection

**Pattern**:

```cds
@Consumption.valueHelpDefinition: [{ entity: { name: '/DMO/FSA_I_Criticality', element: 'Code' },
                                     additionalBinding: [{ element: 'Name',
                                                           localElement: 'FieldWithCriticality',
                                                           usage: #RESULT }] }]
CriticalityCode
```

**Context Structure**:

```json
{
  "consumption_value_help": {
    "entity": "/DMO/FSA_I_Criticality",
    "element": "Code",
    "additional_binding": [
      {
        "element": "Name",
        "local_element": "FieldWithCriticality",
        "usage": "RESULT"
      }
    ]
  }
}
```

**Use Case**:

- Select criticality code
- Automatically populate the criticality name field
- `usage: #RESULT` explicitly marks this as a result binding

**Key Features**:

- `usage: #RESULT`: Populate field from selection
- Can combine multiple result bindings
- Different from collective value help (explicit usage)

---

### 7. Foreign Key Association Pattern

**Purpose**: Link value help field to its association

**Pattern**:

```cds
@ObjectModel.foreignKey.association: '_Navigation'
@Consumption.valueHelpDefinition: [{ entity: { name: '/DMO/FSA_I_Navigation', element: 'ID' } }]
NavigationID
```

**Context Structure**:

```json
{
  "consumption_value_help": {
    "entity": "/DMO/FSA_I_Navigation",
    "element": "ID"
  },
  "object_model_foreign_key": {
    "association": "_Navigation"
  }
}
```

**Use Case**:

- Link the field to its foreign key association
- Enables navigation to related entity
- Improves semantic understanding

**Key Features**:

- `@ObjectModel.foreignKey.association`: Links to association
- Works with value help
- Enables drill-down navigation

---

## Combined Patterns

### Example: Complete Entity with All Patterns

```cds
define root view entity ZR_SAMPLE_ENTITY
  as select from zsample_entity
  association [0..1] to /DMO/FSA_I_Contact as _Contact
    on $projection.ContactID = _Contact.ID
  association [0..1] to I_Country as _Country
    on $projection.Country = _Country.Country
{
  key entity_id as EntityID,

      // Dependent Filter: Filter contacts by country
      @Consumption.valueHelpDefinition: [{ entity: { name: '/DMO/FSA_I_Contact', element: 'ID' },
                                           label: 'Contacts',
                                           additionalBinding: [{ element: 'Country',
                                                                 localElement: 'Country',
                                                                 usage: #FILTER }] }]
      contact_id as ContactID,

      // Collective Value Help: Populate region when country is selected
      @Consumption.valueHelpDefinition: [{ entity: { name: '/DMO/FSA_D_CountryCVH', element: 'Country' },
                                           additionalBinding: [{ element: 'Region',
                                                                 localElement: 'Region' }] }]
      country as Country,

      // useForValidation: Validate entered region code
      @Consumption.valueHelpDefinition: [{ entity: { name: 'I_RegionVH', element: 'Region' },
                                           qualifier: 'RegionValueHelp',
                                           useForValidation: true,
                                           additionalBinding: [{ element: 'Country',
                                                                 localElement: 'Country' }] }]
      region as Region,

      // Result Binding: Populate description from code selection
      @Consumption.valueHelpDefinition: [{ entity: { name: '/DMO/FSA_I_Criticality', element: 'Code' },
                                           additionalBinding: [{ element: 'Name',
                                                                 localElement: 'FieldWithCriticality',
                                                                 usage: #RESULT }] }]
      criticality_code as CriticalityCode,

      field_with_criticality as FieldWithCriticality,

      // Foreign Key Association
      @ObjectModel.foreignKey.association: '_Navigation'
      @Consumption.valueHelpDefinition: [{ entity: { name: '/DMO/FSA_I_Navigation', element: 'ID' } }]
      navigation_id as NavigationID,

      /* Associations */
      _Contact,
      _Country,
      _Navigation
}
```

---

## Template Integration

### Supported Templates

1. **root_view.cds.j2** - Root transactional views
2. **consumption_view.cds.j2** - Consumption projection views
3. **interface_view.cds.j2** - Interface views

### Context Data Structure

All templates support the following field-level context structure:

```json
{
  "fields": [
    {
      "source_name": "field_name",
      "cds_name": "FieldName",
      "consumption_value_help": {
        "entity": "ValueHelpEntity",
        "element": "ValueHelpElement",
        "label": "Optional Label",
        "qualifier": "Optional Qualifier",
        "use_for_validation": true,
        "additional_binding": [
          {
            "element": "SourceField",
            "local_element": "TargetField",
            "usage": "FILTER or RESULT"
          }
        ]
      },
      "object_model_foreign_key": {
        "association": "_AssociationName"
      }
    }
  ]
}
```

---

## Best Practices

### 1. Dependent Filters

- Always use `usage: #FILTER` for filtering
- Ensure the filter field exists in the current entity
- Filter field should be populated before value help is opened

### 2. Collective Value Helps

- Omit `usage` or use `usage: #RESULT` for result bindings
- Ensure target fields exist in the current entity
- Consider user experience when auto-populating fields

### 3. Validation

- Use `useForValidation: true` when users can type values
- Combine with dependent filters for context-aware validation
- Provide clear error messages for invalid entries

### 4. Qualifiers

- Use unique qualifiers for multiple value helps
- Use descriptive qualifier names
- Document the purpose of each qualifier

### 5. Foreign Key Associations

- Always link value help fields to their associations
- Ensures proper navigation and semantic understanding
- Improves data integrity

---

## Testing

### Test Context File

See: `tests/fixtures/template_contexts/advanced_value_help_context.json`

This file contains examples of all value help patterns.

### Verification Steps

1. Render template with test context
2. Verify all `@Consumption.valueHelpDefinition` annotations are present
3. Check `additionalBinding` syntax
4. Verify `usage` values are correct (`#FILTER` or `#RESULT`)
5. Confirm `@ObjectModel.foreignKey.association` is present where needed

---

## References

- **SAP Fiori Feature Showcase**: https://github.com/SAP-samples/abap-platform-fiori-feature-showcase
- **Source File**: `/DMO/FSA_R_RootTP` (Root View)
- **Pattern Documentation**: `templates/docs/fiori_feature_showcase_patterns.md`

---

**Document Created**: 2025-10-20  
**Last Updated**: 2025-10-20  
**Author**: Kiro AI Assistant
