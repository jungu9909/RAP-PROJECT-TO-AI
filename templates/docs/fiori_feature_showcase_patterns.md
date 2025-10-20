# SAP Fiori Feature Showcase Patterns

## Overview

This document analyzes patterns extracted from the official SAP Fiori Feature Showcase repository (`abap-platform-fiori-feature-showcase`). The showcase demonstrates advanced UI annotations, behavior patterns, and best practices for building Fiori Elements applications with SAP RAP.

**Repository**: https://github.com/SAP-samples/abap-platform-fiori-feature-showcase

**Key Entities Analyzed**:

- `/DMO/FSA_I_Root` - Interface View
- `/DMO/FSA_R_RootTP` - Root Transactional View
- `/DMO/FSA_C_RootTP` - Consumption View (Projection)
- `/DMO/FSA_R_RootTP` (BDEF) - Root Behavior Definition
- `/DMO/FSA_C_RootTP` (BDEF) - Projection Behavior Definition

---

## Pattern Categories

### 1. General Features

#### 1.1 Search Patterns

**Pattern**: Enable full-text search on consumption views

```cds
@Search.searchable: true
@ObjectModel.semanticKey: ['StringProperty']

define root view entity /DMO/FSA_C_RootTP
  provider contract transactional_query
  as projection on /DMO/FSA_R_RootTP
{
  key ID,

      @Search: { defaultSearchElement: true, fuzzinessThreshold: 0.9 }
      StringProperty,

      @Search: { defaultSearchElement: true, fuzzinessThreshold: 0.7 }
      FieldWithPrice
}
```

**Key Annotations**:

- `@Search.searchable: true` - Enable search on the view
- `@Search.defaultSearchElement: true` - Mark field as searchable
- `@Search.fuzzinessThreshold: 0.9` - Set fuzzy search threshold (0.0-1.0)

**Template Integration**: `consumption_view.cds.j2`

#### 1.2 Semantic Key Pattern

**Pattern**: Define semantic keys for entity identification

```cds
@ObjectModel.semanticKey: ['StringProperty']

define root view entity /DMO/FSA_R_RootTP
  as select from /DMO/FSA_I_Root
{
  key ID,
      StringProperty
}
```

**Template Integration**: `root_view.cds.j2`, `consumption_view.cds.j2`

---

### 2. Value Help Patterns

#### 2.1 Basic Value Help

**Pattern**: Simple value help definition

```cds
@Consumption.valueHelpDefinition: [{
  entity: { name: 'I_UnitOfMeasureStdVH', element: 'UnitOfMeasure' }
}]
Uom
```

#### 2.2 Dependent Filter Pattern

**Pattern**: Value help with dependent filtering

```cds
@Consumption.valueHelpDefinition: [{
  entity: { name: '/DMO/FSA_I_Contact', element: 'ID' },
  label: 'Contacts',
  additionalBinding: [{
    element: 'Country',
    localElement: 'Country',
    usage: #FILTER
  }]
}]
ContactID
```

**Key Features**:

- `additionalBinding` with `usage: #FILTER` - Filter value help based on another field
- `label` - Custom label for value help dialog

#### 2.3 Collective Value Help Pattern

**Pattern**: Value help that returns multiple fields

```cds
@Consumption.valueHelpDefinition: [{
  entity: { name: '/DMO/FSA_D_CountryCVH', element: 'Country' },
  additionalBinding: [{
    element: 'Region',
    localElement: 'Region',
    usage: #RESULT
  }]
}]
Country
```

**Key Features**:

- `usage: #RESULT` - Populate multiple fields from value help selection
- Automatically fills related fields when user selects a value

#### 2.4 useForValidation Pattern

**Pattern**: Value help with validation

```cds
@Consumption.valueHelpDefinition: [{
  entity: { name: 'I_RegionVH', element: 'Region' },
  qualifier: 'RegionValueHelp',
  useForValidation: true,
  additionalBinding: [{
    element: 'Country',
    localElement: 'Country'
  }]
}]
Region
```

**Key Features**:

- `useForValidation: true` - Validate entered values against value help
- `qualifier` - Unique identifier for multiple value helps on same field

