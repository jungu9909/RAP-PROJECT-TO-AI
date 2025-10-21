# SAP Official RAP Workshop Patterns

This document describes the SAP RAP patterns extracted from official SAP workshops (RAP100 and RAP110) and how they are implemented in our templates.

## Overview

The templates in this repository are based on official SAP ABAP RESTful Application Programming (RAP) model patterns from:

- **RAP100**: Build Fiori Apps with the ABAP RESTful Application Programming Model
- **RAP110**: Advanced RAP Development

## RAP100 Patterns

### 1. Abstract Entity Pattern

**Purpose**: Define parameter types for actions and result types for functions.

**Template**: `templates/cds/abstract_entity.ddls.j2`

**Example from RAP100**:

```abap
@EndUserText.label: 'Parameter for Travel Discount'
define abstract entity /DMO/A_TRAVEL_DISCOUNT
{
  @Consumption.valueHelpDefinition: [ {
    entity: {
      name: '/DMO/I_Customer_StdVH',
      element: 'CustomerID'
    }
  } ]
  discount_percent : abap.int1;
}
```

**Usage in Templates**:

- Action parameters (e.g., `deductDiscount` action)
- Function result types
- Factory action parameters

**Key Features**:

- `@Consumption.valueHelpDefinition` for parameter value helps
- `additionalBinding` for dependent value helps
- Simple field definitions without database persistence

---

### 2. Large Object (Attachment) Pattern

**Purpose**: Handle file attachments in RAP applications.

**Templates**:

- `templates/cds/root_view.cds.j2`
- `templates/cds/consumption_view.cds.j2`

**Example from RAP100**:

```abap
@Semantics.largeObject: {
  mimeType: 'MimeType',
  fileName: 'FileName',
  acceptableMimeTypes: ['image/png', 'image/jpeg'],
  contentDispositionPreference: #ATTACHMENT
}
attachment as Attachment,

@Semantics.mimeType: true
mime_type as MimeType,

file_name as FileName,
```

**Key Features**:

- `@Semantics.largeObject` annotation with mime type and file name references
- `@Semantics.mimeType` for MIME type field
- `acceptableMimeTypes` to restrict file types
- `contentDispositionPreference` for download behavior

---

### 3. Early Numbering Pattern

**Purpose**: Generate primary keys before save (during create).

**Templates**:

- `templates/behavior/behavior_definition.bdef.j2`
- `templates/behavior/behavior_implementation.abap.j2`

**Example from RAP100**:

```abap
define behavior for ZRAP100_R_TRAVELTP_SOL alias Travel
early numbering
{
  // ... behavior definition
}
```

**Implementation**:

```abap
METHOD earlynumbering_create.
  " Generate TravelID for new entities
  " Can use number range or sequential numbering
  " Supports draft-enabled scenarios
ENDMETHOD.
```

**Key Features**:

- `early numbering` keyword in behavior definition
- `earlynumbering_create` method for parent entities
- `earlynumbering_cba_<child>` for child entities
- Idempotent (checks if ID already set)
- Draft-aware (%is_draft parameter)

---

### 4. Factory Action Pattern

**Purpose**: Create new entity instances with or without copying from existing ones.

**Templates**:

- `templates/behavior/behavior_definition.bdef.j2`
- `templates/behavior/behavior_implementation.abap.j2`

**Example from RAP100**:

```abap
factory action copyTravel [1];
```

**Implementation**:

```abap
METHOD copyTravel.
  " Read existing travel to copy
  " Create new travel with adjusted data
  " Return mapped instance
ENDMETHOD.
```

**Key Features**:

- `factory action` keyword
- Can copy from existing instances
- Can create with default values
- Returns new instance in `mapped` structure
- Cardinality specification `[1]`

---

### 5. Instance Action with Parameter

**Purpose**: Execute business logic on existing instances with parameters.

**Example from RAP100**:

```abap
action ( features : instance ) deductDiscount
  parameter /dmo/a_travel_discount
  result [1] $self;
```

**Key Features**:

- `parameter` keyword for input
- `result [1] $self` returns modified instance
- `features : instance` for dynamic feature control
- Parameter validation in implementation

---

### 6. Draft Actions

**Purpose**: Support draft-enabled scenarios with standard draft operations.

**Example from RAP100**:

```abap
draft action ( features : instance ) Edit;
draft action Activate optimized;
draft action Discard;
draft action Resume;
draft determine action Prepare
{
  validation validateCustomer;
  validation validateDates;
}
```

**Key Features**:

- `Edit`: Switch to edit mode
- `Activate`: Save draft to active
- `Discard`: Delete draft
- `Resume`: Resume editing
- `Prepare`: Execute validations before activate

---

## RAP110 Patterns

### 7. Late Numbering Pattern

**Purpose**: Generate primary keys during save (not during create).

**Example from RAP110**:

```abap
define behavior for ZRAP110_R_TRAVELTP_SOL alias Travel
late numbering
{
  // ... behavior definition
}
```

**Key Features**:

- `late numbering` keyword
- `save_modified` method for implementation
- Useful when ID depends on database sequence
- Child entities typically use late numbering

