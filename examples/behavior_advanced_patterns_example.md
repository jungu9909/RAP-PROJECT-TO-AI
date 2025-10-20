# Behavior Definition Advanced Patterns Example

This example demonstrates all advanced Fiori Feature Showcase patterns supported in the behavior_definition.bdef.j2 template.

## Overview

This example is based on the SAP Fiori Feature Showcase (`/DMO/FSA_R_RootTP`) and demonstrates:

1. **strict ( 2 )** mode - Strictest validation
2. **features : instance** - Dynamic field/action control
3. **default function** for create/action/CBA
4. **determine action** with validations
5. **deep parameter** - Complex nested parameters
6. **result [1] $self** - Return modified entity
7. **Child entity validation references** - Parent referencing child validations
8. **mapping corresponding** - Simplified field mapping

## Context Data Structure

```json
{
  "behavior": {
    "scenario": "managed",
    "implementation_class": "ZBP_R_TRAVEL",
    "entity_name": "ZR_TRAVEL",
    "alias": "Travel",
    "strict_mode": 2,
    "with_draft": true,
    "persistent_table": "ztravel",
    "draft_table": "ztravel_d",
    "etag_master": "LocalLastChangedAt",
    "lock_master": "total etag LastChangedAt",
    "authorization_master": "instance",
    "early_numbering": false,
    "late_numbering": false,

    "create_enabled": true,
    "create_features": null,
    "create_default_function": "GetDefaultsForCreate",

    "update_enabled": true,
    "update_features": "instance",

    "delete_enabled": true,
    "delete_features": "instance",

    "draft_actions": true,
    "draft_determine_action_prepare": true,
    "prepare_validations": [
      {
        "name": "validateDates",
        "entity_prefix": null
      },
      {
        "name": "validateBookingFee",
        "entity_prefix": "Booking"
      }
    ],

    "readonly_fields": ["TravelID", "CreatedBy", "CreatedAt", "LastChangedAt"],
    "mandatory_fields": ["CustomerID", "BeginDate", "EndDate"],
    "mandatory_create_fields": ["AgencyID"],
    "readonly_update_fields": ["TravelID"],
    "features_fields": ["BookingFee"],

    "actions": [
      {
        "name": "acceptTravel",
        "internal": false,
        "static": false,
        "factory": false,
        "features": "instance",
        "parameter": null,
        "deep_parameter": false,
        "result": "$self",
        "result_cardinality": "1",
        "default_function": null,
        "external_function": null
      },
      {
        "name": "rejectTravel",
        "internal": false,
        "static": false,
        "factory": false,
        "features": "instance",
        "parameter": "Z_D_RejectReasonP",
        "deep_parameter": false,
        "result": "$self",
        "result_cardinality": "1",
        "default_function": null,
        "external_function": null
      },
      {
        "name": "deductDiscount",
        "internal": false,
        "static": false,
        "factory": false,
        "features": "instance",
        "parameter": "Z_D_DiscountP",
        "deep_parameter": true,
        "result": "$self",
        "result_cardinality": "1",
        "default_function": null,
        "external_function": null
      },
      {
        "name": "copyTravel",
        "internal": false,
        "static": false,
        "factory": true,
        "features": "instance",
        "parameter": null,
        "deep_parameter": false,
        "result": null,
        "result_cardinality": "1",
        "default_function": null,
        "external_function": null
      },
      {
        "name": "selectCustomer",
        "internal": false,
        "static": false,
        "factory": false,
        "features": "instance",
        "parameter": "Z_D_SelectCustomerP",
        "deep_parameter": false,
        "result": null,
        "result_cardinality": null,
        "default_function": "GetDefaultsForSelectCustomer",
        "external_function": null
      }
    ],

    "determine_actions": [
      {
        "name": "validateDates",
        "validations": [
          {
            "name": "validateBeginDate",
            "entity_prefix": null
          },
          {
            "name": "validateEndDate",
            "entity_prefix": null
          }
        ],
        "determinations": []
      },
      {
        "name": "validateBookings",
        "validations": [
          {
            "name": "validateFlightPrice",
            "entity_prefix": "Booking"
          }
        ],
        "determinations": []
      },
      {
        "name": "recalculateTotals",
        "validations": [],
        "determinations": [
          {
            "name": "calculateTotalPrice",
            "always": true
          }
        ]
      }
    ],

    "validations": [
      {
        "name": "validateCustomer",
        "create": true,
        "update": true,
        "fields": ["CustomerID"]
      },
      {
        "name": "validateDates",
        "create": true,
        "update": true,
        "fields": ["BeginDate", "EndDate"]
      }
    ],

    "determinations": [
      {
        "name": "calculateTotalPrice",
        "modify": true,
        "save": false,
        "always": false,
        "create": false,
        "update": false,
        "fields": ["BookingFee", "TotalPrice"]
      },
      {
        "name": "setInitialStatus",
        "modify": false,
        "save": true,
        "always": false,
        "create": true,
        "update": false,
        "fields": []
      }
    ],

    "functions": [
      {
        "name": "getTravelDays",
        "parameter": null,
        "result": "Z_D_TravelDaysR",
        "result_cardinality": "1"
      }
    ],

    "events": [
      {
        "name": "travel_accepted",
        "parameter": "Z_D_TravelAcceptedP"
      },
      {
        "name": "travel_rejected",
        "parameter": null
      }
    ],

    "side_effects": [
      {
        "type": "field_affects_field",
        "source_field": "BeginDate",
        "target_fields": ["TravelDays", "EndDate"]
      },
      {
        "type": "field_affects_field",
        "source_field": "EndDate",
        "target_fields": ["TravelDays"]
      },
      {
        "type": "field_affects_entity",
        "source_field": "CustomerID",
        "target_entity": "_Customer"
      },
      {
        "type": "action_affects_field",
        "action": "acceptTravel",
        "target_fields": ["OverallStatus", "StatusCriticality"]
      },
      {
        "type": "action_affects_field",
        "action": "rejectTravel",
        "target_fields": ["OverallStatus", "StatusCriticality"],
        "affects_permissions": true,
        "permissions_type": "action",
        "permissions_target": "acceptTravel"
      },
      {
        "type": "action_affects_self",
        "action": "deductDiscount"
      },
      {
        "type": "determine_action_affects_messages",
        "action": "validateDates",
        "fields": ["BeginDate", "EndDate"]
      },
      {
        "type": "self_affects_permissions",
        "permissions_type": "update",
        "permissions_target": "_Booking"
      },
      {
        "type": "determine_action_affects_field",
        "action": "recalculateTotals",
        "source_entity": "_Booking",
        "target_fields": ["TotalPrice", "BookingFee"]
      }
    ],

    "associations": [
      {
        "alias": "_Booking",
        "create": true,
        "features": "instance",
        "default_function": "GetDefaultsForBooking",
        "external_function": "GetDefaultsForCreateByAssociation"
      },
      {
        "alias": "_Customer",
        "create": false,
        "features": null,
        "default_function": null,
        "external_function": null
      }
    ],

    "mapping": true,
    "corresponding": true,
    "corresponding_only": false,
    "field_mappings": [
      { "cds_field": "TravelID", "db_field": "travel_id" },
      { "cds_field": "AgencyID", "db_field": "agency_id" },
      { "cds_field": "CustomerID", "db_field": "customer_id" },
      { "cds_field": "BeginDate", "db_field": "begin_date" },
      { "cds_field": "EndDate", "db_field": "end_date" },
      { "cds_field": "BookingFee", "db_field": "booking_fee" },
      { "cds_field": "TotalPrice", "db_field": "total_price" },
      { "cds_field": "CurrencyCode", "db_field": "currency_code" },
      { "cds_field": "Description", "db_field": "description" },
      { "cds_field": "OverallStatus", "db_field": "overall_status" },
      { "cds_field": "CreatedBy", "db_field": "created_by" },
      { "cds_field": "CreatedAt", "db_field": "created_at" },
      {
        "cds_field": "LocalLastChangedBy",
        "db_field": "local_last_changed_by"
      },
      {
        "cds_field": "LocalLastChangedAt",
        "db_field": "local_last_changed_at"
      },
      { "cds_field": "LastChangedAt", "db_field": "last_changed_at" }
    ],

    "child_behaviors": [
      {
        "entity_name": "ZR_BOOKING",
        "alias": "Booking",
        "implementation_class": "ZBP_R_BOOKING",
        "persistent_table": "zbooking",
        "draft_table": "zbooking_d",
        "etag_master": "LocalLastChangedAt",
        "parent_association": "_Travel",
        "late_numbering": true,
        "update_enabled": true,
        "update_features": "instance",
        "delete_enabled": true,
        "delete_features": "instance",
        "readonly_fields": ["TravelID", "BookingID"],
        "mandatory_fields": ["BookingDate", "CustomerID", "FlightPrice"],
        "features_fields": ["FlightPrice"],
        "actions": [
          {
            "name": "acceptBooking",
            "internal": false,
            "features": "instance",
            "parameter": null,
            "result": "$self",
            "result_cardinality": "1"
          }
        ],
        "validations": [
          {
            "name": "validateFlightPrice",
            "create": true,
            "update": true,
            "fields": ["FlightPrice"]
          },
          {
            "name": "validateBookingFee",
            "create": true,
            "update": true,
            "fields": ["BookingFee"]
          }
        ],
        "determinations": [
          {
            "name": "calculateBookingFee",
            "modify": true,
            "save": false,
            "create": false,
            "update": false,
            "fields": ["FlightPrice"]
          }
        ],
        "side_effects": [
          {
            "type": "field_affects_parent_field",
            "source_field": "FlightPrice",
            "target_field": "TotalPrice"
          },
          {
            "type": "field_affects_field",
            "source_field": "FlightPrice",
            "target_fields": ["BookingFee"]
          }
        ],
        "corresponding": true,
        "field_mappings": [
          { "cds_field": "TravelID", "db_field": "travel_id" },
          { "cds_field": "BookingID", "db_field": "booking_id" },
          { "cds_field": "BookingDate", "db_field": "booking_date" },
          { "cds_field": "CustomerID", "db_field": "customer_id" },
          { "cds_field": "FlightPrice", "db_field": "flight_price" },
          { "cds_field": "BookingFee", "db_field": "booking_fee" },
          { "cds_field": "CurrencyCode", "db_field": "currency_code" }
        ],
        "associations": []
      }
    ]
  }
}
```

