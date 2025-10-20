# Fiori Feature Showcase Template Usage Example

## Overview

This example demonstrates how to use our templates to generate a complete SAP RAP application similar to the Fiori Feature Showcase `/DMO/FSA_R_RootTP`. It includes context JSON data and the generated code samples.

## Table of Contents

1. [Context Data Structure](#context-data-structure)
2. [Root View Generation](#root-view-generation)
3. [Consumption View Generation](#consumption-view-generation)
4. [Behavior Definition Generation](#behavior-definition-generation)
5. [Complete Example](#complete-example)

---

## Context Data Structure

### Root View Context

```json
{
  "entity": {
    "view_name": "Z_DEMO_R_ROOT",
    "description": "Demo Root View",
    "table_name": "zdemo_root_a",
    "vdm_type": "TRANSACTIONAL",
    "semantic_key": ["StringProperty"],
    "fields": [
      {
        "source_name": "id",
        "cds_name": "ID",
        "is_key": true,
        "data_type": "RAW",
        "length": 16,
        "description": "UUID Key"
      },
      {
        "source_name": "string_property",
        "cds_name": "StringProperty",
        "is_key": false,
        "data_type": "CHAR",
        "length": 40,
        "description": "String Property",
        "search": {
          "default_element": true,
          "fuzziness_threshold": 0.9
        }
      },
      {
        "source_name": "integer_value",
        "cds_name": "IntegerValue",
        "is_key": false,
        "data_type": "INT4",
        "description": "Integer Value"
      },
      {
        "source_name": "integer_value",
        "cds_name": "ProgressIntegerValue",
        "is_key": false,
        "data_type": "INT4",
        "description": "Progress Integer",
        "cast": {
          "type": "/DMO/FSA_BT_ProgressInteger",
          "preserve_type": true
        }
      },
      {
        "source_name": "contact_id",
        "cds_name": "ContactID",
        "is_key": false,
        "data_type": "CHAR",
        "length": 10,
        "description": "Contact ID",
        "value_help": {
          "entity": "/DMO/FSA_I_Contact",
          "element": "ID",
          "label": "Contacts",
          "use_for_validation": false,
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
        "is_key": false,
        "data_type": "CHAR",
        "length": 3,
        "description": "Country",
        "value_help": {
          "entity": "/DMO/FSA_D_CountryCVH",
          "element": "Country",
          "additional_binding": [
            {
              "element": "Region",
              "local_element": "Region",
              "usage": "RESULT"
            }
          ]
        }
      },
      {
        "source_name": "region",
        "cds_name": "Region",
        "is_key": false,
        "data_type": "CHAR",
        "length": 3,
        "description": "Region",
        "value_help": {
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
      },
      {
        "source_name": "time_zone",
        "cds_name": "SAPTimezone",
        "is_key": false,
        "data_type": "CHAR",
        "length": 6,
        "description": "SAP Timezone",
        "value_help": {
          "entity": "I_TimeZone",
          "element": "TimeZoneID"
        }
      },
      {
        "source_name": "time_zone",
        "cds_name": "IANATimezone",
        "is_key": false,
        "data_type": "CHAR",
        "length": 6,
        "description": "IANA Timezone",
        "semantics": "timeZone"
      },
      {
        "source_name": "timestamp",
        "cds_name": "Timestamp",
        "is_key": false,
        "data_type": "TIMESTAMPL",
        "description": "Timestamp"
      },
      {
        "source_name": "timestamp",
        "cds_name": "IANATimestamp",
        "is_key": false,
        "data_type": "TIMESTAMPL",
        "description": "IANA Timestamp",
        "semantics": "timeZoneReference",
        "timezone_reference": "IANATimezone"
      }
    ],
    "compositions": [
      {
        "alias": "_Child",
        "target_entity": "Z_DEMO_R_CHILD",
        "cardinality": "0..*"
      },
      {
        "alias": "_Chart",
        "target_entity": "Z_DEMO_R_CHART",
        "cardinality": "0..*"
      }
    ],
    "associations": [
      {
        "alias": "_Contact",
        "target_entity": "/DMO/FSA_I_Contact",
        "cardinality": "0..1",
        "source_field": "ContactID",
        "target_field": "ID"
      },
      {
        "alias": "_Country",
        "target_entity": "I_Country",
        "cardinality": "0..1",
        "source_field": "Country",
        "target_field": "Country"
      }
    ]
  }
}
```

### Behavior Definition Context

```json
{
  "behavior": {
    "entity_name": "Z_DEMO_R_ROOT",
    "alias": "Root",
    "scenario": "managed",
    "implementation_class": "ZBP_DEMO_R_ROOT",
    "strict_mode": 2,
    "with_draft": true,
    "persistent_table": "zdemo_root_a",
    "draft_table": "zdemo_root_d",
    "lock_master": true,
    "total_etag": "LastChangedAt",
    "etag_master": "LocalLastChangedAt",
    "authorization_master": "instance",
    "create_enabled": true,
    "create_default_function": "GetDefaultsForCreate",
    "update_enabled": true,
    "update_features": "instance",
    "delete_enabled": true,
    "delete_features": "instance",
    "field_controls": [
      {
        "fields": ["ID"],
        "readonly": true,
        "numbering": "managed"
      },
      {
        "fields": ["Email"],
        "mandatory": true
      },
      {
        "fields": ["StringProperty"],
        "mandatory_create": true,
        "readonly_update": true
      },
      {
        "fields": ["TimesChildCreated"],
        "features": "instance"
      },
      {
        "fields": ["IANATimestamp", "IANATimezone", "TotalPieces"],
        "readonly": true
      }
    ],
    "actions": [
      {
        "name": "increaseTimesChildCreated",
        "type": "instance"
      },
      {
        "name": "overwriteTimezone",
        "type": "instance",
        "features": "instance",
        "parameter": "/DMO/FSA_D_OverwriteTimezoneP",
        "deep_parameter": true
      },
      {
        "name": "copyInstance",
        "type": "factory",
        "features": "instance",
        "cardinality": "[1]"
      },
      {
        "name": "changeProgress",
        "type": "instance",
        "features": "instance",
        "parameter": "/DMO/FSA_D_ChangeProgressP",
        "result": "[1] $self"
      },
      {
        "name": "selectInstance",
        "type": "instance",
        "features": "instance",
        "parameter": "/DMO/FSA_D_SelectInstanceP",
        "default_function": "GetDefaultsForSelectInstance"
      },
      {
        "name": "calcTotalPieces",
        "type": "internal"
      }
    ],
    "determinations": [
      {
        "name": "generateOtherData",
        "trigger": "save",
        "operations": ["create"]
      },
      {
        "name": "setIntegerValue",
        "trigger": "modify",
        "fields": ["IntegerValue"]
      },
      {
        "name": "setTime",
        "trigger": "modify",
        "fields": ["SAPTimezone", "Timestamp"]
      }
    ],
    "validations": [
      {
        "name": "validateValidTo",
        "trigger": "save",
        "operations": ["create", "update"],
        "fields": ["ValidTo"]
      },
      {
        "name": "validateTimezone",
        "trigger": "save",
        "operations": ["create", "update"],
        "fields": ["SAPTimezone"]
      }
    ],
    "determine_actions": [
      {
        "name": "validateDate",
        "validations": ["validateValidTo"]
      },
      {
        "name": "validateChild",
        "validations": ["Child~validatePercentage"]
      }
    ],
    "draft_determine_action": {
      "name": "Prepare",
      "validations": ["validateTimezone", "Child~validatePercentage"]
    },
    "associations": [
      {
        "alias": "_Child",
        "create": true,
        "with_draft": true,
        "default_function": "GetDefaultsForChild",
        "external_function": "GetDefaultsForCreateByAssociation"
      },
      {
        "alias": "_Chart",
        "create": true,
        "with_draft": true
      }
    ],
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
      },
      {
        "type": "field_affects_entity",
        "source_field": "NavigationID",
        "target_entity": "_Navigation"
      },
      {
        "type": "action_affects_field",
        "action": "changeCriticality",
        "target_fields": ["CriticalityCode"]
      },
      {
        "type": "action_affects_permissions",
        "action": "resetTimesChildCreated",
        "target_fields": ["TimesChildCreated"],
        "permissions": ["action resetTimesChildCreated"]
      },
      {
        "type": "action_affects_self",
        "action": "overwriteTimezone"
      },
      {
        "type": "determine_action_affects_messages",
        "action": "validateDate",
        "executed_on_field": "ValidTo"
      },
      {
        "type": "self_affects_permissions",
        "permissions": ["update _Child"]
      },
      {
        "type": "cross_entity",
        "action": "updateTimes",
        "executed_on_entity": "_Child",
        "target_fields": ["TotalPieces"]
      }
    ],
    "field_mappings": [
      { "cds_field": "ContactID", "db_field": "contact_id" },
      { "cds_field": "CreatedAt", "db_field": "created_at" },
      { "cds_field": "CreatedBy", "db_field": "created_by" },
      { "cds_field": "StringProperty", "db_field": "string_property" },
      { "cds_field": "IntegerValue", "db_field": "integer_value" }
    ],
    "child_behaviors": [
      {
        "entity_name": "Z_DEMO_R_CHILD",
        "alias": "Child",
        "persistent_table": "zdemo_child_a",
        "draft_table": "zdemo_child_d",
        "lock_dependent_by": "_Root",
        "authorization_dependent_by": "_Root",
        "update_enabled": true,
        "update_features": "instance",
        "delete_enabled": true,
        "delete_features": "instance",
        "field_controls": [
          {
            "fields": ["ParentID"],
            "readonly": true
          },
          {
            "fields": ["ID"],
            "readonly": true,
            "numbering": "managed"
          }
        ],
        "side_effects": [
          {
            "type": "field_affects_parent",
            "source_field": "ChildPieces",
            "target_field": "_Root.TotalPieces"
          }
        ]
      }
    ]
  }
}
```

### Consumption View Context

```json
{
  "entity": {
    "view_name": "Z_DEMO_C_ROOT",
    "description": "Demo Consumption View",
    "interface_view": "Z_DEMO_R_ROOT",
    "provider_contract": "transactional_query",
    "searchable": true,
    "semantic_key": ["StringProperty"],
    "metadata_extensions": true,
    "fields": [
      {
        "cds_name": "ID",
        "is_key": true
      },
      {
        "cds_name": "StringProperty",
        "search": {
          "default_element": true,
          "fuzziness_threshold": 0.9
        }
      },
      {
        "cds_name": "FieldWithPrice",
        "search": {
          "default_element": true,
          "fuzziness_threshold": 0.7
        }
      },
      {
        "cds_name": "TypeRawstring",
        "large_object": {
          "acceptable_mimes": ["image/*", "application/*"],
          "cache_control_max_age": "MEDIUM",
          "content_disposition": "ATTACHMENT",
          "file_name_field": "TypeSstring",
          "mime_type_field": "StreamMimeType"
        }
      }
    ],
    "associations": [
      {
        "alias": "_Chart",
        "redirect_to": "Z_DEMO_C_CHART",
        "is_composition": true
      },
      {
        "alias": "_Child",
        "redirect_to": "Z_DEMO_C_CHILD",
        "is_composition": true
      },
      {
        "alias": "_Contact",
        "is_composition": false
      }
    ]
  }
}
```

---

## Root View Generation

### Template Usage

```python
from src.tools.template_manager import TemplateManager

# Initialize template manager
tm = TemplateManager(base_template_dir='templates')

# Load context data
context = load_json('context/root_view_context.json')

# Render template
output = tm.render_template('cds/root_view.cds.j2', context)

# Save output
with open('output/Z_DEMO_R_ROOT.ddls.asddls', 'w') as f:
    f.write(output)
```

### Generated Output

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Demo Root View'

// Search Term #SemanticKey
@ObjectModel.semanticKey: ['StringProperty']

define root view entity Z_DEMO_R_ROOT
  as select from zdemo_root_a
  composition [0..*] of Z_DEMO_R_CHILD as _Child
  composition [0..*] of Z_DEMO_R_CHART as _Chart
  association [0..1] to /DMO/FSA_I_Contact as _Contact
    on $projection.ContactID = _Contact.ID
  association [0..1] to I_Country as _Country
    on $projection.Country = _Country.Country
{
  key id as ID,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.9
      string_property as StringProperty,

      integer_value as IntegerValue,

      cast ( integer_value as /DMO/FSA_BT_ProgressInteger preserving type ) as ProgressIntegerValue,

      // Search Term #ValueHelps
      // Search Term #DependentFilter
      @Consumption.valueHelpDefinition: [{
        entity: { name: '/DMO/FSA_I_Contact', element: 'ID' },
        label: 'Contacts',
        additionalBinding: [{
          element: 'Country',
          localElement: 'Country',
          usage: #FILTER
        }]
      }]
      contact_id as ContactID,

      // Search Term #CollectiveValueHelp
      @Consumption.valueHelpDefinition: [{
        entity: { name: '/DMO/FSA_D_CountryCVH', element: 'Country' },
        additionalBinding: [{
          element: 'Region',
          localElement: 'Region'
        }]
      }]
      country as Country,

      // Search Term #useForValidationVH
      @EndUserText.label: 'Region (#useForValidationVH)'
      @Consumption.valueHelpDefinition: [{
        entity: { name: 'I_RegionVH', element: 'Region' },
        qualifier: 'RegionValueHelp',
        useForValidation: true,
        additionalBinding: [{
          element: 'Country',
          localElement: 'Country'
        }]
      }]
      region as Region,

      // Search Term #IANATimezone
      @Consumption.valueHelpDefinition: [{
        entity: { name: 'I_TimeZone', element: 'TimeZoneID' }
      }]
      time_zone as SAPTimezone,

      @Semantics.timeZone: true
      time_zone as IANATimezone,

      timestamp as Timestamp,

      @Semantics.timeZoneReference: 'IANATimezone'
      timestamp as IANATimestamp,

      /* Associations */
      _Child,
      _Chart,
      _Contact,
      _Country
}
```

---

## Consumption View Generation

### Template Usage

```python
# Render consumption view
context = load_json('context/consumption_view_context.json')
output = tm.render_template('cds/consumption_view.cds.j2', context)
```

### Generated Output

```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Demo Consumption View'
@Metadata.allowExtensions: true

@Search.searchable: true
@ObjectModel.semanticKey: ['StringProperty']

define root view entity Z_DEMO_C_ROOT
  provider contract transactional_query
  as projection on Z_DEMO_R_ROOT
{
  key ID,

      @Search: { defaultSearchElement: true, fuzzinessThreshold: 0.9 }
      StringProperty,

      @Search: { defaultSearchElement: true, fuzzinessThreshold: 0.7 }
      FieldWithPrice,

      @Semantics.largeObject: {
        acceptableMimeTypes: [ 'image/*', 'application/*' ],
        cacheControl.maxAge: #MEDIUM,
        contentDispositionPreference: #ATTACHMENT,
        fileName: 'TypeSstring',
        mimeType: 'StreamMimeType'
      }
      TypeRawstring,

      /* Associations */
      _Chart  : redirected to composition child Z_DEMO_C_CHART,
      _Child  : redirected to composition child Z_DEMO_C_CHILD,
      _Contact
}
```

---

## Behavior Definition Generation

### Template Usage

```python
# Render behavior definition
context = load_json('context/behavior_context.json')
output = tm.render_template('behavior/behavior_definition.bdef.j2', context)
```

### Generated Output

```bdef
managed implementation in class ZBP_DEMO_R_ROOT unique;
strict ( 2 );
with draft;

define behavior for Z_DEMO_R_ROOT alias Root
persistent table zdemo_root_a
draft table zdemo_root_d
lock master
total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  // Search Term #DefaultFunctionForCreate
  create { default function GetDefaultsForCreate; }
  update (features : instance);
  delete (features : instance);

  draft determine action Prepare {
    validation validateTimezone;
    validation Child ~ validatePercentage;
  }
  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;

  field ( readonly, numbering : managed ) ID;
  field ( mandatory ) Email;
  field ( mandatory : create, readonly : update ) StringProperty;
  field ( features : instance ) TimesChildCreated;
  field ( readonly ) IANATimestamp, IANATimezone, TotalPieces;

  internal action calcTotalPieces;

  action increaseTimesChildCreated;
  action ( features : instance ) overwriteTimezone deep parameter /DMO/FSA_D_OverwriteTimezoneP;
  factory action (features : instance) copyInstance [1];
  action ( features : instance ) changeProgress parameter /DMO/FSA_D_ChangeProgressP result [1] $self;
  action ( features : instance ) selectInstance parameter /DMO/FSA_D_SelectInstanceP {
    default function GetDefaultsForSelectInstance;
  }

  determination generateOtherData on save { create; }
  determination setIntegerValue on modify { field IntegerValue; }
  determination setTime on modify { field SAPTimezone, Timestamp; }

  validation validateValidTo on save { create; update; field ValidTo; }
  validation validateTimezone on save { create; update; field SAPTimezone; }

  determine action validateDate { validation validateValidTo; }
  determine action validateChild { validation Child ~ validatePercentage; }

  // Search Term #DefaultFunctionForCBA
  association _Child {
    create {
      default function GetDefaultsForChild external 'GetDefaultsForCreateByAssociation';
    }
    with draft;
  }
  association _Chart { create; with draft; }

  side effects {
    field IntegerValue affects field ProgressIntegerValue, field RadialIntegerValue;
    field SAPTimezone affects field IANATimestamp, field IANATimezone;
    field Timestamp affects field IANATimestamp;
    field NavigationID affects entity _Navigation;
    action changeCriticality affects field CriticalityCode;
    action resetTimesChildCreated affects field TimesChildCreated, permissions ( action resetTimesChildCreated );
    action overwriteTimezone affects $self;
    determine action validateDate executed on field ValidTo affects messages;
    $self affects permissions ( update _Child );
  }

  mapping for zdemo_root_a corresponding {
    ContactID = contact_id;
    CreatedAt = created_at;
    CreatedBy = created_by;
    StringProperty = string_property;
    IntegerValue = integer_value;
  }
}

define behavior for Z_DEMO_R_CHILD alias Child
persistent table zdemo_child_a
draft table zdemo_child_d
lock dependent by _Root
authorization dependent by _Root
{
  update (features : instance);
  delete (features : instance);

  field ( readonly ) ParentID;
  field ( readonly, numbering : managed ) ID;

  side effects {
    field ChildPieces affects field _Root.TotalPieces;
  }

  association _Root { with draft; }
}
```

---

## Complete Example

### Step-by-Step Generation

```python
from src.tools.template_manager import TemplateManager
import json

def generate_complete_rap_app():
    """Generate complete RAP application from Fiori Showcase patterns"""

    tm = TemplateManager(base_template_dir='templates')

    # 1. Generate Root View
    print("Generating Root View...")
    root_context = json.load(open('context/root_view_context.json'))
    root_view = tm.render_template('cds/root_view.cds.j2', root_context)
    save_file('output/Z_DEMO_R_ROOT.ddls.asddls', root_view)

    # 2. Generate Consumption View
    print("Generating Consumption View...")
    cons_context = json.load(open('context/consumption_view_context.json'))
    cons_view = tm.render_template('cds/consumption_view.cds.j2', cons_context)
    save_file('output/Z_DEMO_C_ROOT.ddls.asddls', cons_view)

    # 3. Generate Behavior Definition
    print("Generating Behavior Definition...")
    bdef_context = json.load(open('context/behavior_context.json'))
    bdef = tm.render_template('behavior/behavior_definition.bdef.j2', bdef_context)
    save_file('output/Z_DEMO_R_ROOT.bdef.asbdef', bdef)

    # 4. Generate Behavior Implementation
    print("Generating Behavior Implementation...")
    impl = tm.render_template('behavior/behavior_implementation.abap.j2', bdef_context)
    save_file('output/ZBP_DEMO_R_ROOT.clas.abap', impl)

    # 5. Generate Service Definition
    print("Generating Service Definition...")
    srvd_context = {
        "service": {
            "name": "Z_DEMO_UI_SERVICE",
            "description": "Demo UI Service",
            "entities": [
                {"view": "Z_DEMO_C_ROOT", "alias": "Root"},
                {"view": "Z_DEMO_C_CHILD", "alias": "Child"}
            ]
        }
    }
    srvd = tm.render_template('service/service_definition.srvd.j2', srvd_context)
    save_file('output/Z_DEMO_UI_SERVICE.srvd.srvdsrv', srvd)

    # 6. Generate Service Binding
    print("Generating Service Binding...")
    srvb_context = {
        "binding": {
            "name": "Z_DEMO_UI_BINDING",
            "description": "Demo UI Binding",
            "service_definition": "Z_DEMO_UI_SERVICE",
            "binding_type": "ODATA V4 - UI"
        }
    }
    srvb = tm.render_template('service/service_binding.srvb.j2', srvb_context)
    save_file('output/Z_DEMO_UI_BINDING.srvb.xml', srvb)

    print("✓ Complete RAP application generated successfully!")

def save_file(path, content):
    """Save generated content to file"""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"  ✓ {path}")

if __name__ == '__main__':
    generate_complete_rap_app()
```

### Output Structure

```
output/
├── Z_DEMO_R_ROOT.ddls.asddls          # Root View
├── Z_DEMO_C_ROOT.ddls.asddls          # Consumption View
├── Z_DEMO_R_ROOT.bdef.asbdef          # Behavior Definition
├── ZBP_DEMO_R_ROOT.clas.abap          # Behavior Implementation
├── Z_DEMO_UI_SERVICE.srvd.srvdsrv     # Service Definition
└── Z_DEMO_UI_BINDING.srvb.xml         # Service Binding
```

---

## Key Patterns Demonstrated

### 1. Advanced Value Helps

✓ **Dependent Filter**: ContactID with Country filter  
✓ **Collective Value Help**: Country with Region result  
✓ **Validation Value Help**: Region with useForValidation  
✓ **Qualifier Support**: Multiple value helps per field

### 2. Complex Side Effects

✓ **Field → Field**: IntegerValue affects ProgressIntegerValue  
✓ **Field → Entity**: NavigationID affects \_Navigation  
✓ **Action → Field**: changeCriticality affects CriticalityCode  
✓ **Action → Permissions**: resetTimesChildCreated affects permissions  
✓ **Determine Action → Messages**: validateDate affects messages  
✓ **Cross-Entity**: Child.ChildPieces affects Root.TotalPieces

### 3. Advanced Actions

✓ **Internal Action**: calcTotalPieces  
✓ **Factory Action**: copyInstance [1]  
✓ **Deep Parameter**: overwriteTimezone  
✓ **Result Pattern**: changeProgress result [1] $self  
✓ **Default Function**: selectInstance with GetDefaultsForSelectInstance

### 4. Draft Patterns

✓ **Draft Determine Action**: Prepare with validations  
✓ **Cross-Entity Validation**: Child ~ validatePercentage  
✓ **Optimized Activation**: Activate optimized  
✓ **Draft Associations**: with draft keyword

### 5. Field Controls

✓ **Complex Combinations**: mandatory : create, readonly : update  
✓ **Instance Features**: features : instance  
✓ **Numbering**: readonly, numbering : managed  
✓ **Multiple Fields**: IANATimestamp, IANATimezone, TotalPieces

---

## Validation Checklist

Use this checklist to verify your generated code:

- [ ] All value help patterns present
- [ ] Side effects correctly defined
- [ ] Actions with proper signatures
- [ ] Draft actions included
- [ ] Field controls match requirements
- [ ] Associations properly configured
- [ ] Mappings complete
- [ ] Child behaviors defined
- [ ] Search annotations present
- [ ] Large object pattern correct

---

## Next Steps

1. **Customize Context**: Modify JSON context for your specific needs
2. **Add More Fields**: Extend field arrays with your business fields
3. **Configure UI**: Add UI annotations via metadata extensions
4. **Implement Logic**: Fill in behavior implementation methods
5. **Test**: Deploy and test in SAP system

---

## References

- [Fiori Feature Showcase Repository](https://github.com/SAP-samples/abap-platform-fiori-feature-showcase)
- [Template Documentation](../templates/README.md)
- [Requirements Gathering Guide](../templates/docs/requirements_gathering_guide.md)
- [Pattern Comparison](../templates/docs/pattern_comparison.md)

---

**Document Version**: 1.0  
**Last Updated**: 2025-10-20  
**Author**: Kiro AI Assistant
