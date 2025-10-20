# Comprehensive Side Effects Patterns Example

## Overview

This document demonstrates all supported side effects patterns in the enhanced `behavior_definition.bdef.j2` template, based on SAP Fiori Feature Showcase patterns.

## Pattern Categories

### 1. Field Affects Field

**Use Case**: When a field changes, automatically refresh other fields

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "field_affects_field",
        "source_field": "IntegerValue",
        "target_fields": ["ProgressIntegerValue", "RadialIntegerValue"]
      },
      {
        "type": "field_affects_field",
        "source_field": "SAPTimezone",
        "target_fields": ["IANATimestamp", "IANATimezone"]
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  field IntegerValue affects field ProgressIntegerValue, field RadialIntegerValue;
  field SAPTimezone affects field IANATimestamp, field IANATimezone;
}
```

---

### 2. Field Affects Entity

**Use Case**: When a field changes, refresh associated entities

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "field_affects_entity",
        "source_field": "NavigationID",
        "target_entity": "_Navigation"
      },
      {
        "type": "field_affects_entity",
        "source_field": "Country",
        "target_entity": "_Region",
        "target_entities": ["_Region", "_City"]
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  field NavigationID affects entity _Navigation;
  field Country affects entity _Region, entity _City;
}
```

---

### 3. Field Affects Permissions

**Use Case**: When a field changes, re-evaluate permissions

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "field_affects_permissions",
        "source_field": "Status",
        "permissions_type": "update",
        "permissions_target": "_Child"
      },
      {
        "type": "field_affects_permissions",
        "source_field": "ApprovalStatus",
        "permissions_type": "action",
        "permissions_target": "approve",
        "additional_permissions": [{ "type": "action", "target": "reject" }]
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  field Status affects permissions ( update _Child );
  field ApprovalStatus affects permissions ( action approve ), permissions ( action reject );
}
```

---

### 4. Action Affects Field

**Use Case**: When an action is executed, refresh specific fields

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "action_affects_field",
        "action": "changeCriticality",
        "target_fields": ["CriticalityCode"]
      },
      {
        "type": "action_affects_field",
        "action": "resetTimesChildCreated",
        "target_fields": ["TimesChildCreated"],
        "affects_permissions": true,
        "permissions_type": "action",
        "permissions_target": "resetTimesChildCreated"
      },
      {
        "type": "action_affects_field",
        "action": "createChildFromRoot",
        "target_fields": ["TimesChildCreated"],
        "affects_entity": true,
        "target_entities": ["_Child"]
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  action changeCriticality affects field CriticalityCode;
  action resetTimesChildCreated affects field TimesChildCreated, permissions ( action resetTimesChildCreated );
  action createChildFromRoot affects field TimesChildCreated, entity _Child;
}
```

---

### 5. Action Affects Entity

**Use Case**: When an action is executed, refresh associated entities

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "action_affects_entity",
        "action": "refreshChildren",
        "target_entities": ["_Child", "_Grandchild"]
      },
      {
        "type": "action_affects_entity",
        "action": "updateRelated",
        "target_entities": ["_Related"],
        "affects_field": true,
        "target_fields": ["UpdatedAt"],
        "affects_permissions": true,
        "permissions_type": "action",
        "permissions_target": "updateRelated"
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  action refreshChildren affects entity _Child, entity _Grandchild;
  action updateRelated affects entity _Related, field UpdatedAt, permissions ( action updateRelated );
}
```

---

### 6. Action Affects $self

**Use Case**: When an action is executed, refresh the entire entity

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "action_affects_self",
        "action": "overwriteTimezone"
      },
      {
        "type": "action_affects_self",
        "action": "recalculate",
        "affects_field": true,
        "target_fields": ["CalculatedTotal"],
        "affects_permissions": true,
        "permissions_type": "action",
        "permissions_target": "recalculate"
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  action overwriteTimezone affects $self;
  action recalculate affects $self, field CalculatedTotal, permissions ( action recalculate );
}
```

---

### 7. Action Affects Permissions

**Use Case**: When an action is executed, re-evaluate permissions only

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "action_affects_permissions",
        "action": "submit",
        "permissions_type": "action",
        "permissions_target": "approve"
      },
      {
        "type": "action_affects_permissions",
        "action": "changeStatus",
        "permissions_type": "update",
        "permissions_target": "$self",
        "additional_permissions": [
          { "type": "action", "target": "submit" },
          { "type": "action", "target": "cancel" }
        ]
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  action submit affects permissions ( action approve );
  action changeStatus affects permissions ( update $self ), permissions ( action submit ), permissions ( action cancel );
}
```

---

### 8. Determine Action Affects Messages

**Use Case**: When a determine action is executed, refresh validation messages

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "determine_action_affects_messages",
        "action": "validateDate",
        "fields": ["ValidTo"]
      },
      {
        "type": "determine_action_affects_messages",
        "action": "checkDates",
        "fields": ["BeginDate", "EndDate"]
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  determine action validateDate executed on field ValidTo affects messages;
  determine action checkDates executed on field BeginDate, field EndDate affects messages;
}
```

