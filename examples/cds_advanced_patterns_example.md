# CDS View Advanced Patterns Example

## Overview

This document demonstrates advanced CDS view patterns integrated from the SAP Fiori Feature Showcase, including:

1. **@ObjectModel.semanticKey** - Enhanced semantic key support
2. **@ObjectModel.foreignKey.association** - Foreign key associations
3. **cast with preserving type** - Type casting while preserving type information
4. **Multiple value helps with qualifiers** - Multiple value help definitions on same field
5. **additionalBinding with usage** - Dependent filters and collective value helps

## Pattern 1: Semantic Key

### Description

Semantic keys identify entities in a business context. They are used for:

- Entity identification in UI
- Search and navigation
- Duplicate detection

### Context Data

```json
{
  "entity": {
    "view_name": "ZI_PRODUCT",
    "description": "Product Interface View",
    "table_name": "zproduct",
    "semantic_key": ["ProductID", "ProductName"],
    "fields": [
      {
        "source_name": "product_id",
        "cds_name": "ProductID",
        "is_key": true
      },
      {
        "source_name": "product_name",
        "cds_name": "ProductName",
        "is_key": false
      }
    ]
  }
}
```

### Generated CDS View

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Product Interface View'
@ObjectModel.semanticKey: ['ProductID', 'ProductName']
define root view entity ZI_PRODUCT
  as select from zproduct
{
  key product_id as ProductID,
      product_name as ProductName
}
```

### Usage

- Fiori Elements uses semantic key for entity identification
- Displayed in breadcrumbs and navigation
- Used in search results

---

## Pattern 2: Foreign Key Association

### Description

Links fields to their foreign key associations for:

- Automatic navigation
- Value help integration
- Data integrity

### Context Data

```json
{
  "entity": {
    "view_name": "ZI_ORDER",
    "description": "Order Interface View",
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
        "is_key": false,
        "object_model_foreign_key": {
          "association": "_Customer"
        }
      }
    ],
    "associations": [
      {
        "cardinality": "0..1",
        "target": "ZI_CUSTOMER",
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
@EndUserText.label: 'Order Interface View'
define root view entity ZI_ORDER
  as select from zorder
  association [0..1] to ZI_CUSTOMER as _Customer
    on $projection.CustomerID = _Customer.CustomerID
{
  key order_id as OrderID,

      @ObjectModel.foreignKey.association: '_Customer'
      customer_id as CustomerID,

  // Associations
  _Customer
}
```

### Usage

- Enables navigation from order to customer
- Provides automatic value help
- Validates customer ID against existing customers

---

## Pattern 3: Cast with Preserving Type

### Description

Type casting while preserving original type information for:

- Custom data types with special UI rendering
- Progress indicators
- Rating stars
- Radial charts

### Context Data

```json
{
  "entity": {
    "view_name": "ZI_TASK",
    "description": "Task Interface View",
    "table_name": "ztask",
    "fields": [
      {
        "source_name": "task_id",
        "cds_name": "TaskID",
        "is_key": true
      },
      {
        "source_name": "progress_value",
        "cds_name": "ProgressValue",
        "is_key": false
      },
      {
        "cds_name": "ProgressIndicator",
        "is_key": false,
        "cast_preserving_type": {
          "source_field": "ProgressValue",
          "target_type": "Z_PROGRESS_TYPE"
        },
        "description": "Progress as indicator"
      },
      {
        "cds_name": "RadialProgress",
        "is_key": false,
        "cast_preserving_type": {
          "source_field": "ProgressValue",
          "target_type": "Z_RADIAL_TYPE"
        },
        "description": "Progress as radial chart"
      }
    ]
  }
}
```

### Generated CDS View

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Task Interface View'
define root view entity ZI_TASK
  as select from ztask
{
  key task_id as TaskID,
      progress_value as ProgressValue,
      cast ( ProgressValue as Z_PROGRESS_TYPE preserving type ) as ProgressIndicator, // Progress as indicator
      cast ( ProgressValue as Z_RADIAL_TYPE preserving type ) as RadialProgress // Progress as radial chart
}
```

### Usage

- `Z_PROGRESS_TYPE` renders as linear progress bar
- `Z_RADIAL_TYPE` renders as radial/circular progress indicator
- Same data, different visualizations
- Preserves type information for UI5 controls

---

## Pattern 4: Multiple Value Helps with Qualifiers

### Description

Define multiple value help options for the same field:

- Different value help sources
- Context-dependent value helps
- User can choose which value help to use

### Context Data

```json
{
  "entity": {
    "view_name": "ZI_CONTACT",
    "description": "Contact Interface View",
    "table_name": "zcontact",
    "fields": [
      {
        "source_name": "contact_id",
        "cds_name": "ContactID",
        "is_key": true
      },
      {
        "source_name": "region",
        "cds_name": "Region",
        "is_key": false,
        "consumption_value_help": [
          {
            "entity": "I_RegionVH",
            "element": "Region",
            "qualifier": "RegionStandard",
            "label": "Standard Region",
            "use_for_validation": true,
            "additional_binding": [
              {
                "element": "Country",
                "local_element": "Country",
                "usage": "FILTER"
              }
            ]
          },
          {
            "entity": "ZI_REGION_CUSTOM_VH",
            "element": "RegionCode",
            "qualifier": "RegionCustom",
            "label": "Custom Region List",
            "use_for_validation": false
          }
        ]
      }
    ]
  }
}
```

### Generated CDS View

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Contact Interface View'
define root view entity ZI_CONTACT
  as select from zcontact
{
  key contact_id as ContactID,

      @Consumption.valueHelpDefinition: [
        { entity: { name: 'I_RegionVH', element: 'Region' },
          label: 'Standard Region',
          qualifier: 'RegionStandard',
          useForValidation: true,
          additionalBinding: [{ element: 'Country',
                                localElement: 'Country',
                                usage: #FILTER }] },
        { entity: { name: 'ZI_REGION_CUSTOM_VH', element: 'RegionCode' },
          label: 'Custom Region List',
          qualifier: 'RegionCustom' }
      ]
      region as Region
}
```

### Usage

- User sees dropdown with two value help options:
  - "Standard Region" - Filtered by country
  - "Custom Region List" - Shows all custom regions
- First value help validates input
- Second value help is for reference only

---

## Pattern 5: Dependent Filter (additionalBinding with usage: #FILTER)

### Description

Filter value help results based on another field's value:

- Country filters regions
- Category filters products
- Department filters employees

### Context Data

```json
{
  "entity": {
    "view_name": "ZI_ADDRESS",
    "description": "Address Interface View",
    "table_name": "zaddress",
    "fields": [
      {
        "source_name": "address_id",
        "cds_name": "AddressID",
        "is_key": true
      },
      {
        "source_name": "country",
        "cds_name": "Country",
        "is_key": false,
        "consumption_value_help": {
          "entity": "I_Country",
          "element": "Country",
          "use_for_validation": true
        }
      },
      {
        "source_name": "region",
        "cds_name": "Region",
        "is_key": false,
        "consumption_value_help": {
          "entity": "I_Region",
          "element": "Region",
          "label": "Region",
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
    ]
  }
}
```

### Generated CDS View

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Address Interface View'
define root view entity ZI_ADDRESS
  as select from zaddress
{
  key address_id as AddressID,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'I_Country', element: 'Country' },
                                           useForValidation: true }]
      country as Country,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'I_Region', element: 'Region' },
                                           label: 'Region',
                                           useForValidation: true,
                                           additionalBinding: [{ element: 'Country',
                                                                 localElement: 'Country',
                                                                 usage: #FILTER }] }]
      region as Region
}
```

### Usage

1. User selects Country = "US"
2. Region value help automatically filters to show only US regions
3. If user changes Country to "DE", Region value help updates to show German regions
4. Prevents invalid combinations (e.g., US country with German region)

---

## Pattern 6: Collective Value Help (additionalBinding with usage: #RESULT)

### Description

Populate multiple fields from a single value help selection:

- Select country, get region automatically
- Select product, get category and price
- Select employee, get department and manager

### Context Data

```json
{
  "entity": {
    "view_name": "ZI_LOCATION",
    "description": "Location Interface View",
    "table_name": "zlocation",
    "fields": [
      {
        "source_name": "location_id",
        "cds_name": "LocationID",
        "is_key": true
      },
      {
        "source_name": "country",
        "cds_name": "Country",
        "is_key": false,
        "consumption_value_help": {
          "entity": "ZI_COUNTRY_REGION_CVH",
          "element": "Country",
          "label": "Country with Region",
          "use_for_validation": true,
          "additional_binding": [
            {
              "element": "Region",
              "local_element": "Region",
              "usage": "RESULT"
            },
            {
              "element": "City",
              "local_element": "City",
              "usage": "RESULT"
            }
          ]
        }
      },
      {
        "source_name": "region",
        "cds_name": "Region",
        "is_key": false
      },
      {
        "source_name": "city",
        "cds_name": "City",
        "is_key": false
      }
    ]
  }
}
```

### Generated CDS View

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Location Interface View'
define root view entity ZI_LOCATION
  as select from zlocation
{
  key location_id as LocationID,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'ZI_COUNTRY_REGION_CVH', element: 'Country' },
                                           label: 'Country with Region',
                                           useForValidation: true,
                                           additionalBinding: [{ element: 'Region',
                                                                 localElement: 'Region',
                                                                 usage: #RESULT },
                                                               { element: 'City',
                                                                 localElement: 'City',
                                                                 usage: #RESULT }] }]
      country as Country,

      region as Region,
      city as City
}
```

### Usage

1. User opens Country value help
2. Value help shows: Country, Region, City columns
3. User selects row: "US", "California", "San Francisco"
4. System automatically fills:
   - Country = "US"
   - Region = "California"
   - City = "San Francisco"
5. Saves user time and ensures data consistency

---

## Pattern 7: Combined Patterns - Complete Example

### Description

Real-world example combining multiple patterns:

- Semantic key for entity identification
- Foreign key associations for navigation
- Dependent filters for data integrity
- Collective value help for efficiency
- Cast preserving type for visualization

### Context Data

```json
{
  "entity": {
    "view_name": "ZI_PROJECT",
    "description": "Project Management Interface View",
    "table_name": "zproject",
    "semantic_key": ["ProjectID", "ProjectName"],
    "fields": [
      {
        "source_name": "project_id",
        "cds_name": "ProjectID",
        "is_key": true
      },
      {
        "source_name": "project_name",
        "cds_name": "ProjectName",
        "is_key": false
      },
      {
        "source_name": "manager_id",
        "cds_name": "ManagerID",
        "is_key": false,
        "object_model_foreign_key": {
          "association": "_Manager"
        },
        "consumption_value_help": {
          "entity": "ZI_EMPLOYEE_VH",
          "element": "EmployeeID",
          "label": "Project Manager",
          "use_for_validation": true,
          "additional_binding": [
            {
              "element": "Department",
              "local_element": "Department",
              "usage": "RESULT"
            }
          ]
        }
      },
      {
        "source_name": "department",
        "cds_name": "Department",
        "is_key": false
      },
      {
        "source_name": "country",
        "cds_name": "Country",
        "is_key": false,
        "consumption_value_help": {
          "entity": "I_Country",
          "element": "Country",
          "use_for_validation": true
        }
      },
      {
        "source_name": "region",
        "cds_name": "Region",
        "is_key": false,
        "consumption_value_help": {
          "entity": "I_Region",
          "element": "Region",
          "use_for_validation": true,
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
        "source_name": "completion_pct",
        "cds_name": "CompletionPercentage",
        "is_key": false
      },
      {
        "cds_name": "ProgressIndicator",
        "is_key": false,
        "cast_preserving_type": {
          "source_field": "CompletionPercentage",
          "target_type": "Z_PROGRESS_TYPE"
        },
        "description": "Visual progress indicator"
      }
    ],
    "associations": [
      {
        "cardinality": "0..1",
        "target": "ZI_EMPLOYEE",
        "alias": "_Manager",
        "source_field": "ManagerID",
        "target_field": "EmployeeID"
      }
    ]
  }
}
```

### Generated CDS View

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Project Management Interface View'
@ObjectModel.semanticKey: ['ProjectID', 'ProjectName']
define root view entity ZI_PROJECT
  as select from zproject
  association [0..1] to ZI_EMPLOYEE as _Manager
    on $projection.ManagerID = _Manager.EmployeeID
{
  key project_id as ProjectID,
      project_name as ProjectName,

      @ObjectModel.foreignKey.association: '_Manager'
      @Consumption.valueHelpDefinition: [{ entity: { name: 'ZI_EMPLOYEE_VH', element: 'EmployeeID' },
                                           label: 'Project Manager',
                                           useForValidation: true,
                                           additionalBinding: [{ element: 'Department',
                                                                 localElement: 'Department',
                                                                 usage: #RESULT }] }]
      manager_id as ManagerID,

      department as Department,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'I_Country', element: 'Country' },
                                           useForValidation: true }]
      country as Country,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'I_Region', element: 'Region' },
                                           useForValidation: true,
                                           additionalBinding: [{ element: 'Country',
                                                                 localElement: 'Country',
                                                                 usage: #FILTER }] }]
      region as Region,

      completion_pct as CompletionPercentage,
      cast ( CompletionPercentage as Z_PROGRESS_TYPE preserving type ) as ProgressIndicator, // Visual progress indicator

  // Associations
  _Manager
}
```

### Usage Scenario

1. **Entity Identification**: ProjectID and ProjectName shown in breadcrumbs
2. **Manager Selection**:
   - User opens Manager value help
   - Selects "John Doe"
   - Department automatically filled with "IT"
   - Can navigate to manager details via association
3. **Location Selection**:
   - User selects Country = "Germany"
   - Region value help filtered to German regions only
   - Prevents invalid combinations
4. **Progress Visualization**:
   - CompletionPercentage = 75
   - ProgressIndicator renders as visual progress bar
   - Same data, better UX

---

## Testing the Patterns

### Test Case 1: Semantic Key

```python
# Test semantic key generation
context = {
    "entity": {
        "view_name": "ZI_TEST",
        "semantic_key": ["Field1", "Field2"],
        # ... other fields
    }
}

# Expected output should contain:
# @ObjectModel.semanticKey: ['Field1', 'Field2']
```

### Test Case 2: Multiple Value Helps

```python
# Test multiple value helps with qualifiers
context = {
    "entity": {
        "fields": [
            {
                "cds_name": "Region",
                "consumption_value_help": [
                    {
                        "entity": "I_RegionVH",
                        "element": "Region",
                        "qualifier": "Standard"
                    },
                    {
                        "entity": "ZI_REGION_CUSTOM",
                        "element": "Region",
                        "qualifier": "Custom"
                    }
                ]
            }
        ]
    }
}

# Expected: Two value help definitions with different qualifiers
```

### Test Case 3: Cast Preserving Type

```python
# Test cast with preserving type
context = {
    "entity": {
        "fields": [
            {
                "cds_name": "ProgressBar",
                "cast_preserving_type": {
                    "source_field": "ProgressValue",
                    "target_type": "Z_PROGRESS_TYPE"
                }
            }
        ]
    }
}

# Expected output:
# cast ( ProgressValue as Z_PROGRESS_TYPE preserving type ) as ProgressBar
```

---

## References

- **SAP Fiori Feature Showcase**: https://github.com/SAP-samples/abap-platform-fiori-feature-showcase
- **Pattern Documentation**: `templates/docs/fiori_feature_showcase_patterns.md`
- **Template Files**:
  - `templates/cds/interface_view.cds.j2`
  - `templates/cds/root_view.cds.j2`
  - `templates/cds/consumption_view.cds.j2`

---

**Document Created**: 2025-10-20  
**Author**: Kiro AI Assistant  
**Task**: 24.8 CDS View 고급 패턴 통합