**Template Integration**: `root_view.cds.j2`, `consumption_view.cds.j2`

---

### 3. Semantic Annotations

#### 3.1 Image URL

**Pattern**: Display image from URL

```cds
@Semantics.imageUrl: true
@EndUserText.label: 'Image'
ImageUrl
```

#### 3.2 Communication Fields

**Pattern**: Email and telephone fields

```cds
@Semantics.eMail.address: true
@EndUserText.label: 'E-Mail'
Email,

@Semantics.telephone.type: [#CELL]
@EndUserText.label: 'Telephone'
Telephone
```

**Key Features**:

- `@Semantics.eMail.address` - Renders as clickable email link
- `@Semantics.telephone.type: [#CELL]` - Renders as clickable phone number
- Other types: `#FAX`, `#WORK`, `#HOME`, `#PREF`

#### 3.3 Timezone Pattern

**Pattern**: Timezone conversion and display

```cds
@Consumption.valueHelpDefinition: [{
  entity: { name: 'I_TimeZone', element: 'TimeZoneID' }
}]
SAPTimezone,

@Semantics.timeZone: true
SAPTimezone as IANATimezone,

Timestamp,

@Semantics.timeZoneReference: 'IANATimezone'
Timestamp as IANATimestamp
```

**Key Features**:

- `@Semantics.timeZone` - Mark field as timezone
- `@Semantics.timeZoneReference` - Link timestamp to timezone field
- Automatic timezone conversion in UI

#### 3.4 Foreign Key Association

**Pattern**: Link fields to foreign key associations

```cds
@ObjectModel.foreignKey.association: '_Contact'
@EndUserText.label: 'Contact'
ContactID
```

**Template Integration**: `interface_view.cds.j2`, `root_view.cds.j2`

---

### 4. Stream (Large Object) Patterns

#### 4.1 Advanced Stream Configuration

**Pattern**: Comprehensive large object handling

```cds
@Semantics.largeObject: {
  acceptableMimeTypes: [ 'image/*', 'application/*' ],
  cacheControl.maxAge: #MEDIUM,
  contentDispositionPreference: #ATTACHMENT,
  fileName: 'TypeSstring',
  mimeType: 'StreamMimeType'
}
TypeRawstring,

TypeSstring,      // File name field
StreamMimeType    // MIME type field
```

**Key Features**:

- `acceptableMimeTypes` - Array of acceptable MIME types
- `cacheControl.maxAge` - Cache duration (`#SHORT`, `#MEDIUM`, `#LONG`)
- `contentDispositionPreference` - `#ATTACHMENT` (download) or `#INLINE` (open in browser)
- `fileName` - Field containing file name
- `mimeType` - Field containing MIME type

**Template Integration**: `consumption_view.cds.j2`

---

### 5. Behavior Definition Patterns

#### 5.1 Strict Mode

**Pattern**: Enable strict validation mode

```abap
managed implementation in class /dmo/fsa_bp_r_roottp unique;
strict ( 2 );
with draft;
```

**Key Features**:

- `strict ( 2 )` - Strictest validation level
- Enforces all RAP best practices

#### 5.2 Default Functions

**Pattern**: Default value functions for create operations

```abap
define behavior for /DMO/FSA_R_RootTP alias Root
{
  create { default function GetDefaultsForCreate; }

  action selectInstance parameter /DMO/FSA_D_SelectInstanceP {
    default function GetDefaultsForSelectInstance;
  }

  association _Child {
    create {
      default function GetDefaultsForChild external 'GetDefaultsForCreateByAssociation';
    } with draft;
  }
}
```

**Key Features**:

- `default function GetDefaultsForCreate` - Set default values on create
- `default function GetDefaultsForSelectInstance` - Set default values for action parameters
- `default function GetDefaultsForChild external` - Set default values for child creation
- `external` keyword - Use external function name

#### 5.3 Features Control

**Pattern**: Dynamic field and action control

```abap
define behavior for /DMO/FSA_R_RootTP alias Root
{
  update (features : instance);
  delete (features : instance);

  field ( features : instance ) TimesChildCreated;

  action ( features : instance ) overwriteTimezone deep parameter /DMO/FSA_D_OverwriteTimezoneP;
  factory action (features : instance) copyInstance [1];
}
```

