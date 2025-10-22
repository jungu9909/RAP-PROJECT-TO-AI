# Design Document

## Overview

This document outlines the comprehensive design for the Budget Management System implemented using SAP BTP RAP (RESTful ABAP Programming). The system provides a complete budget lifecycle management solution with 4-level classification hierarchy, version control, approval workflows, and seamless integration with Common, Authority, and Master Data modules.

The design follows SAP RAP 3-layer architecture (Interface → Root → Consumption views) and implements draft-enabled entities for optimal user experience with temporary save capabilities.

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Budget Management System                      │
├─────────────────────────────────────────────────────────────────┤
│  Fiori Elements UI Layer                                        │
│  ├── Budget Classification Management                           │
│  ├── Budget Planning & Version Control                         │
│  ├── Budget Availability Dashboard                             │
│  ├── Approval Workflow Management                              │
│  └── Cash Flow Reporting                                       │
├─────────────────────────────────────────────────────────────────┤
│  SAP RAP Business Logic Layer                                   │
│  ├── Behavior Definitions (CRUD + Validations)                 │
│  ├── Behavior Implementations (Business Logic)                 │
│  ├── Actions (Approval, Sync, Upload, Carryover)              │
│  └── Determinations (Auto-calculations, Status updates)        │
├─────────────────────────────────────────────────────────────────┤
│  CDS View Layer (3-Layer Architecture)                         │
│  ├── Consumption Views (ZC_*) - UI Projections                │
│  ├── Root Views (ZR_*) - Business Objects                     │
│  └── Interface Views (ZI_*) - Data Models                     │
├─────────────────────────────────────────────────────────────────┤
│  Database Layer                                                 │
│  ├── Budget Tables (ZEA_BUDG_*)                               │
│  ├── Draft Tables (*_D)                                       │
│  └── Foreign Key Relations to Other Modules                    │
└─────────────────────────────────────────────────────────────────┘
```

### Module Integration Architecture

```
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│   Common Module  │    │ Authority Module │    │Master Data Module│
│                  │    │                  │    │                  │
│ • Common Codes   │◄──►│ • Role-based     │◄──►│ • Company Codes  │
│ • System Settings│    │   Access Control │    │ • Cost Centers   │
│ • Audit Logging  │    │ • SOD Validation │    │ • GL Accounts    │
│ • File Management│    │ • Approval Roles │    │ • Profit Centers │
│ • Fiscal Years   │    │                  │    │ • WBS Elements   │
└──────────────────┘    └──────────────────┘    └──────────────────┘
           ▲                       ▲                       ▲
           │                       │                       │
           └───────────────────────┼───────────────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │      Budget Module          │
                    │                             │
                    │ • Budget Classification     │
                    │ • Budget Planning           │
                    │ • Version Management        │
                    │ • Approval Workflows        │
                    │ • Availability Checks       │
                    │ • Cash Flow Reports         │
                    └─────────────────────────────┘