---

### 8. Side Effects Pattern

**Purpose**: Automatically refresh UI fields when related fields change.

**Template**: `templates/behavior/behavior_definition.bdef.j2`

**Example from RAP110**:

```abap
side effects
{
  field BookingFee affects field TotalPrice;
  field CurrencyCode affects field TotalPrice;
  determine action checkDates executed on field BeginDate, field EndDate affects messages;
}
```

**Key Features**:

- `field X affects field Y`: Field-to-field dependency
- `field X affects entity Y`: Field affects related entity
- `determine action X executed on field Y affects messages`: Action triggers message refresh
- Automatic UI refresh without full page reload

---

### 9. Business Events Pattern

**Purpose**: Raise events when business operations occur.

**Template**: `templates/behavior/behavior_definition.bdef.j2`

**Example from RAP110**:

```abap
event travel_accepted parameter ZRAP110_A_Travel_SOL;
event travel_rejected;
```

**Implementation**:

```abap
RAISE ENTITY EVENT ZRAP110_R_TRAVELTP_SOL~travel_accepted
  FROM VALUE #(
    FOR travel IN travels_updated (
      %key = travel-%key
      %param = travel
    )
  ).
```

**Key Features**:

- `event` keyword in behavior definition
- Optional `parameter` for event data
- `RAISE ENTITY EVENT` in implementation
- Can be consumed by event handlers

---

### 10. Determine Action Pattern

**Purpose**: Execute validations on demand (not just on save).

**Example from RAP110**:

```abap
determine action checkDates
{
  validation validateDates;
}
```

**Key Features**:

- `determine action` keyword
- Links to existing validations
- Can be triggered manually from UI
- Used with side effects for immediate feedback

---

### 11. Virtual Element Pattern

**Purpose**: Calculate fields dynamically without database storage.

**Templates**:

- `templates/cds/consumption_view.cds.j2`
- `templates/abap/calculator_class.abap.j2`

**Example from RAP110**:

```abap
@ObjectModel.virtualElementCalculatedBy: 'ABAP:ZRAP110_CALC_TRAV_ELEM_SOL'
@EndUserText.label: 'Overall Status Indicator'
virtual OverallStatusIndicator : abap.int2,
```

**Calculator Class**:

```abap
CLASS zrap110_calc_trav_elem_sol DEFINITION
  PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_sadl_exit_calc_element_read.
ENDCLASS.
```

**Key Features**:

- `@ObjectModel.virtualElementCalculatedBy` annotation
- `virtual` keyword in CDS view
- Calculator class implements `if_sadl_exit_calc_element_read`
- Calculated on-the-fly during read operations

---

### 12. Function Pattern

**Purpose**: Read-only operations that return calculated results.

**Example from RAP110**:

```abap
function getDaysToFlight result [1] ZRAP110_A_DaysToFlight_SOL;
```

**Key Features**:

- `function` keyword (not `action`)
- Read-only (no modify operations)
- Returns result type
- Can be called from UI

---

### 13. Parent-Child Composition Pattern

**Purpose**: Define hierarchical entity relationships with dependent behavior.

**Example from RAP110**:

```abap
define root view entity ZRAP110_R_TRAVELTP_SOL
{
  // ...
  composition [0..*] of ZRAP110_R_BOOKINGTP_SOL as _Booking
}

define behavior for ZRAP110_R_BOOKINGTP_SOL alias Booking
lock dependent by _Travel
authorization dependent by _Travel
late numbering
{
  // ... child behavior
  association _Travel { with draft; };
}
```

**Key Features**:

- `composition [0..*]` in parent view
- `lock dependent by` in child behavior
- `authorization dependent by` in child behavior
- Child inherits draft state from parent
- Side effects can affect parent fields

---

### 14. Static Factory Action with Parameter

**Purpose**: Create instances without requiring an existing instance.

**Example from RAP110**:

```abap
static default factory action createTravel
  parameter ZRAP110_A_Create_Travel_SOL [1];
```

**Key Features**:

- `static` keyword (no instance required)
- `default` keyword (default create action)
- `factory action` creates new instance
- Parameter provides initial values

---

### 15. Additional Save Pattern

**Purpose**: Execute custom logic during save sequence.

**Example from RAP110**:

```abap
with additional save with full data;
```

**Key Features**:

- `with additional save` keyword
- `with full data` provides complete entity data
- `save` method in implementation class
- Useful for external API calls, logging, etc.

---

### 16. Localized Text Pattern

**Purpose**: Display translated text from text tables.

**Example from RAP110**:

```abap
_OverallStatus._Text.Text as OverallStatusText : localized,
```

**Key Features**:

- `: localized` suffix
- Automatically selects text based on user language
- Requires text association in interface view

---

### 17. Standard SAP Entity Associations

**Purpose**: Link to standard SAP entities for value helps and text.

**Template**: `templates/_macros/sap_associations.j2`

**Common Associations**:

- `/DMO/I_Agency` - Travel agencies
- `/DMO/I_Customer` - Customers
- `/DMO/I_Carrier` - Airlines
- `/DMO/I_Flight` - Flights
- `I_Currency` - Currencies
- `I_Country` - Countries

