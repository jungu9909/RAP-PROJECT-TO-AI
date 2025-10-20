# Advanced Value Help Patterns - Quick Reference

## Overview

This guide provides quick examples of how to use advanced value help patterns in your SAP RAP templates.

## Pattern Quick Reference

### 1. Dependent Filter

**When to use**: Filter value help based on another field

```json
{
  "source_name": "contact_id",
  "cds_name": "ContactID",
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

**Result**: Only shows contacts from the selected country

---

### 2. Collective Value Help

**When to use**: Auto-populate related fields

```json
{
  "source_name": "country",
  "cds_name": "Country",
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

**Result**: Selecting a country automatically fills the region field

---

### 3. Validation

**When to use**: Validate typed values

```json
{
  "source_name": "region",
  "cds_name": "Region",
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

**Result**: User can type region code, system validates it

---

### 4. Result Binding

**When to use**: Explicitly populate a field

```json
{
  "source_name": "criticality_code",
  "cds_name": "CriticalityCode",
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

**Result**: Selecting a code populates the name field

---

### 5. Foreign Key Association

**When to use**: Link field to association

```json
{
  "source_name": "navigation_id",
  "cds_name": "NavigationID",
  "consumption_value_help": {
    "entity": "/DMO/FSA_I_Navigation",
    "element": "ID"
  },
  "object_model_foreign_key": {
    "association": "_Navigation"
  }
}
```

**Result**: Enables navigation to related entity

---

## Complete Example

### Context JSON

```json
{
  "entity": {
    "view_name": "ZR_ORDER",
    "description": "Order with Advanced Value Helps",
    "table_name": "zorder",
    "fields": [
      {
        "source_name": "order_id",
        "cds_name": "OrderID",
        "is_key": true
      },
      {
        "source_name": "customer_id",
        "cds_name": "CustomerID",
        "consumption_value_help": {
          "entity": "I_Customer",
          "element": "CustomerID",
          "label": "Customers",
          "additional_binding": [
            {
              "element": "Country",
              "local_element": "Country",
              "usage": "FILTER"
            }
          ]
        }
      },
      {
        "source_name": "country",
        "cds_name": "Country",
        "consumption_value_help": {
          "entity": "I_CountryVH",
          "element": "Country",
          "additional_binding": [
            {
              "element": "Region",
              "local_element": "Region"
            }
          ]
        }
      },
      {
        "source_name": "region",
        "cds_name": "Region",
        "consumption_value_help": {
          "entity": "I_RegionVH",
          "element": "Region",
          "use_for_validation": true,
          "additional_binding": [
            {
              "element": "Country",
              "local_element": "Country"
            }
          ]
        }
      }
    ],
    "associations": [
      {
        "cardinality": "0..1",
        "target": "I_Customer",
        "alias": "_Customer",
        "source_field": "CustomerID",
        "target_field": "CustomerID"
      }
    ]
  }
}
```

### Generated CDS View

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Order with Advanced Value Helps'
@VDM.viewType: #TRANSACTIONAL

define root view entity ZR_ORDER
  as select from zorder

  association [0..1] to I_Customer as _Customer
  on $projection.CustomerID = _Customer.CustomerID

{
  key order_id as OrderID,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'I_Customer', element: 'CustomerID' },
                                           label: 'Customers',
                                           additionalBinding: [{ element: 'Country',
                                                                 localElement: 'Country',
                                                                 usage: #FILTER }] }]
      customer_id as CustomerID,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'I_CountryVH', element: 'Country' },
                                           additionalBinding: [{ element: 'Region',
                                                                 localElement: 'Region' }] }]
      country as Country,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'I_RegionVH', element: 'Region' },
                                           useForValidation: true,
                                           additionalBinding: [{ element: 'Country',
                                                                 localElement: 'Country' }] }]
      region as Region,

      /* Associations */
      _Customer
}
```

## Usage Tips

### Dependent Filters

✓ **Do**: Use when value help should be context-aware  
✓ **Do**: Ensure filter field is populated before opening value help  
✗ **Don't**: Create circular dependencies

### Collective Value Helps

✓ **Do**: Use for related fields that are always filled together  
✓ **Do**: Keep the number of auto-populated fields reasonable  
✗ **Don't**: Override user-entered values unexpectedly

### Validation

✓ **Do**: Use when users might type values directly  
✓ **Do**: Provide clear error messages  
✗ **Don't**: Use for fields that should only be selected

### Result Binding

✓ **Do**: Use `usage: #RESULT` when you need explicit control  
✓ **Do**: Document which fields are auto-populated  
✗ **Don't**: Confuse with collective value help (no usage)

### Foreign Key Associations

✓ **Do**: Always link value help fields to associations  
✓ **Do**: Use for navigation and semantic clarity  
✗ **Don't**: Forget to define the association

## Testing

### Test Your Value Helps

1. **Dependent Filter**: Change filter field, verify value help updates
2. **Collective**: Select value, verify related fields populate
3. **Validation**: Type invalid value, verify error message
4. **Result Binding**: Select value, verify target field updates
5. **Foreign Key**: Click field, verify navigation works

### Common Issues

**Issue**: Value help doesn't filter  
**Solution**: Check `usage: #FILTER` is specified

**Issue**: Fields don't auto-populate  
**Solution**: Verify `localElement` matches field name exactly

**Issue**: Validation doesn't work  
**Solution**: Ensure `use_for_validation: true` is set

**Issue**: Navigation doesn't work  
**Solution**: Check association is defined and foreign key is set

## More Information

- **Full Documentation**: `templates/docs/advanced_value_help_patterns.md`
- **Test Context**: `tests/fixtures/template_contexts/advanced_value_help_context.json`
- **Test Script**: `tests/test_advanced_value_help.py`
- **Fiori Patterns**: `templates/docs/fiori_feature_showcase_patterns.md`

---

**Last Updated**: 2025-10-20  
**Author**: Kiro AI Assistant
