# Fiori Feature Showcase Pattern Checklist

Quick reference for verifying template support against SAP Fiori Feature Showcase patterns.

## Pattern Checklist

### Root View Patterns (`/DMO/FSA_R_RootTP`)

- [x] `@ObjectModel.semanticKey` - Semantic key definition
- [x] `cast ( field as Type preserving type )` - Type casting with preservation
- [x] `@Consumption.valueHelpDefinition` with `additionalBinding` - Dependent filters
- [x] `usage: #FILTER` - Filter binding for value helps
- [x] `usage: #RESULT` - Result binding for collective value helps
- [x] `useForValidation: true` - Value help validation
- [x] `qualifier` - Multiple value helps per field
- [x] `@Semantics.timeZone` - Timezone semantics
- [x] `@Semantics.timeZoneReference` - Timezone reference
- [x] `composition [0..*]` - Child entity compositions
- [x] `association [0..1]` - Lookup associations

### Consumption View Patterns (`/DMO/FSA_C_RootTP`)

- [x] `provider contract transactional_query` - Provider contract
- [x] `@Search.searchable: true` - Entity-level search
- [x] `@Search: { defaultSearchElement: true }` - Field-level search
- [x] `@Search: { fuzzinessThreshold: 0.9 }` - Search fuzziness
- [x] `@ObjectModel.semanticKey` - Semantic key in projection
- [x] `@Semantics.largeObject` - Stream/attachment support
- [x] `acceptableMimeTypes` - MIME type restrictions
- [x] `cacheControl.maxAge` - Cache control
- [x] `contentDispositionPreference` - Download behavior
- [x] `fileName` - File name field reference
- [x] `mimeType` - MIME type field reference
- [x] `redirected to composition child` - Association redirection

### Behavior Definition Patterns (`/DMO/FSA_R_RootTP.bdef`)

#### Basic Structure

- [x] `managed implementation in class` - Managed scenario
- [x] `strict ( 2 )` - Strict mode level 2
- [x] `with draft` - Draft support
- [x] `lock master` - Lock master definition
- [x] `total etag` - Total ETag field
- [x] `authorization master ( instance )` - Instance-based authorization
- [x] `etag master` - ETag master field

#### CRUD Operations

- [x] `create { default function ... }` - Default function for create
- [x] `update (features : instance)` - Dynamic update control
- [x] `delete (features : instance)` - Dynamic delete control

#### Field Controls

- [x] `field ( readonly, numbering : managed )` - Managed numbering
- [x] `field ( mandatory )` - Mandatory fields
- [x] `field ( mandatory : create, readonly : update )` - Conditional controls
- [x] `field ( features : instance )` - Dynamic field control
- [x] `field ( readonly )` - Static readonly

#### Draft Actions

- [x] `draft determine action Prepare` - Draft prepare action
- [x] `draft action Edit` - Draft edit
- [x] `draft action Activate optimized` - Draft activate
- [x] `draft action Discard` - Draft discard
- [x] `draft action Resume` - Draft resume

#### Actions

- [x] `internal action` - Internal action
- [x] `action` - Standard action
- [x] `action (features : instance)` - Dynamic action control
- [x] `factory action` - Factory action
- [x] `factory action (features : instance)` - Dynamic factory action
- [x] `deep parameter` - Deep parameter structure
- [x] `result [1] $self` - Result returning self
- [x] `{ default function ... }` - Default function for action

#### Determinations & Validations

- [x] `determination ... on save` - Save-time determination
- [x] `determination ... on modify` - Modify-time determination
- [x] `validation ... on save` - Save-time validation
- [x] `determine action` - Determine action
- [x] `{ validation ... }` - Validation in determine action
- [x] `{ determination ( always ) ... }` - Always-execute determination

#### Associations

- [x] `association _Child { create }` - Create by association
- [x] `{ default function ... external '...' }` - External default function
- [x] `with draft` - Draft support in association

#### Side Effects

- [x] `field ... affects field ...` - Field to field
- [x] `field ... affects entity ...` - Field to entity
- [x] `action ... affects field ...` - Action to field
- [x] `action ... affects permissions` - Action to permissions
- [x] `action ... affects $self` - Action to self
- [x] `determine action ... affects messages` - Determine action to messages
- [x] `$self affects permissions` - Self to permissions
- [x] `determine action ... executed on entity ... affects field` - Cross-entity side effect

#### Field Mapping

- [x] `mapping for ... corresponding` - Field mapping block

### Child Behavior Patterns

