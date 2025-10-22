# 예산 전자결재 모듈 설계 문서

## 개요

본 문서는 SAP RAP(RESTful ABAP Programming) 기반 예산 전자결재 모듈의 설계를 정의합니다. 5단계 전자결재 프로세스(예산증액 → 예산사용 → 지급요청 → 지출결의 → 자금집행)를 통해 체계적인 예산 통제를 제공하며, SAP RAP의 3계층 아키텍처와 Draft 기능을 활용하여 최적의 사용자 경험을 제공합니다.

### 설계 원칙

1. **SAP RAP 3계층 아키텍처**: Interface View → Root View → Consumption View 구조
2. **Draft-enabled 엔티티**: 임시저장 및 단계별 편집 지원
3. **상태머신 기반 워크플로우**: 명확한 상태 전환 규칙으로 무결성 보장
4. **모듈 간 연동**: Common, Authority, Master Data, Budget 모듈과의 긴밀한 통합
5. **성능 목표**: 결재선 생성 2초, 결재 처리 1초, 예산 검증 500ms 이내
6. **확장성**: 동시 100건 결재 처리, 월 5만 건 문서 처리 지원

## 아키텍처

### 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────────────┐
│                SAP RAP 예산 전자결재 시스템                        │
├─────────────────────────────────────────────────────────────────┤
│  Fiori Elements UI Layer                                        │
│  ├── 예산 증액 신청 (Budget Increase Request)                    │
│  ├── 예산 사용 신청 (Budget Usage Request)                       │
│  ├── 지급 요청 (Payment Request)                                │
│  ├── 지출 결의 (Expenditure Resolution)                         │
│  ├── 자금 집행 (Fund Execution)                                 │
│  ├── 결재 대기함 (Approval Inbox)                               │
│  └── 프로세스 추적 (Process Tracking)                           │
├─────────────────────────────────────────────────────────────────┤
│  SAP RAP Business Logic Layer                                   │
│  ├── Behavior Definitions (CRUD + Draft + Validations)         │
│  ├── Behavior Implementations (Workflow Logic)                 │
│  ├── Actions (Submit, Approve, Reject, NextStage)              │
│  ├── Determinations (Auto-calculations, Status updates)        │
│  └── Validations (Budget availability, Authority checks)       │
├─────────────────────────────────────────────────────────────────┤
│  CDS View Layer (3-Layer Architecture)                         │
│  ├── Consumption Views (ZC_*) - UI Projections                │
│  ├── Root Views (ZR_*) - Business Objects with Compositions    │
│  └── Interface Views (ZI_*) - Data Models with Associations    │
├─────────────────────────────────────────────────────────────────┤
│  Database Layer                                                 │
│  ├── Approval Tables (ZEA_APPR_*)                             │
│  ├── Draft Tables (*_D) - SAP RAP Generated                   │
│  └── Foreign Key Relations to Other Modules                    │
└─────────────────────────────────────────────────────────────────┘
```

### 모듈 연동 아키텍처

```mermaid
graph TB
    subgraph "External Modules"
        Common[Common Module<br/>- 공통코드<br/>- 감사로그<br/>- 파일관리]
        Authority[Authority Module<br/>- 역할기반 접근제어<br/>- 결재선 정책<br/>- SOD 검증]
        MasterData[Master Data Module<br/>- Company Code<br/>- Cost Center<br/>- GL Account<br/>- Profit Center<br/>- WBS Element]
        Budget[Budget Module<br/>- 예산 분류<br/>- 예산 가용성<br/>- 예산 예약/확정]
    end

    subgraph "Budget Approval Module"
        UI[Fiori Elements UI]
        BehaviorDef[Behavior Definitions]
        BehaviorImpl[Behavior Implementations]
        CDS[CDS Views]
        DB[Database Tables]
    end

    UI --> BehaviorDef
    BehaviorDef --> BehaviorImpl
    BehaviorImpl --> CDS
    CDS --> DB

    BehaviorImpl --> Common
    BehaviorImpl --> Authority
    BehaviorImpl --> MasterData
    BehaviorImpl --> Budget