**Key Features**:

- `features : instance` - Enable/disable based on instance state
- Applied to: operations (create, update, delete), fields, actions

#### 5.4 Deep Parameter and Result Patterns

**Pattern**: Actions with complex parameters and results

```abap
action ( features : instance ) overwriteTimezone deep parameter /DMO/FSA_D_OverwriteTimezoneP;
action ( features : instance ) changeProgress parameter /DMO/FSA_D_ChangeProgressP result [1] $self;
factory action (features : instance) copyInstance [1];
```

**Key Features**:

- `deep parameter` - Parameter can contain nested structures
- `result [1] $self` - Return the modified entity
- `factory action` - Create new instance
- `[1]` - Cardinality of result

#### 5.5 Determine Actions

**Pattern**: Actions that trigger validations

```abap
determine action validateDate { validation validateValidTo; }
determine action validateChild { validation Child ~ validatePercentage; }
determine action updateTimes { determination ( always ) updateTimesChildCreated; }
```

**Key Features**:

- `determine action` - Action that triggers validations/determinations
- `validation` - Link to validation method
- `determination ( always )` - Always execute determination
- `Child ~` - Reference child entity validation

#### 5.6 Draft Determine Action

**Pattern**: Draft preparation with validations

```abap
draft determine action Prepare {
  validation validateTimezone;
  validation Child ~ validatePercentage;
}
```

**Key Features**:

- `draft determine action Prepare` - Execute before draft activation
- Multiple validations can be linked
- Can reference child entity validations

---

### 6. Side Effects Patterns

#### 6.1 Field Affects Field

**Pattern**: Field changes trigger updates to other fields

```abap
side effects {
  field IntegerValue affects field ProgressIntegerValue, field RadialIntegerValue;
  field SAPTimezone affects field IANATimestamp, field IANATimezone;
  field Timestamp affects field IANATimestamp;
}
```

#### 6.2 Field Affects Entity

**Pattern**: Field changes affect associated entities

```abap
side effects {
  field NavigationID affects entity _Navigation;
}
```

#### 6.3 Action Affects Field

**Pattern**: Actions trigger field updates

```abap
side effects {
  action changeCriticality affects field CriticalityCode;
  action resetTimesChildCreated affects field TimesChildCreated, permissions ( action resetTimesChildCreated );
  action overwriteTimezone affects $self;
}
```

**Key Features**:

- `affects field` - Refresh specific fields
- `affects permissions` - Refresh action permissions
- `affects $self` - Refresh entire entity

#### 6.4 Determine Action Affects Messages

**Pattern**: Determine actions affect validation messages

```abap
side effects {
  determine action validateDate executed on field ValidTo affects messages;
}
```

#### 6.5 $self Affects Permissions

**Pattern**: Entity state affects permissions

```abap
side effects {
  $self affects permissions ( update _Child );
}
```

#### 6.6 Child Affects Parent

**Pattern**: Child entity changes affect parent fields

```abap
// In Child behavior
side effects {
  field ChildPieces affects field _Root.TotalPieces;
}

// In Root behavior
side effects {
  determine action updateTimes executed on entity _Child affects field TotalPieces;
}
```

#### 6.7 Projection Side Effects

**Pattern**: Additional side effects in projection

```abap
// In projection behavior
define behavior for /DMO/FSA_C_RootTP alias Root
{
  action createChildFromRoot result [0..1] entity /DMO/FSA_C_ChildTP;

  side effects {
    action createChildFromRoot affects entity _Child, field TimesChildCreated,
                                       permissions ( action resetTimesChildCreated );
  }
}
```

**Template Integration**: `behavior_definition.bdef.j2`

---

### 7. CDS View Advanced Patterns

#### 7.1 Cast with Preserving Type

**Pattern**: Type casting while preserving original type information

