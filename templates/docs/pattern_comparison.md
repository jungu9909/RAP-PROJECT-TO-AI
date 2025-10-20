# SAP RAP Pattern Comparison

## Overview

This document compares SAP RAP patterns from three major sources:

1. **zsport** - SAP Private Cloud implementation
2. **eAccounting** - Real-world BTP project
3. **Fiori Feature Showcase** - SAP official UI patterns

Understanding these differences helps you choose the right patterns for your project.

---

## Table of Contents

1. [Environment Comparison](#environment-comparison)
2. [Naming Conventions](#naming-conventions)
3. [CDS View Patterns](#cds-view-patterns)
4. [Behavior Patterns](#behavior-patterns)
5. [UI Annotation Patterns](#ui-annotation-patterns)
6. [Value Help Patterns](#value-help-patterns)
7. [Draft Patterns](#draft-patterns)
8. [When to Use Each Pattern](#when-to-use-each-pattern)

---

## Environment Comparison

| Aspect            | zsport                     | eAccounting           | Fiori Feature Showcase   |
| ----------------- | -------------------------- | --------------------- | ------------------------ |
| **Environment**   | SAP Private Cloud          | SAP BTP               | SAP BTP / On-Premise     |
| **ABAP Version**  | 7.56+                      | Cloud ABAP            | Cloud ABAP               |
| **Purpose**       | Sports club management     | Enterprise accounting | UI feature demonstration |
| **Complexity**    | Medium                     | High                  | Very High                |
| **Draft Support** | Yes (with specific naming) | Yes                   | Yes (comprehensive)      |
| **Best For**      | Private Cloud projects     | BTP enterprise apps   | Learning all UI features |

---

## Naming Conventions

### Table Fields

| Pattern            | zsport                     | eAccounting             | Fiori Showcase             |
| ------------------ | -------------------------- | ----------------------- | -------------------------- |
| **Active Table**   | snake_case (UPPERCASE)     | snake_case (UPPERCASE)  | snake_case (UPPERCASE)     |
| **Draft Table**    | PascalCase (no underscore) | snake_case (UPPERCASE)  | snake_case (UPPERCASE)     |
| **Example Active** | `SPORT_ID`, `CREATED_BY`   | `dept_id`, `created_by` | `contact_id`, `created_by` |
| **Example Draft**  | `SportID`, `CreatedBy`     | `dept_id`, `created_by` | `contact_id`, `created_by` |

**Key Difference**: zsport uses PascalCase for draft tables (Private Cloud convention), while eAccounting and Fiori Showcase use snake_case consistently.

### CDS Views

| Pattern              | zsport           | eAccounting          | Fiori Showcase         |
| -------------------- | ---------------- | -------------------- | ---------------------- |
| **Interface View**   | `ZI_SPORT`       | `ZI_EA_COMM_DEPT`    | `/DMO/FSA_I_Root`      |
| **Root View**        | `ZR_SPORT`       | `ZR_EA_COMM_DEPT`    | `/DMO/FSA_R_RootTP`    |
| **Consumption View** | `ZC_SPORT`       | `ZC_EA_COMM_DEPT`    | `/DMO/FSA_C_RootTP`    |
| **Value Help**       | `ZI_SPORT_STDVH` | `ZI_EA_COMM_DEPT_VH` | `/DMO/FSA_I_ContactVH` |
| **Module Prefix**    | N/A              | `EA_[MODULE]_`       | N/A                    |

**Key Difference**: eAccounting uses module-based naming (COMM, BUDG, CARD, etc.), while others use simpler prefixes.

### Behavior Classes

| Pattern                 | zsport        | eAccounting          | Fiori Showcase         |
| ----------------------- | ------------- | -------------------- | ---------------------- |
| **Root Behavior**       | `ZBP_R_SPORT` | `ZBP_R_EA_COMM_DEPT` | `/DMO/FSA_BP_R_RootTP` |
| **Projection Behavior** | `ZBP_C_SPORT` | `ZBP_C_EA_COMM_DEPT` | `/DMO/FSA_BP_C_RootTP` |

---

## CDS View Patterns

### Interface View (ZI\_\*)

#### zsport Pattern

```cds
@VDM.viewType: #COMPOSITE
@ObjectModel.usageType: {
  serviceQuality: #X,
  sizeCategory: #S,
  dataClass: #MIXED
}
@ObjectModel.semanticKey: ['SportID']

define view entity ZI_SPORT
  as select from zsport
{
  key sport_id as SportID,

      @ObjectModel.text.element: ['SportName']
      sport_id as SportIDText,

      @Semantics.text: true
      sport_name as SportName,

      @Semantics.user.createdBy: true
      created_by as CreatedBy
}
```

**Characteristics**:

- VDM annotations
- Text associations
- Semantic annotations
- Simple structure

#### eAccounting Pattern

```cds
@VDM.viewType: #COMPOSITE
@ObjectModel.semanticKey: ['DeptID']
@ObjectModel.usageType.serviceQuality: #X

define view entity ZI_EA_COMM_DEPT
  as select from zea_dept
{
  key dept_id as DeptID,

      @ObjectModel.text.association: '_DeptText'
      dept_id as DeptIDText,

      @Consumption.valueHelpDefinition: [{
        entity: { name: 'ZI_EA_COMM_DEPT_VH', element: 'DeptID' },
        useForValidation: true
      }]
      dept_id as DeptIDVH,

      /* Associations */
      _DeptText
}
```

**Characteristics**:

- Module-based naming
- Text table associations
- Value help with validation
- Modular structure

#### Fiori Feature Showcase Pattern

```cds
@ObjectModel.semanticKey: ['StringProperty']

define root view entity /DMO/FSA_R_RootTP
  as select from /DMO/FSA_I_Root
  composition [0..*] of /DMO/FSA_R_ChildTP as _Child
{
  key ID,

      cast ( IntegerValue as /DMO/FSA_BT_ProgressInteger preserving type ) as ProgressIntegerValue,

      @Consumption.valueHelpDefinition: [{
        entity: { name: '/DMO/FSA_I_Contact', element: 'ID' },
        label: 'Contacts',
        additionalBinding: [{
          element: 'Country',
          localElement: 'Country',
          usage: #FILTER
        }]
      }]
      ContactID,

      @Semantics.timeZone: true
      SAPTimezone as IANATimezone,

      _Child
}
```

**Characteristics**:

- Advanced value helps (dependent filters)
- Cast with preserving type
- Timezone semantics
- Comprehensive compositions

### Consumption View (ZC\_\*)

#### zsport Pattern

```cds
@Metadata.allowExtensions: true
@Search.searchable: true

define root view entity ZC_SPORT
  provider contract transactional_query
  as projection on ZR_SPORT
{
  key SportID,

      @Search.defaultSearchElement: true
      SportName,

      @UI.textArrangement: #TEXT_ONLY
      SportIDText,

      _Association : redirected to composition child ZC_SPORT_CHILD
}
```

**Characteristics**:

- Metadata extensions
- Basic search
- Text arrangement
- Association redirection

#### eAccounting Pattern

```cds
@Metadata.allowExtensions: true
@Search.searchable: true
@ObjectModel.semanticKey: ['DeptID']

define root view entity ZC_EA_COMM_DEPT
  provider contract transactional_query
  as projection on ZR_EA_COMM_DEPT
{
  key DeptID,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      DeptName,

      @Consumption.filter.defaultValue: 'A'
      Status,

      _Child : redirected to composition child ZC_EA_COMM_DEPT_ITEM
}
```

**Characteristics**:

- Fuzzy search
- Default filter values
- Status management
- Module organization

#### Fiori Feature Showcase Pattern

```cds
@Metadata.allowExtensions: true
@Search.searchable: true
@ObjectModel.semanticKey: ['StringProperty']

define root view entity /DMO/FSA_C_RootTP
  provider contract transactional_query
  as projection on /DMO/FSA_R_RootTP
{
  key ID,

      @Search: { defaultSearchElement: true, fuzzinessThreshold: 0.9 }
      StringProperty,

      @Semantics.largeObject: {
        acceptableMimeTypes: [ 'image/*', 'application/*' ],
        cacheControl.maxAge: #MEDIUM,
        contentDispositionPreference: #ATTACHMENT,
        fileName: 'TypeSstring',
        mimeType: 'StreamMimeType'
      }
      TypeRawstring,

      _Chart : redirected to composition child /DMO/FSA_C_ChartTP
}
```

**Characteristics**:

- Advanced search with thresholds
- Large object (attachment) support
- Comprehensive MIME type handling
- Multiple redirections

---

## Behavior Patterns

### Basic Structure

#### zsport Pattern

```bdef
managed implementation in class ZBP_R_SPORT unique;
with draft;

define behavior for ZR_SPORT alias Sport
persistent table zsport
draft table ZSPORT_D
etag master LocalLastChangedAt
lock master total etag LastChangedAt
{
  create;
  update;
  delete;

  field ( readonly, numbering : managed ) SportID;
  field ( mandatory ) SportName;

  validation validateSportData on save { create; update; }
  determination setInitialValues on modify { create; }

  mapping for zsport {
    SportID = sport_id;
    SportName = sport_name;
  }
}
```

**Characteristics**:

- Basic managed scenario
- Simple draft support
- Standard validations
- Field mapping

#### eAccounting Pattern

```bdef
managed implementation in class ZBP_R_EA_COMM_DEPT unique;
with draft;

define behavior for ZR_EA_COMM_DEPT alias Dept
persistent table zea_dept
draft table zea_dept_d
etag master LocalLastChangedAt
lock master total etag LastChangedAt
authorization master ( instance )
{
  create;
  update;
  delete;

  field ( readonly, numbering : managed ) DeptID;
  field ( mandatory ) DeptName, Status;
  field ( readonly : update ) DeptCode;

  action ( features : instance ) activate result [1] $self;
  action ( features : instance ) deactivate result [1] $self;

  validation validateDeptCode on save { create; update; field DeptCode; }
  determination setStatus on modify { field Status; }

  side effects {
    field Status affects field StatusText;
    action activate affects field Status, permissions ( action activate );
  }

  association _Items { create; with draft; }
}
```

**Characteristics**:

- Instance authorization
- Workflow actions (activate/deactivate)
- Side effects with permissions
- Association with create

#### Fiori Feature Showcase Pattern

```bdef
managed implementation in class /dmo/fsa_bp_r_roottp unique;
strict ( 2 );
with draft;

define behavior for /DMO/FSA_R_RootTP alias Root
persistent table /dmo/fsa_root_a
draft table /dmo/fsa_root_d
lock master
total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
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

  internal action calcTotalPieces;
  action increaseTimesChildCreated;
  action ( features : instance ) overwriteTimezone deep parameter /DMO/FSA_D_OverwriteTimezoneP;
  factory action (features : instance) copyInstance [1];
  action ( features : instance ) changeProgress parameter /DMO/FSA_D_ChangeProgressP result [1] $self;

  determination setIntegerValue on modify { field IntegerValue; }
  validation validateValidTo on save { create; update; field ValidTo; }

  determine action validateDate { validation validateValidTo; }

  association _Child {
    create {
      default function GetDefaultsForChild external 'GetDefaultsForCreateByAssociation';
    }
    with draft;
  }

  side effects {
    field IntegerValue affects field ProgressIntegerValue, field RadialIntegerValue;
    field NavigationID affects entity _Navigation;
    action changeCriticality affects field CriticalityCode;
    action resetTimesChildCreated affects field TimesChildCreated, permissions ( action resetTimesChildCreated );
    determine action validateDate executed on field ValidTo affects messages;
    $self affects permissions ( update _Child );
  }
}
```

**Characteristics**:

- Strict mode (2)
- Default functions for create/CBA
- Factory actions
- Deep parameters
- Determine actions
- Complex side effects (8 types)
- Cross-entity validations
- Optimized draft activation

---

## UI Annotation Patterns

### List Report

#### zsport Pattern

```cds
@UI.lineItem: [
  { position: 10, importance: #HIGH },
  { type: #FOR_ACTION, dataAction: 'activate', label: 'Activate' }
]
@UI.selectionField: [{ position: 10 }]
SportName,
```

**Characteristics**:

- Basic line items
- Simple actions
- Selection fields

#### eAccounting Pattern

```cds
@UI.lineItem: [
  { position: 10, importance: #HIGH },
  { type: #FOR_ACTION, dataAction: 'approve', label: 'Approve' },
  { type: #FOR_ACTION, dataAction: 'reject', label: 'Reject' }
]
@UI.selectionField: [{ position: 10 }]
@Consumption.filter.defaultValue: 'P'
Status,
```

**Characteristics**:

- Workflow actions
- Default filters
- Business process focus

#### Fiori Feature Showcase Pattern

```cds
@UI.facet: [
  {
    id: 'GeneralInfo',
    purpose: #STANDARD,
    type: #IDENTIFICATION_REFERENCE,
    label: 'General Information',
    position: 10
  },
  {
    id: 'ChildItems',
    purpose: #STANDARD,
    type: #LINEITEM_REFERENCE,
    label: 'Child Items',
    position: 20,
    targetElement: '_Child'
  }
]
@UI.lineItem: [
  { position: 10, importance: #HIGH, criticality: 'CriticalityCode' },
  { position: 20, importance: #MEDIUM, type: #AS_DATAPOINT },
  { type: #FOR_ACTION, dataAction: 'changeProgress', label: 'Change Progress' }
]
@UI.dataPoint: {
  visualization: #PROGRESS,
  targetValue: 100,
  criticality: 'CriticalityCode'
}
ProgressIntegerValue,
```

**Characteristics**:

- Facets for sections
- Data points with visualization
- Criticality support
- Complex UI structures

### Object Page

#### zsport Pattern

```cds
@UI.fieldGroup: [
  {
    qualifier: 'BasicData',
    position: 10
  }
]
SportName,
```

**Characteristics**:

- Basic field groups
- Simple layout

#### eAccounting Pattern

```cds
@UI.fieldGroup: [
  {
    qualifier: 'HeaderInfo',
    position: 10,
    importance: #HIGH
  }
]
@UI.textArrangement: #TEXT_ONLY
DeptName,

@UI.fieldGroup: [
  {
    qualifier: 'AdminData',
    position: 10,
    label: 'Created By'
  }
]
CreatedBy,
```

**Characteristics**:

- Grouped by purpose
- Text arrangements
- Admin data sections

#### Fiori Feature Showcase Pattern

```cds
@UI.facet: [
  {
    id: 'HeaderFacet',
    purpose: #HEADER,
    type: #DATAPOINT_REFERENCE,
    targetQualifier: 'Progress',
    position: 10
  }
]
@UI.fieldGroup: [
  {
    qualifier: 'GeneralData',
    position: 10,
    criticality: 'CriticalityCode',
    criticalityRepresentation: #WITH_ICON
  }
]
@UI.dataPoint: {
  qualifier: 'Progress',
  visualization: #PROGRESS,
  targetValue: 100
}
ProgressIntegerValue,
```

**Characteristics**:

- Header facets
- Data point references
- Criticality with icons
- Advanced visualizations

---

## Value Help Patterns

### Basic Value Help

#### zsport Pattern

```cds
@Consumption.valueHelpDefinition: [{
  entity: { name: 'ZI_SPORT_STDVH', element: 'SportID' }
}]
SportID,
```

#### eAccounting Pattern

```cds
@Consumption.valueHelpDefinition: [{
  entity: { name: 'ZI_EA_COMM_DEPT_VH', element: 'DeptID' },
  useForValidation: true
}]
DeptID,
```

#### Fiori Feature Showcase Pattern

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
ContactID,
```

### Advanced Value Help

| Feature                     | zsport | eAccounting | Fiori Showcase |
| --------------------------- | ------ | ----------- | -------------- |
| **Basic VH**                | ✓      | ✓           | ✓              |
| **useForValidation**        | ✗      | ✓           | ✓              |
| **Dependent Filter**        | ✗      | ✗           | ✓              |
| **Collective VH**           | ✗      | ✗           | ✓              |
| **Multiple VH (qualifier)** | ✗      | ✗           | ✓              |
| **Label**                   | ✗      | ✗           | ✓              |

---

## Draft Patterns

### Draft Table Naming

| Pattern          | zsport     | eAccounting  | Fiori Showcase    |
| ---------------- | ---------- | ------------ | ----------------- |
| **Active Table** | `zsport`   | `zea_dept`   | `/dmo/fsa_root_a` |
| **Draft Table**  | `ZSPORT_D` | `zea_dept_d` | `/dmo/fsa_root_d` |
| **Field Naming** | PascalCase | snake_case   | snake_case        |
| **LANGDEP**      | X          | X            | X                 |

### Draft Actions

#### zsport Pattern

```bdef
draft action Edit;
draft action Activate;
draft action Discard;
draft action Resume;
```

#### eAccounting Pattern

```bdef
draft action Edit;
draft action Activate;
draft action Discard;
draft action Resume;
draft determine action Prepare {
  validation validateMandatoryFields;
}
```

#### Fiori Feature Showcase Pattern

```bdef
draft determine action Prepare {
  validation validateTimezone;
  validation Child ~ validatePercentage;
}
draft action Edit;
draft action Activate optimized;
draft action Discard;
draft action Resume;
```

**Key Differences**:

- Fiori Showcase uses `optimized` activation
- Fiori Showcase has cross-entity validations in Prepare
- eAccounting has business-specific validations

---

## When to Use Each Pattern

### Use zsport Patterns When:

✓ Working on **SAP Private Cloud** (7.56+)  
✓ Need **simple, straightforward** RAP applications  
✓ Draft tables with **PascalCase** naming required  
✓ Basic **text associations** sufficient  
✓ Standard **CRUD operations** are enough  
✓ Learning **RAP fundamentals**

**Example Use Cases**:

- Internal tools
- Simple master data management
- Proof of concepts
- Training projects

### Use eAccounting Patterns When:

✓ Working on **SAP BTP** enterprise applications  
✓ Need **module-based organization** (COMM, BUDG, etc.)  
✓ Require **workflow actions** (approve, reject, activate)  
✓ Need **authorization** at instance level  
✓ **Business process** focus (accounting, budgeting)  
✓ **Text tables** for multilingual support  
✓ **Default filter values** for user experience

**Example Use Cases**:

- Enterprise accounting systems
- Budget management
- Approval workflows
- Multi-module applications
- Production BTP apps

### Use Fiori Feature Showcase Patterns When:

✓ Need **all possible UI features**  
✓ Require **advanced value helps** (dependent filters, collective)  
✓ Need **complex side effects** (8 types)  
✓ Want **factory actions** and **deep parameters**  
✓ Require **determine actions**  
✓ Need **cross-entity validations**  
✓ Want **optimized draft** activation  
✓ Need **large object** (attachment) support  
✓ Require **timezone** handling  
✓ Want **data points** and **visualizations**  
✓ Learning **all RAP capabilities**

**Example Use Cases**:

- Complex Fiori applications
- Feature-rich UIs
- Advanced business scenarios
- Reference implementations
- Learning all RAP features

---

## Pattern Combination Strategy

### Recommended Approach

```
Base Pattern: Choose based on environment
├── Private Cloud → zsport patterns
└── BTP → eAccounting patterns

Enhanced Features: Add from Fiori Showcase
├── Advanced Value Helps → Dependent filters, collective VH
├── Complex Side Effects → All 8 types
├── Advanced Actions → Factory, deep parameters, determine actions
├── UI Enhancements → Data points, visualizations
└── Attachments → Large object support
```

### Example Combination

**Scenario**: BTP accounting application with advanced UI

```
Base: eAccounting patterns
├── Module naming (ZI_EA_COMM_DEPT)
├── Workflow actions (approve, reject)
├── Text tables
└── Authorization

+ Fiori Showcase enhancements
├── Dependent filter value helps
├── Side effects for field updates
├── Factory actions for copy
├── Data points for KPIs
└── Large object for attachments
```

---

## Migration Guide

### From zsport to eAccounting

1. **Rename draft table fields**: PascalCase → snake_case
2. **Add module prefixes**: `ZI_SPORT` → `ZI_EA_[MODULE]_SPORT`
3. **Add text tables**: Create separate text tables
4. **Add workflow actions**: approve, reject, activate
5. **Add authorization**: `authorization master ( instance )`

### From eAccounting to Fiori Showcase

1. **Add strict mode**: `strict ( 2 )`
2. **Add default functions**: For create, CBA
3. **Enhance value helps**: Add dependent filters, collective VH
4. **Add side effects**: All 8 types
5. **Add determine actions**: For validations
6. **Add factory actions**: For copy operations
7. **Add large object support**: For attachments

---

## Summary Table

| Feature              | zsport        | eAccounting | Fiori Showcase |
| -------------------- | ------------- | ----------- | -------------- |
| **Environment**      | Private Cloud | BTP         | BTP/On-Premise |
| **Complexity**       | ⭐⭐          | ⭐⭐⭐⭐    | ⭐⭐⭐⭐⭐     |
| **Draft Support**    | Basic         | Standard    | Advanced       |
| **Value Helps**      | Basic         | Validation  | All types      |
| **Side Effects**     | None          | Basic       | All 8 types    |
| **Actions**          | Basic         | Workflow    | All types      |
| **UI Annotations**   | Basic         | Business    | Comprehensive  |
| **Learning Curve**   | Easy          | Medium      | Steep          |
| **Production Ready** | ✓             | ✓           | ✓              |

---

## Conclusion

- **zsport**: Best for Private Cloud and learning
- **eAccounting**: Best for BTP enterprise applications
- **Fiori Feature Showcase**: Best for advanced features and learning all capabilities

**Recommendation**: Start with zsport or eAccounting patterns based on your environment, then add Fiori Showcase features as needed.

---

## References

- [zsport Repository](../zsport/)
- [eAccounting Guide](../eAccountingDevGuide/)
- [Fiori Feature Showcase](../abap-platform-fiori-feature-showcase/)
- [Template Documentation](../templates/README.md)
- [Requirements Gathering Guide](./requirements_gathering_guide.md)

---

**Document Version**: 1.0  
**Last Updated**: 2025-10-20  
**Author**: Kiro AI Assistant
