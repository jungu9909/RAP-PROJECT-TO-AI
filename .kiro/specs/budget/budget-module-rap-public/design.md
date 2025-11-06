# Design Document (SAP Public Cloud)

## Overview

This document outlines the comprehensive design for the Budget Management System implemented on SAP S/4HANA Public Cloud using RAP (RESTful ABAP Programming). The design leverages SAP standard components including Business Workflow, **released CDS Interface Views for master data**, Authorization framework, and Fiori Launchpad integration.

**Important**: SAP Public Cloud restricts direct access to database tables. All master data access must use **SAP released CDS Interface Views** (I_* views with @AccessControl.authorizationCheck and API state released).

**SAP Standard API Integration**: This design leverages SAP's standard Financial Planning APIs:
- **API_FINPLANNINGENTRYITEM_SRV** for budget inquiry
- **API_FINPLANNINGDATA_SRV** for budget operations (increase, decrease, repost)

The hybrid approach combines SAP standard backend with custom Korean-specific features and enhanced UX.

The design follows SAP RAP 3-layer architecture while utilizing SAP Public Cloud specific capabilities for maximum integration and extensibility.

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│       Budget Management System (Public Cloud - Hybrid)          │
├─────────────────────────────────────────────────────────────────┤
│  SAP Fiori Launchpad Integration Layer                          │
│  ├── Launchpad Tiles & Catalogs                                 │
│  ├── Role-based Access Control                                  │
│  ├── Semantic Object Navigation                                 │
│  └── Mobile Responsive Design                                   │
├─────────────────────────────────────────────────────────────────┤
│  Custom Fiori Elements UI Layer (Korean-specific)              │
│  ├── Budget Classification Management (4-Level 관-항-목-세목)   │
│  ├── Budget Planning with Version Control                      │
│  ├── Korean Approval Workflow (5-Stage)                        │
│  ├── Excel Upload/Download (Enhanced)                          │
│  └── Cash Flow Reporting (Korean Standards)                    │
├─────────────────────────────────────────────────────────────────┤
│  Custom RAP Business Logic Layer                               │
│  ├── 4-Level Classification Logic                              │
│  ├── Version Management                                        │
│  ├── Korean Workflow Integration                               │
│  └── Custom Validations & Rules                               │
├─────────────────────────────────────────────────────────────────┤
│  *** Integration Layer (Key Component) ***                     │
│  ├── API_FINPLANNINGENTRYITEM_SRV Consumer (Read)            │
│  ├── API_FINPLANNINGDATA_SRV Consumer (Write)                │
│  ├── Data Mapping (Custom ↔ SAP Standard)                    │
│  └── Synchronization Logic                                    │
├─────────────────────────────────────────────────────────────────┤
│  SAP Standard Financial Planning                               │
│  ├── API_FINPLANNINGENTRYITEM_SRV (Budget Inquiry)           │
│  ├── API_FINPLANNINGDATA_SRV (Increase/Decrease/Repost)      │
│  └── Standard FM/IM Integration                               │
├─────────────────────────────────────────────────────────────────┤
│  Database Layer                                                 │
│  ├── Custom Tables (/ZBUDGET/*) - Korean-specific data        │
│  ├── Draft Tables (*_D)                                       │
│  ├── Extension Includes (/ZBUDGET/S_*_EXT)                    │
│  └── SAP Released CDS Interface Views (Read-Only)             │
│      (I_CompanyCode, I_CostCenter, I_GLAccount, etc.)         │
└─────────────────────────────────────────────────────────────────┘
```

### Module Integration Architecture

```
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│SAP Released CDS  │    │ SAP Authorization│    │  SAP Workflow    │
│  Interface Views │    │    Framework     │    │   Framework      │
│                  │    │                  │    │                  │
│ • I_CompanyCode  │◄──►│ • Auth Objects   │◄──►│ • Workflow       │
│ • I_CostCenter   │    │ • PFCG Roles     │    │   Templates      │
│ • I_GLAccount    │    │ • GRC Integration│    │ • Business       │
│ • I_ProfitCenter │    │ • SOD Checks     │    │   Workplace      │
│ • I_FiscalYear*  │    │                  │    │ • Agent Det.     │
└──────────────────┘    └──────────────────┘    └──────────────────┘
           ▲                       ▲                       ▲
           │                       │                       │
           └───────────────────────┼───────────────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │      Budget Module          │
                    │    (/ZBUDGET/* Objects)     │
                    │                             │
                    │ • Budget Classification     │
                    │ • Budget Planning           │
                    │ • Version Management        │
                    │ • Approval Workflows        │
                    │ • Availability Checks       │
                    │ • Cash Flow Reports         │
                    │                             │
                    │ Extension Framework:        │
                    │ • BAdI Definitions          │
                    │ • Enhancement Spots         │
                    │ • Extension Includes        │
                    └─────────────────────────────┘
```

## Components and Interfaces

### Core Entities

#### 1. Budget Classification (/ZBUDGET/CLASS)

**Purpose**: Manages 4-level budget classification hierarchy (관-항-목-세목)

**Key Fields**:

```abap
@EndUserText.label : '예산 분류'
define table /zbudget/class {
  key client        : mandt not null;
  key class_uuid    : sysuuid_x16 not null;
  class_level       : /zbudget/e_level not null;
  class_code        : /zbudget/e_code not null;
  class_name        : /zbudget/e_name not null;
  parent_uuid       : sysuuid_x16;
  gl_account        : /zbudget/e_glaccount;  // Custom data element based on SAKNR
  chart_of_accounts : /zbudget/e_chartacct;  // Custom data element based on KTOPL
  status            : /zbudget/e_status;

  // Standard administrative fields
  created_by        : syuname;
  created_at        : timestampl;
  changed_by        : syuname;
  changed_at        : timestampl;

  // Extension Include for customer enhancements
  .include          : /zbudget/s_class_ext;
}
```

**Relationships**:

- Self-referencing hierarchy (parent-child)
- Association to SAP released CDS view **I_GLAccountInChartOfAccounts** via gl_account + chart_of_accounts
- Extension include for customer-specific fields

#### 2. Budget Version (/ZBUDGET/VERSION)

**Purpose**: Manages budget planning versions with workflow integration

**Key Fields**:

```abap
@EndUserText.label : '예산 버전'
define table /zbudget/version {
  key client        : mandt not null;
  key version_uuid  : sysuuid_x16 not null;
  version_code      : /zbudget/e_vcode not null;
  version_name      : /zbudget/e_name not null;
  fiscal_year       : /zbudget/e_fiscyear;  // Custom data element based on GJAHR
  company_code      : /zbudget/e_compcode;  // Custom data element based on BUKRS
  status            : /zbudget/e_vstatus;
  workflow_id       : sww_wiid;          // Workflow instance ID
  submitted_at      : timestampl;
  submitted_by      : syuname;
  approved_at       : timestampl;
  approved_by       : syuname;

  // Standard administrative fields
  created_by        : syuname;
  created_at        : timestampl;
  changed_by        : syuname;
  changed_at        : timestampl;

  // Extension Include
  .include          : /zbudget/s_version_ext;
}
```

**Relationships**:

- Composition to Budget Planning Items
- Association to SAP released CDS view **I_CompanyCode** via company_code
- Workflow integration via workflow_id

#### 3. Budget Planning (/ZBUDGET/PLANNING)

**Purpose**: Core budget planning data with SAP standard organizational dimensions

**Key Fields**:

```abap
@EndUserText.label : '예산 편성'
define table /zbudget/planning {
  key client        : mandt not null;
  key planning_uuid : sysuuid_x16 not null;
  version_uuid      : sysuuid_x16 not null;
  class_uuid        : sysuuid_x16 not null;

  // Master Data Keys for CDS View associations
  company_code      : /zbudget/e_compcode not null;
  controlling_area  : /zbudget/e_ctrlarea;      // For I_CostCenter
  cost_center       : /zbudget/e_costcenter;
  profit_center     : /zbudget/e_profitcenter;
  gl_account        : /zbudget/e_glaccount not null;
  chart_of_accounts : /zbudget/e_chartacct not null;
  wbs_element       : /zbudget/e_wbselement;

  // Budget amounts
  planned_amount    : /zbudget/e_amount;
  currency_code     : /zbudget/e_currency;
  fiscal_period     : /zbudget/e_fiscperiod;

  // Execution tracking
  executed_amount   : /zbudget/e_amount;
  reserved_amount   : /zbudget/e_amount;
  available_amount  : /zbudget/e_amount;  // Calculated field

  // Standard administrative fields
  created_by        : syuname;
  created_at        : timestampl;
  changed_by        : syuname;
  changed_at        : timestampl;

  // Extension Include
  .include          : /zbudget/s_planning_ext;
}
```

**Relationships**:

- Association to Budget Version (parent)
- Association to Budget Classification
- Associations to SAP released CDS views:
  - **I_CompanyCode** via company_code
  - **I_CostCenter** via controlling_area + cost_center
  - **I_ProfitCenter** via controlling_area + profit_center
  - **I_GLAccountInChartOfAccounts** via chart_of_accounts + gl_account
  - **I_WBSElement** via wbs_element
- Composition to Period Allocations

#### 4. Budget Group (/ZBUDGET/GROUP)

**Purpose**: Logical grouping of budget items for management

**Key Fields**:

```abap
@EndUserText.label : '예산 그룹'
define table /zbudget/group {
  key client        : mandt not null;
  key group_uuid    : sysuuid_x16 not null;
  group_code        : /zbudget/e_gcode not null;
  group_name        : /zbudget/e_name not null;
  group_type        : /zbudget/e_gtype;
  responsible_user  : syuname;

  // Standard administrative fields
  created_by        : syuname;
  created_at        : timestampl;
  changed_by        : syuname;
  changed_at        : timestampl;

  // Extension Include
  .include          : /zbudget/s_group_ext;
}
```

**Relationships**:

- Composition to Budget Group Items
- BAdI for custom group logic

#### 5. Budget Execution (/ZBUDGET/EXECUTION)

**Purpose**: Tracks budget execution and availability

**Key Fields**:

```abap
@EndUserText.label : '예산 집행'
define table /zbudget/execution {
  key client        : mandt not null;
  key exec_uuid     : sysuuid_x16 not null;
  planning_uuid     : sysuuid_x16 not null;
  execution_amount  : /zbudget/e_amount;
  execution_date    : dats;
  execution_type    : /zbudget/e_etype;
  workflow_id       : sww_wiid;          // Workflow instance ID
  approval_status   : /zbudget/e_astatus;

  // Document reference
  document_number   : belnr_d;           // FI document reference
  fiscal_year       : gjahr;
  posting_date      : budat;

  // Standard administrative fields
  created_by        : syuname;
  created_at        : timestampl;
  changed_by        : syuname;
  changed_at        : timestampl;

  // Extension Include
  .include          : /zbudget/s_exec_ext;
}
```

### CDS View Architecture

#### Interface Views (/ZBUDGET/I\_\*)

**Purpose**: Basic data models with direct SAP standard table associations

```abap
// Example: /ZBUDGET/I_Classification
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '예산 분류 - Interface View'
define view entity /ZBUDGET/I_Classification
  as select from /zbudget/class as Classification

  // Self-referencing hierarchy
  association [0..1] to /ZBUDGET/I_Classification as _Parent
    on Classification.parent_uuid = _Parent.class_uuid
  association [0..*] to /ZBUDGET/I_Classification as _Children
    on $projection.class_uuid = _Children.parent_uuid

  // SAP Released CDS View associations
  association [0..1] to I_GLAccountInChartOfAccounts as _GLAccount
    on  Classification.chart_of_accounts = _GLAccount.ChartOfAccounts
    and Classification.gl_account         = _GLAccount.GLAccount

  association [0..1] to I_GLAccountText as _GLAccountText
    on  Classification.chart_of_accounts = _GLAccountText.ChartOfAccounts
    and Classification.gl_account         = _GLAccountText.GLAccount
    and _GLAccountText.Language           = $session.system_language

{
  key class_uuid        as ClassUuid,
      class_level       as ClassLevel,
      class_code        as ClassCode,
      class_name        as ClassName,
      parent_uuid       as ParentUuid,
      chart_of_accounts as ChartOfAccounts,
      gl_account        as GLAccount,
      status            as Status,

      // Standard fields
      created_by        as CreatedBy,
      created_at        as CreatedAt,
      changed_by        as ChangedBy,
      changed_at        as ChangedAt,

      // Associations
      _Parent,
      _Children,
      _GLAccount,
      _GLAccountText
}
```

#### Root Views (/ZBUDGET/R\_\*)

**Purpose**: Business objects with compositions and business logic

```abap
// Example: /ZBUDGET/R_Version
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '예산 버전 - Root View'
define root view entity /ZBUDGET/R_Version
  as select from /ZBUDGET/I_Version

  // Composition for parent-child relationship
  composition [0..*] of /ZBUDGET/R_Planning as _PlanningItems

  // SAP standard associations
  association [0..1] to I_CompanyCode as _CompanyCode
    on $projection.CompanyCode = _CompanyCode.CompanyCode

{
  key version_uuid    as VersionUuid,
      version_code    as VersionCode,
      version_name    as VersionName,
      fiscal_year     as FiscalYear,
      company_code    as CompanyCode,
      status          as Status,
      workflow_id     as WorkflowId,
      submitted_at    as SubmittedAt,
      submitted_by    as SubmittedBy,
      approved_at     as ApprovedAt,
      approved_by     as ApprovedBy,

      // Virtual elements for calculated fields
      @ObjectModel.virtualElementCalculatedBy: 'ABAP:/ZBUDGET/CL_VE_VERSION'
      cast( 0 as abap.dec(15,2) ) as TotalPlannedAmount,

      @ObjectModel.virtualElementCalculatedBy: 'ABAP:/ZBUDGET/CL_VE_VERSION'
      cast( 0 as abap.int4 )      as TotalItemCount,

      // Standard fields
      created_by      as CreatedBy,
      created_at      as CreatedAt,
      changed_by      as ChangedBy,
      changed_at      as ChangedAt,

      // Associations
      _PlanningItems,
      _CompanyCode
}
```

#### Consumption Views (/ZBUDGET/C\_\*)

**Purpose**: UI projections with Fiori annotations

```abap
// Example: /ZBUDGET/C_Classification
@EndUserText.label: '예산 분류 관리'
@AccessControl.authorizationCheck: #CHECK

@Metadata.allowExtensions: true  // For Metadata Extension separation

@UI.headerInfo: {
  typeName: '예산 분류',
  typeNamePlural: '예산 분류 목록',
  title: { value: 'ClassName' }
}

define root view entity /ZBUDGET/C_Classification
  as projection on /ZBUDGET/R_Classification
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '일반 정보',
      position: 10
    },
    {
      id: 'Hierarchy',
      purpose: #STANDARD,
      type: #LINEITEM_REFERENCE,
      label: '하위 분류',
      position: 20,
      targetElement: '_Children'
    }
  ]

  @UI.hidden: true
  key ClassUuid,

  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  @UI.selectionField: [{ position: 10 }]
  @UI.identification: [{ position: 10 }]
  ClassLevel,

  @UI.lineItem: [{ position: 20, importance: #HIGH }]
  @UI.selectionField: [{ position: 20 }]
  @UI.identification: [{ position: 20 }]
  @Consumption.valueHelpDefinition: [{
    entity: { name: '/ZBUDGET/I_Classification',
              element: 'ClassCode' }
  }]
  ClassCode,

  @UI.lineItem: [{ position: 30, importance: #HIGH }]
  @UI.identification: [{ position: 30 }]
  ClassName,

  @UI.lineItem: [{ position: 40 }]
  @UI.identification: [{ position: 40 }]
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'I_GLAccountStdVH',
              element: 'GLAccount' }
  }]
  GLAccount,

  @UI.lineItem: [{
    position: 50,
    criticality: 'StatusCriticality'  // Traffic light indicator
  }]
  @UI.identification: [{ position: 50 }]
  Status,

  @UI.hidden: true
  StatusCriticality,

  @UI.identification: [{ position: 60 }]
  CreatedBy,

  @UI.identification: [{ position: 70 }]
  CreatedAt,

  @UI.identification: [{ position: 80 }]
  ChangedBy,

  @UI.identification: [{ position: 90 }]
  ChangedAt,

  // Redirected associations
  _Parent      : redirected to /ZBUDGET/C_Classification,
  _Children    : redirected to /ZBUDGET/C_Classification,
  _GLAccountText : redirected to I_GLAccountText
}
```

## Data Models

### Entity Relationship Diagram

```mermaid
erDiagram
    ZBUDGET_CLASS ||--o{ ZBUDGET_CLASS : "parent-child"
    ZBUDGET_CLASS ||--o{ ZBUDGET_PLANNING : "classification"
    ZBUDGET_VERSION ||--o{ ZBUDGET_PLANNING : "version"
    ZBUDGET_PLANNING ||--o{ ZBUDGET_PERIOD : "periods"
    ZBUDGET_PLANNING ||--o{ ZBUDGET_EXECUTION : "execution"
    ZBUDGET_GROUP ||--o{ ZBUDGET_GRP_ITEM : "group-items"

    %% SAP Released CDS View Relations (via associations)
    I_CompanyCode ||--o{ ZBUDGET_VERSION : "company"
    I_CompanyCode ||--o{ ZBUDGET_PLANNING : "company"
    I_CostCenter ||--o{ ZBUDGET_PLANNING : "cost-center"
    I_GLAccountInChartOfAccounts ||--o{ ZBUDGET_PLANNING : "gl-account"
    I_GLAccountInChartOfAccounts ||--o{ ZBUDGET_CLASS : "gl-account"
    I_ProfitCenter ||--o{ ZBUDGET_PLANNING : "profit-center"
    I_WBSElement ||--o{ ZBUDGET_PLANNING : "wbs-element"
```

### Key Data Relationships

1. **Hierarchical Structure**: Budget classifications form a 4-level self-referencing hierarchy
2. **Version Control**: Budget versions contain multiple planning items with draft support
3. **Released CDS View Integration**: Master data accessed only through SAP released CDS Interface Views (I_*)
4. **Workflow Integration**: Workflow instance IDs stored in transactional tables
5. **Extension Framework**: Extension includes in all tables for customer enhancements
6. **Change Document Framework**: All transactional tables integrated with SAP change documents

**Important Note on Master Data Access**:
- All master data (Company Code, Cost Center, GL Account, etc.) is accessed via **SAP released CDS Interface Views**
- No direct table access (T001, CSKS, SKA1, etc.) is allowed in SAP Public Cloud
- Use appropriate join conditions based on CDS view key fields

## SAP Business Workflow Integration

### Workflow Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   SAP Business Workflow                      │
├─────────────────────────────────────────────────────────────┤
│  Workflow Templates                                         │
│  ├── /ZBUDGET/WF_APPROVAL    (Budget Approval)             │
│  ├── /ZBUDGET/WF_CARRYOVER   (Budget Carryover)            │
│  └── /ZBUDGET/WF_EXECUTION   (Budget Execution)            │
├─────────────────────────────────────────────────────────────┤
│  Business Object                                            │
│  └── /ZBUDGET/CL_BO_BUDGET   (Budget BO for Workflow)      │
├─────────────────────────────────────────────────────────────┤
│  Agent Determination                                        │
│  ├── Rule: Determine by Organizational Assignment          │
│  ├── Rule: Determine by Amount Threshold                   │
│  └── Rule: Escalation to Management                        │
├─────────────────────────────────────────────────────────────┤
│  Work Item Management                                       │
│  ├── Create Work Items in SBWP                            │
│  ├── Support Delegation & Substitution                     │
│  ├── Enable Mobile Approval (Fiori My Inbox)              │
│  └── Track Workflow History                               │
└─────────────────────────────────────────────────────────────┘
```

### Workflow Implementation

```abap
// Business Object Interface for Workflow
INTERFACE /zbudget/if_bo_budget.
  METHODS:
    get_budget_details
      RETURNING VALUE(rs_details) TYPE /zbudget/s_budget_details,

    approve
      IMPORTING iv_approver TYPE syuname
                iv_comment  TYPE string
      RAISING   /zbudget/cx_approval_error,

    reject
      IMPORTING iv_approver TYPE syuname
                iv_reason   TYPE string
      RAISING   /zbudget/cx_approval_error.
ENDINTERFACE.

// Workflow Event Triggering
CLASS /zbudget/cl_workflow_trigger.
  PUBLIC SECTION.
    CLASS-METHODS:
      trigger_approval_workflow
        IMPORTING
          iv_version_uuid TYPE sysuuid_x16
        RETURNING
          VALUE(rv_workflow_id) TYPE sww_wiid
        RAISING
          /zbudget/cx_workflow_error.
ENDCLASS.
```

## Authorization Framework

### Authorization Objects

```abap
// Main authorization object for budget classification
AUTHORITY-OBJECT /ZBUDGET/CLS
  WITH FIELDS:
    BUKRS    (Company Code)
    ACTVT    (Activity: 01-Create, 02-Change, 03-Display, 06-Delete)

// Authorization object for budget planning
AUTHORITY-OBJECT /ZBUDGET/PLN
  WITH FIELDS:
    BUKRS    (Company Code)
    KOSTL    (Cost Center)
    ACTVT    (Activity)
    AMOUNT   (Budget Amount Range)

// Authorization object for budget approval
AUTHORITY-OBJECT /ZBUDGET/APR
  WITH FIELDS:
    BUKRS    (Company Code)
    AMOUNT   (Budget Amount Range)
    ACTVT    (Activity: Approve, Reject)
```

### Authorization Check Implementation

```abap
// In CDS View - Declarative Authorization
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '예산 편성'
define view entity /ZBUDGET/R_Planning
  as select from /ZBUDGET/I_Planning
{
  key planning_uuid,
      company_code,
      cost_center,
      planned_amount
}

// DCL (Data Control Language) for Row-level Security
@EndUserText.label: '예산 편성 권한 제어'
@MappingRole: true
define role /ZBUDGET/R_Planning {
  grant select on /ZBUDGET/R_Planning
    where
      ( company_code ) =
        aspect pfcg_auth( /ZBUDGET/PLN, BUKRS, ACTVT = '03' )
    and
      ( cost_center ) =
        aspect pfcg_auth( /ZBUDGET/PLN, KOSTL, ACTVT = '03' );
}
```

## Extension Framework

### BAdI Definitions

```abap
// BAdI for custom validation logic
INTERFACE /zbudget/if_badi_validation.
  METHODS:
    validate_budget_planning
      IMPORTING
        is_planning TYPE /zbudget/s_planning
      EXPORTING
        et_messages TYPE bapiret2_t
      CHANGING
        cv_valid    TYPE abap_bool.
ENDINTERFACE.

// BAdI for custom calculation logic
INTERFACE /zbudget/if_badi_calculation.
  METHODS:
    calculate_availability
      IMPORTING
        iv_planning_uuid TYPE sysuuid_x16
      RETURNING
        VALUE(rv_available) TYPE /zbudget/e_amount.
ENDINTERFACE.
```

### Enhancement Spots

```abap
// Enhancement spot definition
ENHANCEMENT-SPOT /zbudget/es_budget_planning.

  // Enhancement point for before save
  ENHANCEMENT-POINT /zbudget/ep_before_save
    SPOTS /zbudget/es_budget_planning.

  // Enhancement point for after save
  ENHANCEMENT-POINT /zbudget/ep_after_save
    SPOTS /zbudget/es_budget_planning.

ENDENHANCEMENT-SPOT.
```

### Extension Includes

```abap
// Structure for table extensions
@EndUserText.label: '예산 분류 확장 필드'
define structure /zbudget/s_class_ext {
  // Customer-specific fields can be added here
  // without modifying the core table structure
  customer_field_1 : char30;
  customer_field_2 : char30;
}
```

## Error Handling

### Exception Classes

```abap
// Base exception class
CLASS /zbudget/cx_budget_error DEFINITION
  PUBLIC
  INHERITING FROM cx_static_check
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_t100_message.

    CONSTANTS:
      BEGIN OF /zbudget/cx_budget_error,
        msgid TYPE symsgid VALUE '/ZBUDGET/MSG',
        msgno TYPE symsgno VALUE '001',
        attr1 TYPE scx_attrname VALUE 'MSGV1',
        attr2 TYPE scx_attrname VALUE 'MSGV2',
        attr3 TYPE scx_attrname VALUE 'MSGV3',
        attr4 TYPE scx_attrname VALUE 'MSGV4',
      END OF /zbudget/cx_budget_error.

    METHODS constructor
      IMPORTING
        textid   LIKE if_t100_message=>t100key OPTIONAL
        previous LIKE previous OPTIONAL
        msgv1    TYPE symsgv OPTIONAL
        msgv2    TYPE symsgv OPTIONAL
        msgv3    TYPE symsgv OPTIONAL
        msgv4    TYPE symsgv OPTIONAL.

  PRIVATE SECTION.
    DATA msgv1 TYPE symsgv.
    DATA msgv2 TYPE symsgv.
    DATA msgv3 TYPE symsgv.
    DATA msgv4 TYPE symsgv.
ENDCLASS.
```

### Message Classes

```abap
// Message class: /ZBUDGET/MSG
// 001: 예산 분류 코드 &1이(가) 이미 존재합니다.
// 002: 예산 금액 &1이(가) 유효하지 않습니다.
// 003: 승인 권한이 없습니다.
// 004: 마스터 데이터 &1을(를) 찾을 수 없습니다.
// 005: 워크플로우 &1 생성에 실패했습니다.
```

## Testing Strategy

### ABAP Unit Testing

```abap
// Test class for budget classification
CLASS ltc_budget_classification DEFINITION FOR TESTING
  DURATION SHORT
  RISK LEVEL HARMLESS.

  PRIVATE SECTION.
    DATA:
      mo_cut         TYPE REF TO /zbudget/cl_classification,
      mo_cds_test    TYPE REF TO if_cds_test_environment,
      mt_test_data   TYPE STANDARD TABLE OF /zbudget/class.

    METHODS:
      setup,
      teardown,
      test_create_classification FOR TESTING,
      test_hierarchy_validation FOR TESTING,
      test_duplicate_code_check FOR TESTING,
      test_authorization_check FOR TESTING.
ENDCLASS.
```

## SAP Fiori Launchpad Integration

### Tile Configuration

```javascript
// Fiori Launchpad Configuration
{
  "tileType": "sap.ushell.StaticTile",
  "properties": {
    "chipId": "catalogTile_1",
    "title": "예산 분류 관리",
    "subtitle": "Budget Classification",
    "icon": "sap-icon://tree",
    "targetURL": "#BudgetClassification-manage"
  }
}
```

### Intent Navigation

```javascript
// Semantic Object: BudgetClassification
// Actions: manage, display, create

{
  "semanticObject": "BudgetClassification",
  "action": "manage",
  "title": "예산 분류 관리"
}
```

## Performance Optimization

### HANA-Specific Features

```abap
// Analytical CDS View with Aggregation
@Analytics.dataCategory: #CUBE
@Analytics.internalName: #LOCAL
define view /ZBUDGET/C_AnalyticalPlanning
  as select from /ZBUDGET/I_Planning
{
  @Analytics.dimension: true
  company_code,

  @Analytics.dimension: true
  cost_center,

  @Analytics.dimension: true
  fiscal_year,

  @Aggregation.default: #SUM
  @Semantics.amount.currencyCode: 'currency_code'
  planned_amount,

  @Aggregation.default: #SUM
  @Semantics.amount.currencyCode: 'currency_code'
  executed_amount,

  @Semantics.currencyCode: true
  currency_code
}
```

## Implementation Considerations

### SAP Public Cloud Best Practices

1. **Namespace Usage**: All custom objects use /ZBUDGET/ namespace
2. **SAP Standard Reuse**: Maximum reuse of SAP standard objects and patterns
3. **Extension Framework**: BAdIs and Enhancement Spots for customer extensions
4. **Workflow Integration**: SAP Business Workflow for approval processes
5. **Authorization**: SAP standard authorization framework with custom auth objects
6. **Performance**: HANA-optimized CDS views with analytical annotations
7. **Upgrade Compatibility**: No modifications to SAP standard objects
8. **Change Documents**: SAP standard change document framework for audit trail

### Security Considerations

1. **SAP GRC Integration**: SOD check integration points
2. **Authorization Objects**: Row-level security through DCL
3. **Workflow Security**: Agent determination with authorization checks
4. **Audit Logging**: SAP Security Audit Log integration
5. **Data Privacy**: Field-level encryption for sensitive data

### Scalability Design

1. **HANA Optimization**: CDS views optimized for HANA database
2. **Partitioning**: Large tables partitioned by fiscal year
3. **Archiving**: SAP ILM integration for data archiving
4. **Background Processing**: Parallel processing for batch operations
5. **Caching**: Application buffer for frequently accessed data