```cds
cast ( integer_value as /DMO/FSA_BT_Integer preserving type ) as IntegerValue,
cast ( IntegerValue as /DMO/FSA_BT_RadialInteger preserving type ) as RadialIntegerValue,
cast ( IntegerValue as /DMO/FSA_BT_ProgressInteger preserving type ) as ProgressIntegerValue
```

**Key Features**:

- `preserving type` - Maintain type information for UI rendering
- Used for custom data types with special UI representations

#### 7.2 Association Redirection

**Pattern**: Redirect associations to projection entities

```cds
define root view entity /DMO/FSA_C_RootTP
  provider contract transactional_query
  as projection on /DMO/FSA_R_RootTP
{
  /* Associations */
  _Chart  : redirected to composition child /DMO/FSA_C_ChartTP,
  _Child  : redirected to composition child /DMO/FSA_C_ChildTP,
  _Folder,
  _Contact
}
```

**Key Features**:

- `redirected to composition child` - Point to projection child entity
- Non-composition associations don't need redirection

#### 7.3 Null Value Indicator

**Pattern**: Indicate null values for fields

```cds
@Semantics.nullValueIndicatorFor: 'CriticalityCode'
cast(' ' as abap_boolean preserving type ) as CriticalityNullValInd
```

**Template Integration**: `root_view.cds.j2`, `consumption_view.cds.j2`

---

### 8. Child Entity Patterns

#### 8.1 Lock and Authorization Dependency

**Pattern**: Child entities depend on parent

```abap
define behavior for /DMO/FSA_R_ChildTP alias Child
persistent table /dmo/fsa_child_a
draft table /dmo/fsa_child_d
lock dependent by _Root
authorization dependent by _Root
{
  update (features : instance);
  delete (features : instance);

  field ( readonly ) ParentId;
  field ( readonly, numbering : managed ) ID;

  association _Root { with draft; }
  association _Grandchild { create; with draft; }
}
```

#### 8.2 Static Actions on Child

**Pattern**: Static actions that don't require instance

```abap
define behavior for /DMO/FSA_R_ChartTP alias Chart
{
  static action updateChart;
}
```

---

### 9. Projection Behavior Patterns

#### 9.1 Use Statements

**Pattern**: Expose root behavior in projection

```abap
projection implementation in class /dmo/fsa_bp_c_roottp unique;
strict ( 2 );
use draft;
use side effects;

define behavior for /DMO/FSA_C_RootTP alias Root
{
  use create;
  use function GetDefaultsForCreate;
  use update;
  use delete;

  use action copyInstance;
  use action changeProgress;

  use action Prepare;
  use action Edit;
  use action Activate;

  use association _Chart { create; with draft; }
  use association _Child { create; with draft; }
  use function GetDefaultsForChild;
}
```

**Key Features**:

- `use` keyword - Expose root behavior features
- `use draft` - Enable draft in projection
- `use side effects` - Enable side effects in projection

#### 9.2 Additional Projection Actions

**Pattern**: Add projection-specific actions

```abap
define behavior for /DMO/FSA_C_RootTP alias Root
{
  use create;
  use update;

  // Projection-specific action
  action ( features : instance ) createChildFromRoot result [0..1] entity /DMO/FSA_C_ChildTP;

  side effects {
    action createChildFromRoot affects entity _Child, field TimesChildCreated;
  }
}
```

**Template Integration**: `projection_behavior.bdef.j2`

---

## Pattern Summary Table