## Generated Behavior Definition

```abap
managed implementation in class ZBP_R_TRAVEL unique;
strict ( 2 );
with draft;

define behavior for ZR_TRAVEL alias Travel
persistent table ztravel
draft table ztravel_d
etag master LocalLastChangedAt
lock master total etag LastChangedAt
authorization master ( instance )
{
  // CRUD Operations
  create { default function GetDefaultsForCreate; }
  update ( features : instance );
  delete ( features : instance );

  // Draft Actions
  draft determine action Prepare { validation validateDates; validation Booking ~ validateBookingFee; };
  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;

  // Field Controls
  field ( readonly )
   TravelID,
   CreatedBy,
   CreatedAt,
   LastChangedAt;

  field ( mandatory )
   CustomerID,
   BeginDate,
   EndDate;

  field ( mandatory : create, readonly : update )
   AgencyID;

  field ( features : instance )
   BookingFee;

  // Actions
  action ( features : instance ) acceptTravel result [1] $self;
  action ( features : instance ) rejectTravel parameter Z_D_RejectReasonP result [1] $self;
  action ( features : instance ) deductDiscount deep parameter Z_D_DiscountP result [1] $self;
  factory action ( features : instance ) copyTravel [1];
  action ( features : instance ) selectCustomer parameter Z_D_SelectCustomerP { default function GetDefaultsForSelectCustomer; }

  // Determinations
  determination calculateTotalPrice on modify { field BookingFee, field TotalPrice; }
  determination setInitialStatus on save { create; }

  // Validations
  validation validateCustomer on save { create; update; field CustomerID; }
  validation validateDates on save { create; update; field BeginDate, field EndDate; }

  // Determine Actions
  determine action validateDates
  {
    validation validateBeginDate;
    validation validateEndDate;
  }
  determine action validateBookings
  {
    validation Booking ~ validateFlightPrice;
  }
  determine action recalculateTotals
  {
    determination ( always ) calculateTotalPrice;
  }

  // Functions
  function getTravelDays result [1] Z_D_TravelDaysR;

  // Business Events
  event travel_accepted parameter Z_D_TravelAcceptedP;
  event travel_rejected;

  // Side Effects
  side effects
  {
    field BeginDate affects field TravelDays, field EndDate;
    field EndDate affects field TravelDays;
    field CustomerID affects entity _Customer;
    action acceptTravel affects field OverallStatus, field StatusCriticality;
    action rejectTravel affects field OverallStatus, field StatusCriticality, permissions ( action acceptTravel );
    action deductDiscount affects $self;
    determine action validateDates executed on field BeginDate, field EndDate affects messages;
    $self affects permissions ( update _Booking );
    determine action recalculateTotals executed on entity _Booking affects field TotalPrice, field BookingFee;
  }

  // Associations
  association _Booking { create ( features : instance ) { default function GetDefaultsForBooking external 'GetDefaultsForCreateByAssociation'; }; with draft; };
  association _Customer { with draft; };

  mapping for ztravel corresponding
  {
    TravelID = travel_id;
    AgencyID = agency_id;
    CustomerID = customer_id;
    BeginDate = begin_date;
    EndDate = end_date;
    BookingFee = booking_fee;
    TotalPrice = total_price;
    CurrencyCode = currency_code;
    Description = description;
    OverallStatus = overall_status;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LocalLastChangedBy = local_last_changed_by;
    LocalLastChangedAt = local_last_changed_at;
    LastChangedAt = last_changed_at;
  }
}

define behavior for ZR_BOOKING alias Booking
implementation in class ZBP_R_BOOKING unique
persistent table zbooking
draft table zbooking_d
etag master LocalLastChangedAt
lock dependent by _Travel
authorization dependent by _Travel
late numbering
{
  // CRUD Operations
  update ( features : instance );
  delete ( features : instance );

  // Field Controls
  field ( readonly )
   TravelID,
   BookingID;

  field ( mandatory )
   BookingDate,
   CustomerID,
   FlightPrice;

  field ( features : instance )
   FlightPrice;

  // Actions
  action ( features : instance ) acceptBooking result [1] $self;

  // Determinations
  determination calculateBookingFee on modify { field FlightPrice; }

  // Validations
  validation validateFlightPrice on save { create; update; field FlightPrice; }
  validation validateBookingFee on save { create; update; field BookingFee; }

  // Side Effects for child entity
  side effects
  {
    field FlightPrice affects field _Travel.TotalPrice;
    field FlightPrice affects field BookingFee;
  }

  mapping for zbooking corresponding
  {
    TravelID = travel_id;
    BookingID = booking_id;
    BookingDate = booking_date;
    CustomerID = customer_id;
    FlightPrice = flight_price;
    BookingFee = booking_fee;
    CurrencyCode = currency_code;
  }

  association _Travel { with draft; };
}
```