---

### 9. Determine Action Affects Field

**Use Case**: When a determine action is executed on a child entity, refresh parent fields

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "determine_action_affects_field",
        "action": "updateTimes",
        "source_entity": "_Child",
        "target_fields": ["TotalPieces"]
      },
      {
        "type": "determine_action_affects_field",
        "action": "recalculateTotals",
        "source_entity": "_LineItem",
        "target_fields": ["TotalAmount", "TotalQuantity"],
        "affects_entity": true,
        "target_entities": ["_Summary"]
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  determine action updateTimes executed on entity _Child affects field TotalPieces;
  determine action recalculateTotals executed on entity _LineItem affects field TotalAmount, field TotalQuantity, entity _Summary;
}
```

---

### 10. $self Affects Permissions

**Use Case**: When entity state changes, re-evaluate permissions

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "self_affects_permissions",
        "permissions_type": "update",
        "permissions_target": "_Child"
      },
      {
        "type": "self_affects_permissions",
        "permissions_type": "action",
        "permissions_target": "approve",
        "additional_permissions": [
          { "type": "action", "target": "reject" },
          { "type": "delete", "target": "$self" }
        ]
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  $self affects permissions ( update _Child );
  $self affects permissions ( action approve ), permissions ( action reject ), permissions ( delete $self );
}
```

---

### 11. $self Affects Field

**Use Case**: When entity state changes, refresh specific fields

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "self_affects_field",
        "target_fields": ["Status", "UpdatedAt"]
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  $self affects field Status, field UpdatedAt;
}
```

---

### 12. $self Affects Entity

**Use Case**: When entity state changes, refresh associated entities

**Context Data**:

```json
{
  "behavior": {
    "side_effects": [
      {
        "type": "self_affects_entity",
        "target_entities": ["_Related", "_Dependent"]
      }
    ]
  }
}
```

**Generated Code**:

```abap
side effects
{
  $self affects entity _Related, entity _Dependent;
}
```

---

## Child Entity Side Effects

### 1. Field Affects Parent Field

**Use Case**: When a child field changes, refresh parent fields

**Context Data**:

```json
{
  "behavior": {
    "child_behaviors": [
      {
        "entity_name": "ZR_CHILD",
        "alias": "Child",
        "parent_association": "_Root",
        "side_effects": [
          {
            "type": "field_affects_parent_field",
            "source_field": "ChildPieces",
            "target_field": "TotalPieces"
          },
          {
            "type": "field_affects_parent_field",
            "source_field": "Amount",
            "target_field": "TotalAmount",
            "additional_parent_fields": ["UpdatedAt"]
          }
        ]
      }
    ]
  }
}
```

**Generated Code**:

```abap
define behavior for ZR_CHILD alias Child
{
  side effects
  {
    field ChildPieces affects field _Root.TotalPieces;
    field Amount affects field _Root.TotalAmount, field _Root.UpdatedAt;
  }
}
```

---

### 2. Action Affects Parent Field

**Use Case**: When a child action is executed, refresh parent fields

**Context Data**:

```json
{
  "behavior": {
    "child_behaviors": [
      {
        "entity_name": "ZR_CHILD",
        "alias": "Child",
        "parent_association": "_Root",
        "side_effects": [
          {
            "type": "action_affects_parent_field",
            "action": "updateQuantity",
            "target_field": "TotalQuantity",
            "additional_parent_fields": ["LastModified"]
          }
        ]
      }
    ]
  }
}
```

**Generated Code**:

```abap
define behavior for ZR_CHILD alias Child
{
  side effects
  {
    action updateQuantity affects field _Root.TotalQuantity, field _Root.LastModified;
  }
}
```

---

## Complete Example: Travel Booking Scenario

**Context Data**:

```json
{
  "behavior": {
    "entity_name": "ZR_TRAVEL",
    "alias": "Travel",
    "side_effects": [
      {
        "type": "field_affects_field",
        "source_field": "BeginDate",
        "target_fields": ["DaysToTravel", "EndDate"]
      },
      {
        "type": "field_affects_entity",
        "source_field": "CustomerID",
        "target_entity": "_Customer"
      },
      {
        "type": "action_affects_field",
        "action": "acceptTravel",
        "target_fields": ["Status", "AcceptedAt"],
        "affects_permissions": true,
        "permissions_type": "action",
        "permissions_target": "rejectTravel"
      },
      {
        "type": "action_affects_self",
        "action": "recalculateTotalPrice"
      },
      {
        "type": "determine_action_affects_messages",
        "action": "validateDates",
        "fields": ["BeginDate", "EndDate"]
      },
      {
        "type": "determine_action_affects_field",
        "action": "updateTotalPrice",
        "source_entity": "_Booking",
        "target_fields": ["TotalPrice"]
      },
      {
        "type": "self_affects_permissions",
        "permissions_type": "update",
        "permissions_target": "_Booking"
      }
    ],
    "child_behaviors": [
      {
        "entity_name": "ZR_BOOKING",
        "alias": "Booking",
        "parent_association": "_Travel",
        "side_effects": [
          {
            "type": "field_affects_parent_field",
            "source_field": "FlightPrice",
            "target_field": "TotalPrice"
          },
          {
            "type": "field_affects_field",
            "source_field": "CarrierID",
            "target_fields": ["ConnectionID", "FlightDate"]
          },
          {
            "type": "action_affects_parent_field",
            "action": "cancelBooking",
            "target_field": "TotalPrice",
            "additional_parent_fields": ["Status"]
          }
        ]
      }
    ]
  }
}
```

**Generated Code**:

```abap
define behavior for ZR_TRAVEL alias Travel
{
  // ... other definitions ...

  // Side Effects
  side effects
  {
    field BeginDate affects field DaysToTravel, field EndDate;
    field CustomerID affects entity _Customer;
    action acceptTravel affects field Status, field AcceptedAt, permissions ( action rejectTravel );
    action recalculateTotalPrice affects $self;
    determine action validateDates executed on field BeginDate, field EndDate affects messages;
    determine action updateTotalPrice executed on entity _Booking affects field TotalPrice;
    $self affects permissions ( update _Booking );
  }
}