```

## 데이터 모델

### ERD

```mermaid
erDiagram
    ZEA_APPR_HDR ||--o{ ZEA_APPR_LINE : contains
    ZEA_APPR_HDR ||--o{ ZEA_APPR_FLOW : has
    ZEA_APPR_HDR ||--o{ ZEA_APPR_HIST : tracks
    ZEA_APPR_HDR }o--o| ZEA_APPR_HDR : parent_child
    ZEA_APPR_HDR ||--o{ ZEA_APPR_ATTACH : has_attachments
    ZEA_APPR_FLOW }o--|| AUTH_USERS : approver
    ZEA_APPR_FLOW }o--o| AUTH_USERS : delegate

    ZEA_APPR_HDR {
        uuid doc_id PK
        char doc_type
        char status
        char doc_number
        string title
        uuid parent_doc_id FK
        int stage_no
        uuid organization_id FK
        uuid cost_center_id FK
        uuid gl_account_id FK
        uuid profit_center_id FK
        uuid wbs_element_id FK
        uuid budget_class_id FK
        curr total_amount
        curr vat_amount
        char currency_code
        uuid budget_reservation_id
        uuid budget_execution_id
        string reason
        date request_date
        date due_date
        uuid created_by FK
        timestamptz created_at
        uuid updated_by FK
        timestamptz updated_at
        boolean is_draft
    }

    ZEA_APPR_LINE {
        uuid line_id PK
        uuid doc_id FK
        int line_no
        string description
        quan quantity
        curr unit_price
        curr line_amount
        curr vat_amount
        uuid cost_center_id FK
        uuid gl_account_id FK
        uuid wbs_element_id FK
        string remarks
    }

    ZEA_APPR_FLOW {
        uuid flow_id PK
        uuid doc_id FK
        int step_no
        uuid approver_id FK
        uuid delegate_id FK
        char status
        timestamptz decided_at
        string comment
        string rejection_reason
        timestamptz created_at
    }

    ZEA_APPR_HIST {
        uuid hist_id PK
        uuid doc_id FK
        char action_type
        uuid actor_id FK
        timestamptz action_at
        string old_status
        string new_status
        string comment
        string payload
        boolean immutable
    }

    ZEA_APPR_ATTACH {
        uuid attach_id PK
        uuid doc_id FK
        string file_name
        string file_type
        int file_size
        string file_path
        uuid uploaded_by FK
        timestamptz uploaded_at
    }
```

### 데이터베이스 스키마

#### 1. 전자결재 문서 헤더 (ZEA_APPR_HDR)

```abap
@EndUserText.label : '전자결재 문서 헤더'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define table zea_appr_hdr {
  key client            : mandt not null;
  key doc_id            : sysuuid_x16 not null;
  doc_type              : char10 not null;
  status                : char20 not null;
  doc_number            : char20 not null;
  title                 : char200 not null;
  parent_doc_id         : sysuuid_x16;
  stage_no              : int1 not null;
  organization_id       : sysuuid_x16 not null;
  cost_center_id        : sysuuid_x16;
  gl_account_id         : sysuuid_x16;
  profit_center_id      : sysuuid_x16;
  wbs_element_id        : sysuuid_x16;
  budget_class_id       : sysuuid_x16 not null;
  total_amount          : curr23_4 not null;
  vat_amount            : curr23_4;
  currency_code         : waers not null;
  budget_reservation_id : sysuuid_x16;
  budget_execution_id   : sysuuid_x16;
  reason                : char500;
  request_date          : dats not null;
  due_date              : dats;
  created_by            : sysuuid_x16 not null;
  created_at            : timestampl not null;
  updated_by            : sysuuid_x16 not null;
  updated_at            : timestampl not null;
  is_draft              : abap_boolean not null;
}
```

#### 2. 전자결재 문서 라인 (ZEA_APPR_LINE)

```abap
@EndUserText.label : '전자결재 문서 라인'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define table zea_appr_line {
  key client         : mandt not null;
  key line_id        : sysuuid_x16 not null;
  doc_id             : sysuuid_x16 not null;
  line_no            : int4 not null;
  description        : char500 not null;
  quantity           : quan13_3;
  unit_price         : curr23_4;
  line_amount        : curr23_4 not null;
  vat_amount         : curr23_4;
  cost_center_id     : sysuuid_x16;
  gl_account_id      : sysuuid_x16;
  wbs_element_id     : sysuuid_x16;
  remarks            : char1000;
}
```

#### 3. 결재선 정보 (ZEA_APPR_FLOW)

```abap
@EndUserText.label : '결재선 정보'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define table zea_appr_flow {
  key client          : mandt not null;
  key flow_id         : sysuuid_x16 not null;
  doc_id              : sysuuid_x16 not null;
  step_no             : int1 not null;
  approver_id         : sysuuid_x16 not null;
  delegate_id         : sysuuid_x16;
  status              : char20 not null;
  decided_at          : timestampl;
  comment             : char1000;
  rejection_reason    : char1000;
  created_at          : timestampl not null;
}
```

#### 4. 결재 이력 (ZEA_APPR_HIST)

```abap
@EndUserText.label : '결재 이력'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define table zea_appr_hist {
  key client      : mandt not null;
  key hist_id     : sysuuid_x16 not null;
  doc_id          : sysuuid_x16 not null;
  action_type     : char20 not null;
  actor_id        : sysuuid_x16 not null;
  action_at       : timestampl not null;
  old_status      : char20;
  new_status      : char20;
  comment         : char1000;
  payload         : string;
  immutable       : abap_boolean not null;
}
```

## CDS View 설계

### Interface Views (ZI\_\*)

#### 1. ZI_APPR_HDR (전자결재 문서 헤더 Interface View)

```abap
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '전자결재 문서 헤더 - Interface View'
define view entity ZI_APPR_HDR
  as select from zea_appr_hdr as ApprovalHeader
  association [0..1] to ZI_APPR_HDR        as _ParentDocument    on $projection.ParentDocId = _ParentDocument.DocId
  association [0..*] to ZI_APPR_HDR        as _ChildDocuments    on $projection.DocId = _ChildDocuments.ParentDocId
  association [0..*] to ZI_APPR_LINE       as _ApprovalLines     on $projection.DocId = _ApprovalLines.DocId
  association [0..*] to ZI_APPR_FLOW       as _ApprovalFlow      on $projection.DocId = _ApprovalFlow.DocId
  association [0..*] to ZI_APPR_HIST       as _ApprovalHistory   on $projection.DocId = _ApprovalHistory.DocId
  association [0..*] to ZI_APPR_ATTACH     as _Attachments       on $projection.DocId = _Attachments.DocId

  // Master Data Associations
  association [0..1] to ZI_ORGANIZATION    as _Organization      on $projection.OrganizationId = _Organization.OrganizationId
  association [0..1] to ZI_COSTCENTER      as _CostCenter        on $projection.CostCenterId = _CostCenter.CostCenterId
  association [0..1] to ZI_GLACCOUNT       as _GLAccount         on $projection.GLAccountId = _GLAccount.GLAccountId
  association [0..1] to ZI_PROFITCENTER    as _ProfitCenter      on $projection.ProfitCenterId = _ProfitCenter.ProfitCenterId
  association [0..1] to ZI_WBSELEMENT      as _WBSElement        on $projection.WBSElementId = _WBSElement.WBSElementId
  association [0..1] to ZI_BUDG_CLASS      as _BudgetClass       on $projection.BudgetClassId = _BudgetClass.ClassId

  // Common System Associations
  association [0..1] to ZI_USER            as _CreatedByUser     on $projection.CreatedBy = _CreatedByUser.UserId
  association [0..1] to ZI_USER            as _UpdatedByUser     on $projection.UpdatedBy = _UpdatedByUser.UserId
{
  key ApprovalHeader.doc_id              as DocId,
      ApprovalHeader.doc_type            as DocType,
      ApprovalHeader.status              as Status,
      ApprovalHeader.doc_number          as DocNumber,
      ApprovalHeader.title               as Title,
      ApprovalHeader.parent_doc_id       as ParentDocId,
      ApprovalHeader.stage_no            as StageNo,
      ApprovalHeader.organization_id     as OrganizationId,
      ApprovalHeader.cost_center_id      as CostCenterId,
      ApprovalHeader.gl_account_id       as GLAccountId,
      ApprovalHeader.profit_center_id    as ProfitCenterId,
      ApprovalHeader.wbs_element_id      as WBSElementId,
      ApprovalHeader.budget_class_id     as BudgetClassId,

      @Semantics.amount.currencyCode: 'CurrencyCode'
      ApprovalHeader.total_amount        as TotalAmount,

      @Semantics.amount.currencyCode: 'CurrencyCode'
      ApprovalHeader.vat_amount          as VATAmount,

      ApprovalHeader.currency_code       as CurrencyCode,
      ApprovalHeader.budget_reservation_id as BudgetReservationId,
      ApprovalHeader.budget_execution_id as BudgetExecutionId,
      ApprovalHeader.reason              as Reason,
      ApprovalHeader.request_date        as RequestDate,
      ApprovalHeader.due_date            as DueDate,
      ApprovalHeader.created_by          as CreatedBy,
      ApprovalHeader.created_at          as CreatedAt,
      ApprovalHeader.updated_by          as UpdatedBy,
      ApprovalHeader.updated_at          as UpdatedAt,
      ApprovalHeader.is_draft            as IsDraft,

      // Calculated Fields
      case ApprovalHeader.status
        when 'DRAFT' then 1
        when 'SUBMITTED' then 2
        when 'UNDER_REVIEW' then 3
        when 'APPROVED' then 4
        when 'REJECTED' then 5
        when 'NEXT_STAGE' then 6
        when 'COMPLETED' then 7
        else 0
      end                                as StatusCriticality,

      // Associations
      _ParentDocument,
      _ChildDocuments,
      _ApprovalLines,
      _ApprovalFlow,
      _ApprovalHistory,
      _Attachments,
      _Organization,
      _CostCenter,
      _GLAccount,
      _ProfitCenter,
      _WBSElement,
      _BudgetClass,
      _CreatedByUser,
      _UpdatedByUser
}
```

#### 2. ZI_APPR_LINE (전자결재 문서 라인 Interface View)

```abap
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '전자결재 문서 라인 - Interface View'
define view entity ZI_APPR_LINE
  as select from zea_appr_line as ApprovalLine
  association        to parent ZI_APPR_HDR as _ApprovalHeader on $projection.DocId = _ApprovalHeader.DocId
  association [0..1] to ZI_COSTCENTER      as _CostCenter    on $projection.CostCenterId = _CostCenter.CostCenterId
  association [0..1] to ZI_GLACCOUNT       as _GLAccount     on $projection.GLAccountId = _GLAccount.GLAccountId
  association [0..1] to ZI_WBSELEMENT      as _WBSElement    on $projection.WBSElementId = _WBSElement.WBSElementId
{
  key ApprovalLine.line_id           as LineId,
      ApprovalLine.doc_id            as DocId,
      ApprovalLine.line_no           as LineNo,
      ApprovalLine.description       as Description,

      @Semantics.quantity.unitOfMeasure: 'BaseUnit'
      ApprovalLine.quantity          as Quantity,

      @Semantics.amount.currencyCode: 'CurrencyCode'
      ApprovalLine.unit_price        as UnitPrice,

      @Semantics.amount.currencyCode: 'CurrencyCode'
      ApprovalLine.line_amount       as LineAmount,

      @Semantics.amount.currencyCode: 'CurrencyCode'
      ApprovalLine.vat_amount        as VATAmount,

      ApprovalLine.cost_center_id    as CostCenterId,
      ApprovalLine.gl_account_id     as GLAccountId,
      ApprovalLine.wbs_element_id    as WBSElementId,
      ApprovalLine.remarks           as Remarks,

      // Inherited from Header
      _ApprovalHeader.CurrencyCode,
      'EA'                           as BaseUnit,

      // Associations
      _ApprovalHeader,
      _CostCenter,
      _GLAccount,
      _WBSElement
}
```

### Root Views (ZR\_\*)

#### 1. ZR_APPR_HDR (전자결재 문서 헤더 Root View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '전자결재 문서 헤더 - Root View'
define root view entity ZR_APPR_HDR
  provider contract transactional_query
  as projection on ZI_APPR_HDR
{
  key DocId,
      DocType,
      Status,
      DocNumber,
      Title,
      ParentDocId,
      StageNo,
      OrganizationId,
      CostCenterId,
      GLAccountId,
      ProfitCenterId,
      WBSElementId,
      BudgetClassId,
      TotalAmount,
      VATAmount,
      CurrencyCode,
      BudgetReservationId,
      BudgetExecutionId,
      Reason,
      RequestDate,
      DueDate,
      CreatedBy,
      CreatedAt,
      UpdatedBy,
      UpdatedAt,
      IsDraft,
      StatusCriticality,

      // Compositions
      composition [0..*] of ZR_APPR_LINE   as _ApprovalLines,
      composition [0..*] of ZR_APPR_FLOW   as _ApprovalFlow,
      composition [0..*] of ZR_APPR_HIST   as _ApprovalHistory,
      composition [0..*] of ZR_APPR_ATTACH as _Attachments,

      // Associations
      association [0..1] to ZR_APPR_HDR    as _ParentDocument,
      association [0..*] to ZR_APPR_HDR    as _ChildDocuments,
      _Organization,
      _CostCenter,
      _GLAccount,
      _ProfitCenter,
      _WBSElement,
      _BudgetClass,
      _CreatedByUser,
      _UpdatedByUser
}
```

### Consumption Views (ZC\_\*)

#### 1. ZC_APPR_HDR (전자결재 문서 헤더 Consumption View)

```abap
@EndUserText.label: '전자결재 문서 헤더 - Consumption View'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
define root view entity ZC_APPR_HDR
  provider contract transactional_query
  as projection on ZR_APPR_HDR
{
  key DocId,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'ZC_APPR_DOC_TYPE_VH', element: 'DocType' } }]
      DocType,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'ZC_APPR_STATUS_VH', element: 'Status' } }]
      Status,

      DocNumber,
      Title,
      ParentDocId,
      StageNo,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'ZC_ORGANIZATION_VH', element: 'OrganizationId' } }]
      OrganizationId,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'ZC_COSTCENTER_VH', element: 'CostCenterId' } }]
      CostCenterId,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'ZC_GLACCOUNT_VH', element: 'GLAccountId' } }]
      GLAccountId,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'ZC_PROFITCENTER_VH', element: 'ProfitCenterId' } }]
      ProfitCenterId,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'ZC_WBSELEMENT_VH', element: 'WBSElementId' } }]
      WBSElementId,

      @Consumption.valueHelpDefinition: [{ entity: { name: 'ZC_BUDG_CLASS_VH', element: 'ClassId' } }]
      BudgetClassId,

      TotalAmount,
      VATAmount,
      CurrencyCode,
      BudgetReservationId,
      BudgetExecutionId,
      Reason,
      RequestDate,
      DueDate,
      CreatedBy,
      CreatedAt,
      UpdatedBy,
      UpdatedAt,
      IsDraft,
      StatusCriticality,

      // Compositions
      composition [0..*] of ZC_APPR_LINE   as _ApprovalLines,
      composition [0..*] of ZC_APPR_FLOW   as _ApprovalFlow,
      composition [0..*] of ZC_APPR_HIST   as _ApprovalHistory,
      composition [0..*] of ZC_APPR_ATTACH as _Attachments,

      // Associations
      association [0..1] to ZC_APPR_HDR    as _ParentDocument,
      association [0..*] to ZC_APPR_HDR    as _ChildDocuments,
      _Organization,
      _CostCenter,
      _GLAccount,
      _ProfitCenter,
      _WBSElement,
      _BudgetClass,
      _CreatedByUser,
      _UpdatedByUser
}
```

## Behavior Definition 설계

### ZR_APPR_HDR Behavior Definition

```abap
managed implementation in class zbp_r_appr_hdr unique;
strict ( 2 );
with draft;

define behavior for ZR_APPR_HDR alias ApprovalHeader
persistent table zea_appr_hdr
draft table zea_appr_hdr_d
etag master UpdatedAt
lock master total etag LastChangedAt
authorization master ( global )
{
  field ( readonly )
    DocId,
    DocNumber,
    CreatedBy,
    CreatedAt,
    UpdatedBy,
    UpdatedAt;

  field ( numbering : managed )
    DocId;

  field ( mandatory : create )
    DocType,
    Title,
    OrganizationId,
    BudgetClassId,
    TotalAmount,
    CurrencyCode,
    RequestDate;

  create;
  update;
  delete;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  action Submit result [1] $self;
  action Approve parameter ZA_APPR_APPROVE result [1] $self;
  action Reject parameter ZA_APPR_REJECT result [1] $self;
  action CreateNextStage result [1] $self;
  action CheckBudgetAvailability result [1] ZA_BUDGET_CHECK_RESULT;

  determination SetDocNumber on save { create; }
  determination SetStageNumber on save { create; }
  determination CalculateTotalAmount on save { field TotalAmount; }
  determination SetDueDate on save { create, update; }

  validation ValidateBudgetAvailability on save { create, update; field TotalAmount, BudgetClassId; }
  validation ValidateApprovalAuthority on save { create, update; }
  validation ValidateMandatoryFields on save { create, update; }

  mapping for zea_appr_hdr
  {
    DocId = doc_id;
    DocType = doc_type;
    Status = status;
    DocNumber = doc_number;
    Title = title;
    ParentDocId = parent_doc_id;
    StageNo = stage_no;
    OrganizationId = organization_id;
    CostCenterId = cost_center_id;
    GLAccountId = gl_account_id;
    ProfitCenterId = profit_center_id;
    WBSElementId = wbs_element_id;
    BudgetClassId = budget_class_id;
    TotalAmount = total_amount;
    VATAmount = vat_amount;
    CurrencyCode = currency_code;
    BudgetReservationId = budget_reservation_id;
    BudgetExecutionId = budget_execution_id;
    Reason = reason;
    RequestDate = request_date;
    DueDate = due_date;
    CreatedBy = created_by;
    CreatedAt = created_at;
    UpdatedBy = updated_by;
    UpdatedAt = updated_at;
    IsDraft = is_draft;
  }

  association _ApprovalLines { create; with draft; }
  association _ApprovalFlow { create; with draft; }
  association _ApprovalHistory { create; with draft; }
  association _Attachments { create; with draft; }
}

define behavior for ZR_APPR_LINE alias ApprovalLine
persistent table zea_appr_line
draft table zea_appr_line_d
etag master UpdatedAt
lock dependent by _ApprovalHeader
authorization dependent by _ApprovalHeader
{
  update;
  delete;

  field ( readonly )
    LineId,
    DocId;

  field ( numbering : managed )
    LineId;

  field ( mandatory : create )
    LineNo,
    Description,
    LineAmount;

  determination SetLineNumber on save { create; }
  determination CalculateLineAmount on save { create, update; field Quantity, UnitPrice; }

  validation ValidateLineAmount on save { create, update; field LineAmount; }

  mapping for zea_appr_line
  {
    LineId = line_id;
    DocId = doc_id;
    LineNo = line_no;
    Description = description;
    Quantity = quantity;
    UnitPrice = unit_price;
    LineAmount = line_amount;
    VATAmount = vat_amount;
    CostCenterId = cost_center_id;
    GLAccountId = gl_account_id;
    WBSElementId = wbs_element_id;
    Remarks = remarks;
  }

  association _ApprovalHeader { with draft; }
}

define behavior for ZR_APPR_FLOW alias ApprovalFlow
persistent table zea_appr_flow
draft table zea_appr_flow_d
etag master CreatedAt
lock dependent by _ApprovalHeader
authorization dependent by _ApprovalHeader
{
  update;
  delete;

  field ( readonly )
    FlowId,
    DocId,
    StepNo,
    ApproverId,
    CreatedAt;

  field ( numbering : managed )
    FlowId;

  action ProcessApproval parameter ZA_PROCESS_APPROVAL result [1] $self;

  mapping for zea_appr_flow
  {
    FlowId = flow_id;
    DocId = doc_id;
    StepNo = step_no;
    ApproverId = approver_id;
    DelegateId = delegate_id;
    Status = status;
    DecidedAt = decided_at;
    Comment = comment;
    RejectionReason = rejection_reason;
    CreatedAt = created_at;
  }

  association _ApprovalHeader { with draft; }
}
```

## Behavior Implementation 설계

### ZBP_R_APPR_HDR 클래스 구조

```abap
CLASS zbp_r_appr_hdr DEFINITION
  PUBLIC
  INHERITING FROM cl_abap_behavior_handler
  FINAL.

  PRIVATE SECTION.
    TYPES: BEGIN OF ty_budget_check_result,
             is_available TYPE abap_boolean,
             available_amount TYPE p LENGTH 23 DECIMALS 4,
             message TYPE string,
           END OF ty_budget_check_result.

    METHODS:
      " Draft Actions
      get_global_authorizations FOR GLOBAL AUTHORIZATION
        IMPORTING REQUEST requested_authorizations FOR ApprovalHeader RESULT result,

      " Instance Actions
      submit FOR MODIFY
        IMPORTING keys FOR ACTION ApprovalHeader~Submit RESULT result,

      approve FOR MODIFY
        IMPORTING keys FOR ACTION ApprovalHeader~Approve RESULT result,

      reject FOR MODIFY
        IMPORTING keys FOR ACTION ApprovalHeader~Reject RESULT result,

      createnextstage FOR MODIFY
        IMPORTING keys FOR ACTION ApprovalHeader~CreateNextStage RESULT result,

      checkbudgetavailability FOR MODIFY
        IMPORTING keys FOR ACTION ApprovalHeader~CheckBudgetAvailability RESULT result,

      " Determinations
      setdocnumber FOR DETERMINE ON SAVE
        IMPORTING keys FOR ApprovalHeader~SetDocNumber,

      setstagenumber FOR DETERMINE ON SAVE
        IMPORTING keys FOR ApprovalHeader~SetStageNumber,

      calculatetotalamount FOR DETERMINE ON SAVE
        IMPORTING keys FOR ApprovalHeader~CalculateTotalAmount,

      setduedate FOR DETERMINE ON SAVE
        IMPORTING keys FOR ApprovalHeader~SetDueDate,

      " Validations
      validatebudgetavailability FOR VALIDATE ON SAVE
        IMPORTING keys FOR ApprovalHeader~ValidateBudgetAvailability,

      validateapprovalauthority FOR VALIDATE ON SAVE
        IMPORTING keys FOR ApprovalHeader~ValidateApprovalAuthority,

      validatemandatoryfields FOR VALIDATE ON SAVE
        IMPORTING keys FOR ApprovalHeader~ValidateMandatoryFields,

      " Helper Methods
      generate_approval_line
        IMPORTING iv_doc_id TYPE sysuuid_x16
        RETURNING VALUE(rt_approval_line) TYPE ztt_appr_flow,

      check_budget_availability
        IMPORTING is_header TYPE zea_appr_hdr
        RETURNING VALUE(rs_result) TYPE ty_budget_check_result,

      create_audit_log
        IMPORTING iv_doc_id TYPE sysuuid_x16
                  iv_action_type TYPE string
                  iv_comment TYPE string OPTIONAL,

      send_notification
        IMPORTING iv_doc_id TYPE sysuuid_x16
                  iv_recipient_id TYPE sysuuid_x16
                  iv_message_type TYPE string.

ENDCLASS.

CLASS zbp_r_appr_hdr IMPLEMENTATION.

  METHOD submit.
    " 1. 문서 상태 검증
    READ ENTITIES OF zr_appr_hdr IN LOCAL MODE
      ENTITY ApprovalHeader
        FIELDS ( DocId Status TotalAmount BudgetClassId OrganizationId )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_headers).

    LOOP AT lt_headers INTO DATA(ls_header).
      " 2. 예산 가용성 검증
      DATA(ls_budget_check) = check_budget_availability( ls_header ).

      IF ls_budget_check-is_available = abap_false.
        APPEND VALUE #( %tky = ls_header-%tky ) TO failed-approvalheader.
        APPEND VALUE #( %tky = ls_header-%tky
                       %msg = new_message_with_text(
                         severity = if_abap_behv_message=>severity-error
                         text = |예산 부족: { ls_budget_check-message }| ) ) TO reported-approvalheader.
        CONTINUE.
      ENDIF.

      " 3. 결재선 생성
      DATA(lt_approval_line) = generate_approval_line( ls_header-DocId ).

      IF lines( lt_approval_line ) = 0.
        APPEND VALUE #( %tky = ls_header-%tky ) TO failed-approvalheader.
        APPEND VALUE #( %tky = ls_header-%tky
                       %msg = new_message_with_text(
                         severity = if_abap_behv_message=>severity-error
                         text = '결재선 생성에 실패했습니다.' ) ) TO reported-approvalheader.
        CONTINUE.
      ENDIF.

      " 4. 문서 상태 업데이트
      MODIFY ENTITIES OF zr_appr_hdr IN LOCAL MODE
        ENTITY ApprovalHeader
          UPDATE FIELDS ( Status )
          WITH VALUE #( ( %tky = ls_header-%tky
                         Status = 'SUBMITTED' ) ).

      " 5. 결재선 생성
      MODIFY ENTITIES OF zr_appr_hdr IN LOCAL MODE
        ENTITY ApprovalHeader
          CREATE BY \_ApprovalFlow
          FIELDS ( StepNo ApproverId Status )
          WITH VALUE #( FOR ls_line IN lt_approval_line
                       ( %tky = ls_header-%tky
                         %target = VALUE #( ( StepNo = ls_line-step_no
                                             ApproverId = ls_line-approver_id
                                             Status = 'PENDING' ) ) ) ).

      " 6. 감사 로그 생성
      create_audit_log( iv_doc_id = ls_header-DocId
                       iv_action_type = 'SUBMITTED'
                       iv_comment = '문서가 상신되었습니다.' ).

      " 7. 첫 번째 결재자에게 알림
      IF lines( lt_approval_line ) > 0.
        send_notification( iv_doc_id = ls_header-DocId
                          iv_recipient_id = lt_approval_line[ 1 ]-approver_id
                          iv_message_type = 'APPROVAL_REQUEST' ).
      ENDIF.

    ENDLOOP.

    " 결과 반환
    READ ENTITIES OF zr_appr_hdr IN LOCAL MODE
      ENTITY ApprovalHeader
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT result.

  ENDMETHOD.

  METHOD approve.
    " 승인 처리 로직 구현
    " 1. 권한 검증
    " 2. 결재 순서 검증
    " 3. 승인 처리
    " 4. 다음 결재자 또는 다음 단계 처리
  ENDMETHOD.

  METHOD generate_approval_line.
    " Authority 모듈 연동하여 결재선 생성
    " 1. 결재선 정책 조회
    " 2. 금액별 결재자 결정
    " 3. 대리자 확인
    " 4. 결재선 반환
  ENDMETHOD.

  METHOD check_budget_availability.
    " Budget 모듈 연동하여 예산 가용성 검증
    " 1. Budget API 호출
    " 2. 가용성 결과 반환
  ENDMETHOD.

ENDCLASS.
```

## 상태머신 설계

### 문서 상태 전환 다이어그램

```mermaid
stateDiagram-v2
    [*] --> DRAFT: 문서 작성

    DRAFT --> SUBMITTED: 상신 (Submit)
    DRAFT --> [*]: 삭제

    SUBMITTED --> UNDER_REVIEW: 자동 전환
    SUBMITTED --> REJECTED: 초기 반려

    UNDER_REVIEW --> APPROVED: 승인 완료
    UNDER_REVIEW --> REJECTED: 반려

    APPROVED --> NEXT_STAGE: 다음 단계 생성
    APPROVED --> COMPLETED: 최종 단계 완료

    REJECTED --> DRAFT: 수정 후 재상신
    REJECTED --> [*]: 종료

    NEXT_STAGE --> [*]: 다음 단계 문서로 이관

    COMPLETED --> [*]: 프로세스 완료
```

### 5단계 프로세스 흐름

```mermaid
sequenceDiagram
    participant User as 사용자
    participant Stage1 as 1단계: 예산증액
    participant Stage2 as 2단계: 예산사용
    participant Stage3 as 3단계: 지급요청
    participant Stage4 as 4단계: 지출결의
    participant Stage5 as 5단계: 자금집행
    participant Budget as 예산모듈

    User->>Stage1: 예산증액 신청
    Stage1->>Budget: 예산 가용성 검증
    Budget-->>Stage1: 검증 결과
    Stage1->>Stage1: 결재 처리
    Stage1->>Stage2: 자동 생성 (승인 시)

    Stage2->>Budget: 예산 예약
    Budget-->>Stage2: 예약 완료
    Stage2->>Stage2: 결재 처리
    Stage2->>Stage3: 자동 생성 (승인 시)

    Stage3->>Stage3: 결재 처리
    Stage3->>Stage4: 자동 생성 (승인 시)

    Stage4->>Stage4: 결재 처리
    Stage4->>Stage5: 자동 생성 (승인 시)

    Stage5->>Budget: 예산 확정
    Budget-->>Stage5: 확정 완료
    Stage5->>Stage5: 결재 처리
    Stage5-->>User: 프로세스 완료
```

## 에러 처리 및 보안

### 에러 처리 전략

```abap
CLASS zcl_appr_error_handler DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    TYPES: BEGIN OF ty_error_info,
             error_code TYPE string,
             error_message TYPE string,
             error_details TYPE string,
           END OF ty_error_info.

    CLASS-METHODS:
      handle_budget_error
        IMPORTING iv_doc_id TYPE sysuuid_x16
                  iv_error_code TYPE string
        RETURNING VALUE(rs_error) TYPE ty_error_info,

      handle_authority_error
        IMPORTING iv_user_id TYPE sysuuid_x16
                  iv_action TYPE string
        RETURNING VALUE(rs_error) TYPE ty_error_info,

      log_error
        IMPORTING is_error TYPE ty_error_info
                  iv_doc_id TYPE sysuuid_x16 OPTIONAL.

ENDCLASS.
```

### 권한 제어

```abap
CLASS zcl_appr_authority_check DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    METHODS:
      check_create_authority
        IMPORTING iv_doc_type TYPE string
                  iv_organization_id TYPE sysuuid_x16
        RETURNING VALUE(rv_authorized) TYPE abap_boolean,

      check_approve_authority
        IMPORTING iv_doc_id TYPE sysuuid_x16
                  iv_user_id TYPE sysuuid_x16
        RETURNING VALUE(rv_authorized) TYPE abap_boolean,

      check_view_authority
        IMPORTING iv_doc_id TYPE sysuuid_x16
                  iv_user_id TYPE sysuuid_x16
        RETURNING VALUE(rv_authorized) TYPE abap_boolean.

ENDCLASS.
```

## 성능 최적화

### 인덱스 설계

```sql
-- 문서 조회 성능 최적화
CREATE INDEX zea_appr_hdr~001 ON zea_appr_hdr (status, created_at DESC);
CREATE INDEX zea_appr_hdr~002 ON zea_appr_hdr (organization_id, status);
CREATE INDEX zea_appr_hdr~003 ON zea_appr_hdr (created_by, status);
CREATE INDEX zea_appr_hdr~004 ON zea_appr_hdr (parent_doc_id);

-- 결재선 조회 성능 최적화
CREATE INDEX zea_appr_flow~001 ON zea_appr_flow (approver_id, status);
CREATE INDEX zea_appr_flow~002 ON zea_appr_flow (doc_id, step_no);

-- 이력 조회 성능 최적화
CREATE INDEX zea_appr_hist~001 ON zea_appr_hist (doc_id, action_at DESC);
CREATE INDEX zea_appr_hist~002 ON zea_appr_hist (actor_id, action_at DESC);
```

### 캐싱 전략

```abap
CLASS zcl_appr_cache_manager DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    METHODS:
      get_approval_policy
        IMPORTING iv_organization_id TYPE sysuuid_x16
                  iv_amount TYPE p
        RETURNING VALUE(rs_policy) TYPE zs_approval_policy,

      get_budget_availability
        IMPORTING iv_budget_class_id TYPE sysuuid_x16
                  iv_amount TYPE p
        RETURNING VALUE(rs_availability) TYPE zs_budget_availability,

      invalidate_cache
        IMPORTING iv_cache_key TYPE string.

ENDCLASS.
```

## 테스트 전략

### 단위 테스트

```abap
CLASS ltc_approval_workflow DEFINITION
  FOR TESTING
  DURATION SHORT
  RISK LEVEL HARMLESS.

  PRIVATE SECTION.
    DATA: mo_cut TYPE REF TO zbp_r_appr_hdr.

    METHODS:
      setup,
      test_submit_with_sufficient_budget FOR TESTING,
      test_submit_with_insufficient_budget FOR TESTING,
      test_approval_sequence FOR TESTING,
      test_next_stage_creation FOR TESTING.

ENDCLASS.

CLASS ltc_approval_workflow IMPLEMENTATION.

  METHOD test_submit_with_sufficient_budget.
    " Given: 충분한 예산이 있는 문서
    " When: 상신 액션 실행
    " Then: 문서 상태가 SUBMITTED로 변경되고 결재선이 생성됨
  ENDMETHOD.

  METHOD test_approval_sequence.
    " Given: 결재선이 있는 문서
    " When: 순차적으로 승인 처리
    " Then: 각 단계별 승인이 정상 처리됨
  ENDMETHOD.

ENDCLASS.
```

## 배포 및 운영

### 데이터 마이그레이션

```abap
CLASS zcl_appr_data_migration DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    METHODS:
      migrate_legacy_approvals
        IMPORTING it_legacy_data TYPE ztt_legacy_approval
        RETURNING VALUE(rv_success) TYPE abap_boolean,

      validate_migrated_data
        RETURNING VALUE(rt_errors) TYPE ztt_migration_error.

ENDCLASS.
```

### 모니터링

```abap
CLASS zcl_appr_monitoring DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    METHODS:
      check_system_health
        RETURNING VALUE(rs_health) TYPE zs_system_health,

      get_performance_metrics
        RETURNING VALUE(rt_metrics) TYPE ztt_performance_metric,

      alert_on_threshold_breach
        IMPORTING iv_metric_name TYPE string
                  iv_threshold TYPE p.

ENDCLASS.
```

## 향후 개선 사항

### Phase 2 기능

1. **모바일 결재 앱**

   - SAP Mobile Start 연동
   - 푸시 알림 지원
   - 오프라인 모드 지원

2. **AI 기반 결재선 추천**

   - 과거 결재 이력 분석
   - 문서 내용 기반 자동 분류
   - 최적 결재선 추천

3. **고급 분석 대시보드**

   - SAP Analytics Cloud 연동
   - 결재 소요 시간 분석
   - 병목 구간 식별

4. **전자서명 통합**
   - SAP Digital Signature 연동
   - 블록체인 기반 위변조 방지

### 기술 부채 관리

1. **코드 품질**

   - ABAP Test Cockpit 규칙 준수
   - 정기적인 코드 리뷰
   - 테스트 커버리지 80% 이상 유지

2. **성능 개선**

   - SQL 성능 모니터링
   - 인덱스 최적화
   - 캐싱 전략 고도화

3. **보안 강화**
   - 정기적인 보안 감사
   - 권한 매트릭스 검토
   - 데이터 암호화 강화

## 참고 문서

- [Common 모듈 설계](../common-module-rap/design.md)
- [Authority 모듈 설계](../authority-module-rap/design.md)
- [Budget 모듈 설계](../budget-module-rap/design.md)
- [Master Data 모듈 설계](../master-data-module-rap/design.md)
- [SAP RAP 개발 가이드](../../sap-rap-core.md)
- [ABAP RESTful Application Programming Model](https://help.sap.com/docs/btp/sap-abap-restful-application-programming-model)