## Key Pattern Explanations

### 1. strict ( 2 ) Mode

```abap
strict ( 2 );
```

Enables the strictest validation mode, enforcing all RAP best practices.

### 2. features : instance

```abap
update ( features : instance );
delete ( features : instance );
field ( features : instance ) BookingFee;
action ( features : instance ) acceptTravel result [1] $self;
```

Enables dynamic control based on instance state. The behavior implementation class must provide methods to determine if operations/fields/actions are enabled.

### 3. default function for Create

```abap
create { default function GetDefaultsForCreate; }
```

Calls a function to set default values when creating new instances.

### 4. default function for Action

```abap
action ( features : instance ) selectCustomer parameter Z_D_SelectCustomerP {
  default function GetDefaultsForSelectCustomer;
}
```

Sets default values for action parameters.

### 5. default function for CBA (Create By Association)

```abap
association _Booking {
  create ( features : instance ) {
    default function GetDefaultsForBooking external 'GetDefaultsForCreateByAssociation';
  };
  with draft;
};
```

The `external` keyword specifies the actual function name in the implementation class.

### 6. deep parameter

```abap
action ( features : instance ) deductDiscount deep parameter Z_D_DiscountP result [1] $self;
```

Allows complex nested parameter structures.

### 7. result [1] $self

