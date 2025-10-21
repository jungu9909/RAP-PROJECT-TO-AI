# Side Effects Quick Reference Guide

## Overview

Quick reference for all supported side effects patterns in `behavior_definition.bdef.j2`.

## Pattern Syntax Reference

### Field-Based Side Effects

| Pattern             | Syntax                                                   | Use Case                     |
| ------------------- | -------------------------------------------------------- | ---------------------------- |
| Field → Field       | `field Source affects field Target1, field Target2;`     | Recalculate dependent fields |
| Field → Entity      | `field Source affects entity _Entity1, entity _Entity2;` | Refresh related entities     |
| Field → Permissions | `field Source affects permissions ( type target );`      | Re-evaluate authorization    |

### Action-Based Side Effects

| Pattern              | Syntax                                                                   | Use Case                      |
| -------------------- | ------------------------------------------------------------------------ | ----------------------------- |
| Action → Field       | `action Name affects field Field1, field Field2;`                        | Update fields after action    |
| Action → Entity      | `action Name affects entity _Entity1, entity _Entity2;`                  | Refresh entities after action |
| Action → $self       | `action Name affects $self;`                                             | Reload entire entity          |
| Action → Permissions | `action Name affects permissions ( type target );`                       | Update authorization          |
| Action → Combined    | `action Name affects field F1, entity _E1, permissions ( type target );` | Multiple effects              |

### Determine Action Side Effects

| Pattern              | Syntax                                                                       | Use Case                |
| -------------------- | ---------------------------------------------------------------------------- | ----------------------- |
| Determine → Messages | `determine action Name executed on field F1, field F2 affects messages;`     | Validation feedback     |
| Determine → Field    | `determine action Name executed on entity _Child affects field ParentField;` | Child to parent updates |

### Entity State Side Effects

| Pattern             | Syntax                                            | Use Case                    |
| ------------------- | ------------------------------------------------- | --------------------------- |
| $self → Field       | `$self affects field Field1, field Field2;`       | Update calculated fields    |
| $self → Entity      | `$self affects entity _Entity1, entity _Entity2;` | Cascade to related entities |
| $self → Permissions | `$self affects permissions ( type target );`      | Dynamic authorization       |

### Child Entity Side Effects

| Pattern               | Syntax                                                  | Use Case                 |
| --------------------- | ------------------------------------------------------- | ------------------------ |
| Child Field → Parent  | `field ChildField affects field _Parent.ParentField;`   | Aggregate to parent      |
| Child Action → Parent | `action ChildAction affects field _Parent.ParentField;` | Update parent from child |

## Context Data Templates

### Basic Field Affects Field

```json
{
  "type": "field_affects_field",
  "source_field": "Price",
  "target_fields": ["Total", "Tax"]
}
```

### Action with Combined Effects

```json
{
  "type": "action_affects_field",
  "action": "calculate",
  "target_fields": ["Total"],
  "affects_entity": true,
  "target_entities": ["_LineItems"],
  "affects_permissions": true,
  "permissions_type": "action",
  "permissions_target": "submit"
}
```

### Determine Action

```json
{
  "type": "determine_action_affects_messages",
  "action": "validateDate",
  "fields": ["BeginDate", "EndDate"]
}
```

### Multiple Permissions

```json
{
  "type": "self_affects_permissions",
  "permissions_type": "action",
  "permissions_target": "approve",
  "additional_permissions": [
    { "type": "action", "target": "reject" },
    { "type": "delete", "target": "$self" }
  ]
}
```

### Child to Parent

```json
{
  "type": "field_affects_parent_field",
  "source_field": "Amount",
  "target_field": "TotalAmount",
  "additional_parent_fields": ["UpdatedAt"]
}
```

## Common Scenarios

### Scenario 1: Price Calculation