**Value Help Variants**:

- `/DMO/I_Agency_StdVH` - Agency value help
- `/DMO/I_Customer_StdVH` - Customer value help
- `I_CurrencyStdVH` - Currency value help

---

## Template Usage Examples

### Creating a Complete RAP Application

1. **Define Abstract Entities** (for action parameters)

```json
{
  "entity": {
    "entity_name": "Z_A_DISCOUNT_PARAM",
    "description": "Discount Parameter",
    "fields": [
      {
        "field_name": "discount_percent",
        "data_type": "abap.int1"
      }
    ]
  }
}
```

2. **Create Root View** (with large objects and associations)

```json
{
  "entity": {
    "view_name": "ZR_TRAVEL",
    "table_name": "ztravel",
    "fields": [
      {
        "source_name": "attachment",
        "cds_name": "Attachment",
        "large_object": {
          "mime_type_field": "MimeType",
          "file_name_field": "FileName",
          "acceptable_mime_types": ["image/png", "image/jpeg"]
        }
      }
    ],
    "compositions": [
      {
        "cardinality": "0..*",
        "target": "ZI_BOOKING",
        "alias": "_Booking"
      }
    ]
  }
}
```

3. **Define Behavior** (with all advanced features)

```json
{
  "behavior": {
    "entity_name": "ZR_TRAVEL",
    "early_numbering": true,
    "with_draft": true,
    "with_additional_save": true,
    "with_full_data": true,
    "side_effects": [
      {
        "type": "field_affects_field",
        "source_field": "BookingFee",
        "target_field": "TotalPrice"
      }
    ],
    "events": [
      {
        "name": "travel_accepted",
        "parameter": "Z_A_TRAVEL"
      }
    ],
    "actions": [
      {
        "name": "copyTravel",
        "factory": true,
        "static": false
      },
      {
        "name": "createTravel",
        "factory": true,
        "static": true,
        "parameter": "Z_A_CREATE_TRAVEL"
      }
    ],
    "functions": [
      {
        "name": "getDaysToFlight",
        "result": "Z_A_DAYS_TO_FLIGHT"
      }
    ]
  }
}
```

---

## References

### Official SAP Resources

- **RAP100 Workshop**: [SAP-samples/abap-platform-rap100](https://github.com/SAP-samples/abap-platform-rap100)
- **RAP110 Workshop**: [SAP-samples/abap-platform-rap110](https://github.com/SAP-samples/abap-platform-rap110)
- **SAP Help Portal**: [ABAP RESTful Application Programming Model](https://help.sap.com/docs/abap-cloud/abap-rap)

### Pattern Mapping

| Pattern          | RAP100 | RAP110 | Template                                                         |
| ---------------- | ------ | ------ | ---------------------------------------------------------------- |
| Abstract Entity  | ✓      | ✓      | `abstract_entity.ddls.j2`                                        |
| Large Object     | ✓      | ✓      | `root_view.cds.j2`, `consumption_view.cds.j2`                    |
| Early Numbering  | ✓      | -      | `behavior_definition.bdef.j2`, `behavior_implementation.abap.j2` |
| Late Numbering   | -      | ✓      | `behavior_definition.bdef.j2`, `behavior_implementation.abap.j2` |
| Factory Action   | ✓      | ✓      | `behavior_definition.bdef.j2`, `behavior_implementation.abap.j2` |
| Side Effects     | -      | ✓      | `behavior_definition.bdef.j2`                                    |
| Business Events  | -      | ✓      | `behavior_definition.bdef.j2`, `behavior_implementation.abap.j2` |
| Determine Action | -      | ✓      | `behavior_definition.bdef.j2`                                    |
| Virtual Element  | -      | ✓      | `consumption_view.cds.j2`, `calculator_class.abap.j2`            |
| Function         | -      | ✓      | `behavior_definition.bdef.j2`, `behavior_implementation.abap.j2` |
| Parent-Child     | -      | ✓      | `root_view.cds.j2`, `behavior_definition.bdef.j2`                |
| Additional Save  | -      | ✓      | `behavior_definition.bdef.j2`, `behavior_implementation.abap.j2` |
| Localized Text   | -      | ✓      | `consumption_view.cds.j2`                                        |
| SAP Associations | ✓      | ✓      | `sap_associations.j2`                                            |

---

## Best Practices

1. **Use Early Numbering** for simple scenarios without database sequences
2. **Use Late Numbering** for child entities or when using database sequences
3. **Define Side Effects** to improve user experience with automatic field updates
4. **Use Virtual Elements** for calculated fields that don't need persistence
5. **Implement Business Events** for integration with other systems
6. **Use Factory Actions** for complex create scenarios
7. **Leverage Standard SAP Associations** for consistent value helps
8. **Add Localized Text** for multi-language support
9. **Use Determine Actions** for on-demand validation
10. **Implement Additional Save** for external system integration

---

**Document Version**: 1.0  
**Last Updated**: 2025-10-20  
**Based on**: SAP RAP100 & RAP110 Official Workshops