- [x] `lock dependent by _Parent` - Lock dependency
- [x] `authorization dependent by _Parent` - Authorization dependency
- [x] `field ( features : instance )` - Dynamic field control in child
- [x] `association _Parent { with draft; }` - Parent association with draft

## Template Files Reference

| Pattern Category    | Template File                                    |
| ------------------- | ------------------------------------------------ |
| Root View           | `templates/cds/root_view.cds.j2`                 |
| Interface View      | `templates/cds/interface_view.cds.j2`            |
| Consumption View    | `templates/cds/consumption_view.cds.j2`          |
| Behavior Definition | `templates/behavior/behavior_definition.bdef.j2` |
| Projection Behavior | `templates/behavior/projection_behavior.bdef.j2` |

## Context Data Requirements

### For Root View with All Patterns

```json
{
  "entity": {
    "view_name": "ZR_ENTITY",
    "semantic_key": ["Field1"],
    "fields": [
      {
        "source_name": "field1",
        "cds_name": "Field1",
        "cast_type": "CustomType",
        "value_help": {
          "entity": "ZI_VH",
          "element": "ID",
          "label": "Label",
          "qualifier": "VH1",
          "use_for_validation": true,
          "additional_binding": [
            {
              "element": "Country",
              "local_element": "Country",
              "usage": "FILTER"
            }
          ]
        },
        "semantics": "timeZone",
        "time_zone_reference": "IANATimezone"
      }
    ],
    "compositions": [
      {
        "alias": "_Child",
        "target_entity": "ZR_CHILD",
        "cardinality": "0..*"
      }
    ]
  }
}
```

### For Consumption View with Search

```json
{
  "entity": {
    "view_name": "ZC_ENTITY",
    "searchable": true,
    "semantic_key": ["Field1"],
    "fields": [
      {
        "cds_name": "Field1",
        "search": {
          "default_element": true,
          "fuzziness_threshold": 0.9
        },
        "large_object": {
          "mime_type_field": "MimeType",
          "file_name_field": "FileName",
          "acceptable_mime_types": ["image/*", "application/*"],
          "cache_control_max_age": "MEDIUM",
          "content_disposition_preference": "ATTACHMENT"
        }
      }
    ],
    "associations": [
      {
        "alias": "_Child",
        "redirected_to": "composition child ZC_CHILD"
      }
    ]
  }
}
```

### For Behavior with All Patterns

```json
{
  "behavior": {
    "entity_name": "ZR_ENTITY",
    "strict_mode": 2,
    "with_draft": true,
    "create_enabled": true,
    "default_function_create": "GetDefaultsForCreate",
    "update_features": "instance",
    "delete_features": "instance",
    "features_fields": ["Field1"],
    "draft_determine_action": {
      "name": "Prepare",
      "validations": ["validateField1"]
    },
    "actions": [
      {
        "name": "customAction",
        "type": "factory",
        "features": "instance",
        "deep_parameter": true,
        "parameter": "Z_PARAM",
        "result": "self",
        "result_cardinality": 1,
        "default_function": "GetDefaults"
      }
    ],
    "determine_actions": [
      {
        "name": "validateDate",
        "validations": ["validateValidTo"]
      }
    ],
    "side_effects": [
      {
        "type": "field_affects_field",
        "source_field": "Field1",
        "target_fields": ["Field2", "Field3"]
      },
      {
        "type": "determine_action_affects_messages",
        "action_name": "validateDate",
        "executed_on_field": "ValidTo"
      }
    ],
    "associations": [
      {
        "alias": "_Child",
        "create": true,
        "default_function": "GetDefaultsForChild",
        "default_function_external": "GetDefaultsForCreateByAssociation"
      }
    ]
  }
}
```

## Verification Commands

```bash
# Test root view generation
python -m pytest tests/test_cds_advanced_patterns.py -k "test_root_view"

# Test consumption view generation
python -m pytest tests/test_cds_advanced_patterns.py -k "test_consumption_view"

# Test behavior definition generation
python -m pytest tests/test_behavior_advanced_patterns.py -k "test_behavior"

# Test side effects generation
python -m pytest tests/test_side_effects_integration.py

# Run all pattern tests
python -m pytest tests/test_cds_advanced_patterns.py tests/test_behavior_advanced_patterns.py tests/test_side_effects_integration.py
```

## Pattern Coverage Summary

- **Root View Patterns**: 11/11 ✅
- **Consumption View Patterns**: 12/12 ✅
- **Behavior Definition Patterns**: 40/40 ✅
- **Child Behavior Patterns**: 4/4 ✅

**Total Coverage**: 67/67 patterns (100%) ✅

---

**Last Updated**: 2025-10-20  
**Status**: All patterns verified and supported