```

## Components and Interfaces

### Core Entities

#### 1. Budget Classification (ZEA_BUDG_CLASS)

**Purpose**: Manages 4-level budget classification hierarchy (관-항-목-세목)

**Key Fields**:

- `class_id` (UUID): Primary key
- `class_level` (INT1): Hierarchy level (1-4)
- `class_code` (CHAR20): Classification code
- `class_name` (CHAR100): Classification name
- `parent_id` (UUID): Parent classification reference
- `gl_account_id` (UUID): GL account linkage (level 4 only)
- `status_code_id` (UUID): Status from Common_System

**Relationships**:

- Self-referencing hierarchy (parent-child)
- Association to Master_Data_System GL accounts
- Association to Common_System status codes

#### 2. Budget Version (ZEA_BUDG_VER)

**Purpose**: Manages budget planning versions with approval workflow

**Key Fields**:

- `version_id` (UUID): Primary key
- `version_code` (CHAR20): Version identifier
- `version_name` (CHAR100): Version description
- `fiscal_year` (GJAHR): Fiscal year
- `company_code_id` (UUID): Company code reference
- `status_code_id` (UUID): Version status
- `submitted_at` (TIMESTAMPL): Submission timestamp
- `submitted_by` (SYUNAME): Submitter

**Relationships**:

- Composition to Budget Planning Items
- Association to Master_Data_System company codes
- Association to Common_System status codes

#### 3. Budget Planning (ZEA_BUDG_PLAN)

**Purpose**: Core budget planning data with organizational dimensions

**Key Fields**:

- `plan_id` (UUID): Primary key
- `version_id` (UUID): Budget version reference
- `class_id` (UUID): Budget classification reference
- `company_code_id` (UUID): Company code reference
- `cost_center_id` (UUID): Cost center reference
- `profit_center_id` (UUID): Profit center reference
- `gl_account_id` (UUID): GL account reference
- `wbs_element_id` (UUID): WBS element reference
- `planned_amount` (CURR15,2): Planned budget amount
- `currency_code` (CUKY): Currency
- `fiscal_period` (POPER): Fiscal period

**Relationships**:

- Association to Budget Version (parent)
- Association to Budget Classification
- Association to all Master_Data_System entities
- Composition to Period Allocations

#### 4. Budget Group (ZEA_BUDG_GRP)

**Purpose**: Logical grouping of budget items for management

**Key Fields**:

- `group_id` (UUID): Primary key
- `group_code` (CHAR20): Group identifier
- `group_name` (CHAR100): Group description
- `group_type_code_id` (UUID): Group type from Common_System
- `responsible_user` (SYUNAME): Responsible person

**Relationships**:

- Composition to Budget Group Items
- Association to Common_System group types

#### 5. Budget Execution (ZEA_BUDG_EXEC)

**Purpose**: Tracks budget execution and availability

**Key Fields**:

- `execution_id` (UUID): Primary key
- `plan_id` (UUID): Budget planning reference
- `execution_amount` (CURR15,2): Executed amount
- `execution_date` (DATS): Execution date
- `execution_type_code_id` (UUID): Execution type
- `approval_status_code_id` (UUID): Approval status

### CDS View Architecture

#### Interface Views (ZI\_\*)

**Purpose**: Basic data models without business logic

```abap
// Example: ZI_BudgetClassification
define view entity ZI_BudgetClassification
  as select from zea_budg_class as Classification
  association [0..1] to ZI_BudgetClassification as _Parent
    on Classification.parent_id = _Parent.class_id
  association [0..*] to ZI_BudgetClassification as _Children
    on $projection.class_id = _Children.parent_id
  association [0..1] to ZI_GLAccount as _GLAccount
    on Classification.gl_account_id = _GLAccount.gl_account_id
  association [0..1] to ZI_CommonCode as _Status
    on Classification.status_code_id = _Status.code_id
{
  key class_id,
      class_level,
      class_code,
      class_name,
      parent_id,
      gl_account_id,
      status_code_id,

      // Associations
      _Parent,
      _Children,
      _GLAccount,
      _Status
}
```

#### Root Views (ZR\_\*)

**Purpose**: Business objects with compositions and business logic

```abap
// Example: ZR_BudgetVersion
define root view entity ZR_BudgetVersion
  as select from ZI_BudgetVersion
  composition [0..*] of ZR_BudgetPlanning as _PlanningItems
  association [0..1] to ZI_CompanyCode as _CompanyCode
    on $projection.company_code_id = _CompanyCode.company_code_id
{
  key version_id,
      version_code,
      version_name,
      fiscal_year,
      company_code_id,
      status_code_id,
      submitted_at,
      submitted_by,

      // Compositions
      _PlanningItems,

      // Associations
      _CompanyCode
}
```

#### Consumption Views (ZC\_\*)

**Purpose**: UI projections with annotations

```abap
// Example: ZC_BudgetClassification
@UI: {
  headerInfo: {
    typeName: '예산 분류',
    typeNamePlural: '예산 분류 목록'
  }
}
define root view entity ZC_BudgetClassification
  as projection on ZR_BudgetClassification
{
  @UI.facet: [{
    id: 'GeneralInfo',
    type: #COLLECTION,
    label: '일반 정보'
  }]

  @UI.lineItem: [{ position: 10 }]
  @UI.identification: [{ position: 10 }]
  key class_id,

  @UI.lineItem: [{ position: 20 }]
  @UI.identification: [{ position: 20 }]
  class_code,

  @UI.lineItem: [{ position: 30 }]
  @UI.identification: [{ position: 30 }]
  class_name,

  // Redirected associations
  _Parent : redirected to ZC_BudgetClassification,
  _Children : redirected to ZC_BudgetClassification,
  _GLAccount : redirected to ZC_GLAccount,
  _Status : redirected to ZC_CommonCode
}
```

## Data Models

### Entity Relationship Diagram

```mermaid
erDiagram
    ZEA_BUDG_CLASS ||--o{ ZEA_BUDG_CLASS : "parent-child"
    ZEA_BUDG_CLASS ||--o{ ZEA_BUDG_PLAN : "classification"
    ZEA_BUDG_VER ||--o{ ZEA_BUDG_PLAN : "version"
    ZEA_BUDG_PLAN ||--o{ ZEA_BUDG_PERIOD : "periods"
    ZEA_BUDG_PLAN ||--o{ ZEA_BUDG_EXEC : "execution"
    ZEA_BUDG_GRP ||--o{ ZEA_BUDG_GRP_ITEM : "group-items"

    %% Master Data Relations
    ZEA_COMPANY_CODE ||--o{ ZEA_BUDG_VER : "company"
    ZEA_COMPANY_CODE ||--o{ ZEA_BUDG_PLAN : "company"
    ZEA_COST_CENTER ||--o{ ZEA_BUDG_PLAN : "cost-center"
    ZEA_GL_ACCOUNT ||--o{ ZEA_BUDG_PLAN : "gl-account"
    ZEA_GL_ACCOUNT ||--o{ ZEA_BUDG_CLASS : "gl-account"
    ZEA_PROFIT_CENTER ||--o{ ZEA_BUDG_PLAN : "profit-center"
    ZEA_WBS_ELEMENT ||--o{ ZEA_BUDG_PLAN : "wbs-element"

    %% Common Module Relations
    ZEA_CODE ||--o{ ZEA_BUDG_CLASS : "status"
    ZEA_CODE ||--o{ ZEA_BUDG_VER : "status"
    ZEA_CODE ||--o{ ZEA_BUDG_EXEC : "type"
    ZEA_CODE ||--o{ ZEA_BUDG_GRP : "type"
```

### Key Data Relationships

1. **Hierarchical Structure**: Budget classifications form a 4-level self-referencing hierarchy
2. **Version Control**: Budget versions contain multiple planning items with draft support
3. **Master Data Integration**: All organizational dimensions reference master data entities
4. **Common Code Usage**: Status, types, and categories use common code framework
5. **Audit Trail**: All changes tracked through common audit logging system

## Error Handling

### Validation Framework

#### 1. Business Validations

```abap
// Budget Classification Validations
validation validateParentClassification on save
{
  field parent_id;
}

validation validateClassificationLevel on save
{
  field class_level;
}

validation validateUniqueClassCode on save
{
  field class_code;
}

// Budget Planning Validations
validation validateBudgetAmount on save
{
  field planned_amount;
}

validation validateMasterDataReferences on save
{
  field company_code_id, cost_center_id, gl_account_id;
}

validation validateFiscalPeriod on save
{
  field fiscal_period;
}
```

#### 2. Authority Validations

```abap
validation validateBudgetPermissions on save
{
  // Check user permissions through Authority_System
}

validation validateApprovalAuthority on save
{
  // Validate approval permissions for workflow actions
}
```

#### 3. Data Integrity Validations

```abap
validation validateMasterDataSync on save
{
  // Ensure master data is synchronized and valid
}

validation validateCommonCodeReferences on save
{
  // Validate all common code references exist
}
```

### Error Message Framework

#### Message Classes

- **ZBUDG_CLASS**: Budget classification messages
- **ZBUDG_PLAN**: Budget planning messages
- **ZBUDG_APPR**: Approval workflow messages
- **ZBUDG_EXEC**: Budget execution messages

#### Sample Error Messages

```abap
// Korean error messages
MESSAGE e001(zbudg_class) WITH lv_class_code.
"예산 분류 코드 &1이(가) 이미 존재합니다."

MESSAGE e002(zbudg_plan) WITH lv_amount.
"예산 금액 &1이(가) 유효하지 않습니다."

MESSAGE e003(zbudg_appr).
"승인 권한이 없습니다."
```

## Testing Strategy

### Unit Testing Approach

#### 1. CDS View Testing

```abap
CLASS ltc_budget_classification_view DEFINITION FOR TESTING.
  PRIVATE SECTION.
    METHODS: test_hierarchy_structure,
             test_master_data_associations,
             test_common_code_integration.
ENDCLASS.
```

#### 2. Behavior Testing

```abap
CLASS ltc_budget_planning_behavior DEFINITION FOR TESTING.
  PRIVATE SECTION.
    METHODS: test_create_budget_plan,
             test_validate_amounts,
             test_approval_workflow,
             test_draft_functionality.
ENDCLASS.
```

#### 3. Integration Testing

```abap
CLASS ltc_module_integration DEFINITION FOR TESTING.
  PRIVATE SECTION.
    METHODS: test_master_data_integration,
             test_authority_integration,
             test_common_module_integration.
ENDCLASS.
```

### Test Data Management

#### Test Data Setup

```abap
CLASS lcl_test_data_setup DEFINITION.
  PUBLIC SECTION.
    METHODS: setup_budget_classifications,
             setup_master_data_references,
             setup_common_codes,
             setup_user_permissions.
ENDCLASS.
```

### Performance Testing

#### Load Testing Scenarios

1. **Large Dataset Handling**: Test with 100,000+ budget planning records
2. **Concurrent User Access**: Simulate 50+ simultaneous users
3. **Complex Hierarchy Navigation**: Test 4-level classification tree performance
4. **Approval Workflow Load**: Test multiple parallel approval processes

#### Performance Benchmarks

- Budget classification tree loading: < 2 seconds
- Budget planning list (1000 records): < 3 seconds
- Budget availability calculation: < 500ms
- Excel upload (1000 records): < 10 seconds
- Approval workflow processing: < 1 second per step

### Automated Testing Pipeline

#### CI/CD Integration

```yaml
# Example pipeline configuration
test_stages:
  - unit_tests:
      - cds_view_tests
      - behavior_tests
      - validation_tests
  - integration_tests:
      - module_integration
      - master_data_sync
      - authority_checks
  - performance_tests:
      - load_testing
      - stress_testing
  - ui_tests:
      - fiori_elements_tests
      - user_journey_tests
```

## Implementation Considerations

### SAP RAP Best Practices

1. **3-Layer Architecture**: Strict separation of Interface, Root, and Consumption views
2. **Draft Enablement**: All transactional entities support draft for better UX
3. **Managed Implementation**: Use managed approach for automatic key generation
4. **Korean Localization**: All UI labels and messages in Korean
5. **Performance Optimization**: Proper indexing and view optimization

### Security Considerations

1. **Role-Based Access**: Integration with Authority_System for permission checks
2. **Data Encryption**: Sensitive budget data encrypted at rest
3. **Audit Logging**: Complete audit trail through Common_System
4. **Input Validation**: Comprehensive validation against injection attacks
5. **SOD Compliance**: Separation of duties validation for approval workflows

### Scalability Design

1. **Partitioning Strategy**: Budget data partitioned by fiscal year
2. **Archiving**: Automated archiving of old budget versions
3. **Caching**: Strategic caching of master data and common codes
4. **Batch Processing**: Efficient batch processing for large data operations
5. **Background Jobs**: Automated processes for maintenance and reporting