| Pattern Category              | Key Annotations/Keywords                              | Template File                                 | Priority |
| ----------------------------- | ----------------------------------------------------- | --------------------------------------------- | -------- |
| Search                        | `@Search.searchable`, `@Search.defaultSearchElement`  | `consumption_view.cds.j2`                     | High     |
| Semantic Key                  | `@ObjectModel.semanticKey`                            | `root_view.cds.j2`, `consumption_view.cds.j2` | High     |
| Value Help - Basic            | `@Consumption.valueHelpDefinition`                    | `root_view.cds.j2`                            | High     |
| Value Help - Dependent Filter | `additionalBinding`, `usage: #FILTER`                 | `root_view.cds.j2`                            | Medium   |
| Value Help - Collective       | `additionalBinding`, `usage: #RESULT`                 | `root_view.cds.j2`                            | Medium   |
| Value Help - Validation       | `useForValidation: true`                              | `root_view.cds.j2`                            | Medium   |
| Image URL                     | `@Semantics.imageUrl`                                 | `interface_view.cds.j2`                       | Low      |
| Email                         | `@Semantics.eMail.address`                            | `interface_view.cds.j2`                       | Medium   |
| Telephone                     | `@Semantics.telephone.type`                           | `interface_view.cds.j2`                       | Medium   |
| Timezone                      | `@Semantics.timeZone`, `@Semantics.timeZoneReference` | `root_view.cds.j2`                            | Low      |
| Foreign Key                   | `@ObjectModel.foreignKey.association`                 | `interface_view.cds.j2`                       | Medium   |
| Large Object                  | `@Semantics.largeObject` with options                 | `consumption_view.cds.j2`                     | High     |
| Strict Mode                   | `strict ( 2 )`                                        | `behavior_definition.bdef.j2`                 | High     |
| Default Functions             | `default function`                                    | `behavior_definition.bdef.j2`                 | Medium   |
| Features Control              | `features : instance`                                 | `behavior_definition.bdef.j2`                 | High     |
| Deep Parameter                | `deep parameter`                                      | `behavior_definition.bdef.j2`                 | Low      |
| Result Pattern                | `result [1] $self`                                    | `behavior_definition.bdef.j2`                 | Medium   |
| Determine Action              | `determine action`                                    | `behavior_definition.bdef.j2`                 | Medium   |
| Side Effects - Field          | `field X affects field Y`                             | `behavior_definition.bdef.j2`                 | High     |
| Side Effects - Entity         | `field X affects entity _Y`                           | `behavior_definition.bdef.j2`                 | Medium   |
| Side Effects - Action         | `action X affects field Y`                            | `behavior_definition.bdef.j2`                 | High     |
| Side Effects - Messages       | `affects messages`                                    | `behavior_definition.bdef.j2`                 | Medium   |
| Side Effects - Permissions    | `affects permissions`                                 | `behavior_definition.bdef.j2`                 | Medium   |
| Cast Preserving Type          | `cast ( X as Y preserving type )`                     | `root_view.cds.j2`                            | Low      |
| Association Redirection       | `redirected to composition child`                     | `consumption_view.cds.j2`                     | High     |
| Null Value Indicator          | `@Semantics.nullValueIndicatorFor`                    | `root_view.cds.j2`                            | Low      |

---

## Implementation Checklist

### Phase 1: High Priority Patterns

- [ ] Search patterns (`@Search.searchable`, `@Search.defaultSearchElement`)
- [ ] Semantic key (`@ObjectModel.semanticKey`)
- [ ] Basic value help
- [ ] Large object with advanced options
- [ ] Strict mode (`strict ( 2 )`)
- [ ] Features control (`features : instance`)
- [ ] Side effects (field, action)
- [ ] Association redirection

### Phase 2: Medium Priority Patterns

- [ ] Dependent filter value help
- [ ] Collective value help
- [ ] useForValidation
- [ ] Email and telephone semantics
- [ ] Foreign key associations
- [ ] Default functions
- [ ] Result patterns
- [ ] Determine actions
- [x] Side effects (entity, messages, permissions) - **COMPLETED in Task 24.7**

### Phase 3: Low Priority Patterns

- [ ] Image URL
- [ ] Timezone patterns
- [ ] Deep parameter
- [ ] Cast preserving type
- [ ] Null value indicator

---

## References

- **Repository**: https://github.com/SAP-samples/abap-platform-fiori-feature-showcase
- **Key Files**:
  - `/DMO/FSA_I_Root` - Interface view with semantic annotations
  - `/DMO/FSA_R_RootTP` - Root view with value helps
  - `/DMO/FSA_C_RootTP` - Consumption view with search and streams
  - `/DMO/FSA_R_RootTP.bdef` - Behavior with side effects and features
  - `/DMO/FSA_C_RootTP.bdef` - Projection behavior

---

**Document Created**: 2025-10-20  
**Last Updated**: 2025-10-20  
**Author**: Kiro AI Assistant