```abap
action ( features : instance ) acceptTravel result [1] $self;
```

Returns the modified entity after the action executes.

### 8. Child Entity Validation References

```abap
draft determine action Prepare {
  validation validateDates;
  validation Booking ~ validateBookingFee;
};

determine action validateBookings
{
  validation Booking ~ validateFlightPrice;
}
```

The `~` operator references validations from child entities (e.g., `Booking ~ validateFlightPrice`).

### 9. determination ( always )

```abap
determine action recalculateTotals
{
  determination ( always ) calculateTotalPrice;
}
```

Forces the determination to always execute, even if fields haven't changed.

### 10. mapping corresponding

```abap
mapping for ztravel corresponding
{
  TravelID = travel_id;
  AgencyID = agency_id;
  ...
}
```

The `corresponding` keyword simplifies mapping when most field names match between CDS and database table.

## Usage with MCP Tool

```python
from mcp_sap_rap_analyzer import generate_behavior_definition

# Load context from JSON file
import json
with open('behavior_context.json', 'r') as f:
    context = json.load(f)

# Generate behavior definition
result = generate_behavior_definition(
    cds_view={"view_name": "ZR_TRAVEL"},
    scenario="managed",
    include_validations=True,
    include_determinations=True,
    include_actions=True,
    requirements=context
)

print(result['code'])
```

## References

- **Fiori Feature Showcase**: `/DMO/FSA_R_RootTP.bdef`
- **SAP RAP100**: Travel-Booking scenario
- **SAP RAP110**: Advanced patterns
- **Template**: `templates/behavior/behavior_definition.bdef.j2`

---

**Document Created**: 2025-10-20  
**Author**: Kiro AI Assistant
