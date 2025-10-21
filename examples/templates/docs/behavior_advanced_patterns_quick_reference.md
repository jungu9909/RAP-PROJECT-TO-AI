# Behavior Definition Advanced Patterns - Quick Reference

## Overview

Quick reference for using advanced Fiori Feature Showcase patterns in behavior definitions.

## Pattern Checklist

### Basic Setup

- [ ] `strict ( 2 )` - Enable strictest validation
- [ ] `with draft` - Enable draft support
- [ ] `features : instance` - Dynamic control based on state

### Default Functions

- [ ] Create: `create { default function GetDefaultsForCreate; }`
- [ ] Action: `action X parameter Y { default function GetDefaults; }`
- [ ] CBA: `association _Child { create { default function GetDefaults external 'ExternalName'; } }`

### Actions

- [ ] Instance action: `action ( features : instance ) X result [1] $self;`
- [ ] Factory action: `factory action ( features : instance ) X [1];`
- [ ] Deep parameter: `action X deep parameter Y result [1] $self;`

### Determine Actions

- [ ] With validations: `determine action X { validation Y; }`
- [ ] With child validations: `determine action X { validation Child ~ Y; }`
- [ ] With always determination: `determine action X { determination ( always ) Y; }`

### Draft Actions

- [ ] Prepare with validations: `draft determine action Prepare { validation X; validation Child ~ Y; }`

### Mapping

- [ ] Corresponding: `mapping for table corresponding { Field = field; }`
- [ ] Corresponding only: `mapping for table corresponding`

## Context Data Templates

### Action with Default Function

```json
{
  "name": "selectCustomer",
  "features": "instance",
  "parameter": "Z_D_SelectCustomerP",
  "default_function": "GetDefaultsForSelectCustomer"
}
```

### Factory Action

```json
{
  "name": "copyTravel",
  "factory": true,
  "features": "instance",
  "result_cardinality": "1"
}
```

### Action with Deep Parameter and Result

```json
{
  "name": "deductDiscount",
  "features": "instance",
  "parameter": "Z_D_DiscountP",
  "deep_parameter": true,
  "result": "$self",
  "result_cardinality": "1"
}
```

### Association with CBA Default Function

```json
{
  "alias": "_Booking",
  "create": true,
  "features": "instance",
  "default_function": "GetDefaultsForBooking",
  "external_function": "GetDefaultsForCreateByAssociation"
}
```

### Determine Action with Child Validation

```json
{
  "name": "validateBookings",
  "validations": [
    { "name": "validateDates", "entity_prefix": null },
    { "name": "validateFlightPrice", "entity_prefix": "Booking" }
  ],
  "determinations": []
}
```

### Determine Action with Always Determination

```json
{
  "name": "recalculateTotals",
  "validations": [],
  "determinations": [{ "name": "calculateTotalPrice", "always": true }]
}
```

### Draft Prepare with Child Validations

```json
{
  "draft_determine_action_prepare": true,
  "prepare_validations": [
    { "name": "validateDates", "entity_prefix": null },
    { "name": "validateBookingFee", "entity_prefix": "Booking" }
  ]
}
```

## Common Patterns

### Pattern 1: Action with Parameter Defaults

```abap
action ( features : instance ) selectCustomer parameter Z_D_SelectCustomerP {
  default function GetDefaultsForSelectCustomer;
}
```

**Use Case**: Pre-fill action parameters based on current entity state

### Pattern 2: CBA with External Function

```abap
association _Booking {
  create ( features : instance ) {
    default function GetDefaultsForBooking external 'GetDefaultsForCreateByAssociation';
  };
  with draft;
};
```

**Use Case**: Set default values when creating child entities via association

### Pattern 3: Determine Action with Mixed Validations

```abap
determine action validateAll
{
  validation validateParentFields;
  validation Booking ~ validateBookingFields;
  validation BookingSupplement ~ validateSupplementFields;
}
```

**Use Case**: Trigger validations across parent and multiple child entities

### Pattern 4: Determine Action with Always Determination

```abap
determine action recalculateTotals
{
  determination ( always ) calculateTotalPrice;
  determination ( always ) calculateTaxes;
}
```

**Use Case**: Force recalculation even if trigger fields haven't changed

### Pattern 5: Draft Prepare with Comprehensive Validation

```abap
draft determine action Prepare {
  validation validateParent;
  validation Booking ~ validateBooking;
  validation BookingSupplement ~ validateSupplement;
};
```

**Use Case**: Validate entire entity hierarchy before draft activation

## Implementation Checklist

### For Parent Entity

1. Set `strict_mode: 2` for strictest validation
2. Add `create_default_function` if needed
3. Define actions with appropriate features control
4. Add determine actions for validation orchestration
5. Configure draft determine action Prepare
6. Set up associations with CBA default functions
7. Configure mapping with `corresponding` keyword

### For Child Entity

1. Set `lock dependent by _Parent`
2. Set `authorization dependent by _Parent`
3. Add validations that parent can reference
4. Configure side effects affecting parent fields
5. Set up association to parent with `with draft`

## Validation Reference Syntax

### Parent Validation

```abap
validation validateField;
```

### Child Validation from Parent

```abap
validation ChildAlias ~ validateField;
```

### Grandchild Validation from Parent

```abap
validation GrandchildAlias ~ validateField;
```

## Testing Your Implementation

### Verify Pattern Support

1. Check `strict ( 2 )` appears in output
2. Verify default functions have correct syntax
3. Confirm child validation references use `~` operator
4. Validate factory actions have cardinality
5. Check `corresponding` keyword in mapping

### Common Issues

- **Missing `~` operator**: Child validations show as `NonevalidateName`
- **Missing cardinality**: Factory actions missing `[1]`
- **Wrong external syntax**: Missing quotes around external function name
- **Incorrect corresponding**: Missing keyword or wrong placement

## Performance Tips

1. Use `features : instance` to disable operations when not applicable
2. Use `determination ( always )` sparingly - only when necessary
3. Group related validations in determine actions
4. Use `corresponding` mapping to reduce boilerplate
5. Leverage default functions to reduce manual data entry

## References

- Full Example: `examples/behavior_advanced_patterns_example.md`
- Template: `templates/behavior/behavior_definition.bdef.j2`
- Tests: `tests/test_behavior_advanced_patterns.py`
- Fiori Showcase: `templates/docs/fiori_feature_showcase_patterns.md`

---

**Last Updated**: 2025-10-20  
**Version**: 1.0