define behavior for ZR_BOOKING alias Booking
{
  // ... other definitions ...

  // Side Effects for child entity
  side effects
  {
    field FlightPrice affects field _Travel.TotalPrice;
    field CarrierID affects field ConnectionID, field FlightDate;
    action cancelBooking affects field _Travel.TotalPrice, field _Travel.Status;
  }
}
```

---

## Pattern Summary

| Pattern Type                      | Use Case                                       | Affects                                      | Example                                                                 |
| --------------------------------- | ---------------------------------------------- | -------------------------------------------- | ----------------------------------------------------------------------- |
| field_affects_field               | Field change triggers field refresh            | Other fields                                 | `field Price affects field Total`                                       |
| field_affects_entity              | Field change triggers entity refresh           | Associated entities                          | `field CustomerID affects entity _Customer`                             |
| field_affects_permissions         | Field change triggers permission re-evaluation | Permissions                                  | `field Status affects permissions ( update _Child )`                    |
| action_affects_field              | Action triggers field refresh                  | Fields (+ optional entity/permissions)       | `action calculate affects field Total`                                  |
| action_affects_entity             | Action triggers entity refresh                 | Entities (+ optional field/permissions)      | `action refresh affects entity _Related`                                |
| action_affects_self               | Action triggers full entity refresh            | Entire entity (+ optional field/permissions) | `action update affects $self`                                           |
| action_affects_permissions        | Action triggers permission re-evaluation       | Permissions only                             | `action submit affects permissions ( action approve )`                  |
| determine_action_affects_messages | Determine action triggers message refresh      | Validation messages                          | `determine action validate executed on field Date affects messages`     |
| determine_action_affects_field    | Determine action on child affects parent       | Parent fields (+ optional entity)            | `determine action update executed on entity _Child affects field Total` |
| self_affects_permissions          | Entity state change affects permissions        | Permissions                                  | `$self affects permissions ( update _Child )`                           |
| self_affects_field                | Entity state change affects fields             | Fields                                       | `$self affects field Status`                                            |
| self_affects_entity               | Entity state change affects entities           | Associated entities                          | `$self affects entity _Related`                                         |

---

## Best Practices

1. **Minimize Side Effects**: Only define side effects that are truly necessary for UI consistency
2. **Combine Effects**: Use combined patterns (e.g., action affects field + permissions) to reduce redundancy
3. **Child to Parent**: Use child side effects to update parent aggregated fields
4. **Permissions**: Always refresh permissions when entity state changes affect authorization
5. **Messages**: Use determine action affects messages for field-level validations
6. **Performance**: Be aware that side effects trigger additional backend calls

---

## References

- **Fiori Feature Showcase**: `/DMO/FSA_R_RootTP.bdef`
- **SAP RAP Documentation**: Side Effects in Behavior Definitions
- **Template**: `templates/behavior/behavior_definition.bdef.j2`

---

**Document Created**: 2025-10-20  
**Author**: Kiro AI Assistant