```json
{
  "side_effects": [
    {
      "type": "field_affects_field",
      "source_field": "Quantity",
      "target_fields": ["Total", "Tax"]
    },
    {
      "type": "field_affects_field",
      "source_field": "UnitPrice",
      "target_fields": ["Total", "Tax"]
    }
  ]
}
```

**Generated**:

```abap
side effects {
  field Quantity affects field Total, field Tax;
  field UnitPrice affects field Total, field Tax;
}
```

### Scenario 2: Approval Workflow

```json
{
  "side_effects": [
    {
      "type": "action_affects_field",
      "action": "submit",
      "target_fields": ["Status", "SubmittedAt"],
      "affects_permissions": true,
      "permissions_type": "action",
      "permissions_target": "approve"
    },
    {
      "type": "action_affects_field",
      "action": "approve",
      "target_fields": ["Status", "ApprovedAt"],
      "affects_permissions": true,
      "permissions_type": "update",
      "permissions_target": "$self"
    }
  ]
}
```

**Generated**:

```abap
side effects {
  action submit affects field Status, field SubmittedAt, permissions ( action approve );
  action approve affects field Status, field ApprovedAt, permissions ( update $self );
}
```

### Scenario 3: Parent-Child Aggregation

```json
{
  "child_behaviors": [
    {
      "side_effects": [
        {
          "type": "field_affects_parent_field",
          "source_field": "LineTotal",
          "target_field": "GrandTotal"
        },
        {
          "type": "action_affects_parent_field",
          "action": "deleteItem",
          "target_field": "GrandTotal",
          "additional_parent_fields": ["ItemCount"]
        }
      ]
    }
  ]
}
```

**Generated**:

```abap
side effects {
  field LineTotal affects field _Parent.GrandTotal;
  action deleteItem affects field _Parent.GrandTotal, field _Parent.ItemCount;
}
```

### Scenario 4: Validation with Messages

```json
{
  "side_effects": [
    {
      "type": "determine_action_affects_messages",
      "action": "validateDates",
      "fields": ["BeginDate", "EndDate"]
    },
    {
      "type": "determine_action_affects_messages",
      "action": "validateAmount",
      "fields": ["Amount", "Currency"]
    }
  ]
}
```

**Generated**:

```abap
side effects {
  determine action validateDates executed on field BeginDate, field EndDate affects messages;
  determine action validateAmount executed on field Amount, field Currency affects messages;
}
```

## Permission Types

| Type     | Description       | Example                          |
| -------- | ----------------- | -------------------------------- |
| `action` | Action permission | `permissions ( action approve )` |
| `update` | Update permission | `permissions ( update $self )`   |
| `delete` | Delete permission | `permissions ( delete $self )`   |
| `create` | Create permission | `permissions ( create _Child )`  |

## Best Practices

### ✅ DO

- Use field affects field for calculated fields
- Use action affects $self for complex state changes
- Use determine action affects messages for validations
- Combine effects to reduce redundancy
- Use child to parent for aggregations

### ❌ DON'T

- Don't create circular dependencies
- Don't overuse side effects (performance impact)
- Don't use side effects for simple field mappings
- Don't forget to test permission side effects

## Performance Considerations

Each side effect triggers a backend call. Minimize by:

1. Combining multiple targets in one statement
2. Using $self for complete refresh instead of multiple fields
3. Only defining necessary side effects
4. Testing with realistic data volumes

## Debugging Tips

1. **Check syntax**: Ensure commas and semicolons are correct
2. **Verify field names**: Must match CDS view field names exactly
3. **Test permissions**: Use different user roles to verify
4. **Monitor messages**: Check validation messages appear correctly
5. **Trace calls**: Use SAP Gateway logs to see side effect triggers

## Examples Repository

See `examples/side_effects_comprehensive_example.md` for complete examples of all patterns.

## Testing

See `tests/test_side_effects_enhanced.py` for test cases covering all patterns.

---

**Quick Reference Version**: 1.0  
**Last Updated**: 2025-10-20  
**Template**: `templates/behavior/behavior_definition.bdef.j2`
