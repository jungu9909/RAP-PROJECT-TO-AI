# Design Document

## Overview

SAP RAP 전표모듈은 SAP RESTFUL ABAP Programming 아키텍처를 기반으로 구현되는 전표 자동 생성 시스템입니다. CDS View 3계층 구조(Interface, Root, Consumption), Behavior Definition/Implementation, Service Definition을 통해 결재 완료 문서를 SAP 전표로 변환하고 생성합니다. Fiori Elements 기반 UI를 제공하며, SAP 내부 BAPI 및 EML을 활용하여 안전하고 효율적인 전표 처리를 보장합니다.

## Architecture

### System Architecture

```mermaid
flowchart TB
    subgraph "Fiori UI Layer"
        UI[Fiori Elements UI<br/>List Report & Object Page]
        UPLOAD[Excel Upload App]
        MONITOR[Monitoring Dashboard]
    end

    subgraph "Service Layer"
        SRV_DEF[Service Definition<br/>ZUI_JOURNAL_O4]
        SRV_BIND[Service Binding<br/>ZUI_JOURNAL_O4_02]
    end

    subgraph "Consumption Layer"
        ZC_JOURNAL[ZC_JOURNAL<br/>Consumption View]
        ZC_JOURNAL_LINE[ZC_JOURNAL_LINE<br/>Consumption View]
        ZC_FAILED_QUEUE[ZC_FAILED_QUEUE<br/>Consumption View]
        ZC_JOURNAL_HISTORY[ZC_JOURNAL_HISTORY<br/>Consumption View]
    end

    subgraph "Root Layer"
        ZR_JOURNAL[ZR_JOURNAL<br/>Root View]
        ZR_JOURNAL_LINE[ZR_JOURNAL_LINE<br/>Root View]
        ZR_FAILED_QUEUE[ZR_FAILED_QUEUE<br/>Root View]
        ZR_JOURNAL_HISTORY[ZR_JOURNAL_HISTORY<br/>Root View]
    end

    subgraph "Interface Layer"
        ZI_JOURNAL[ZI_JOURNAL<br/>Interface View]
        ZI_JOURNAL_LINE[ZI_JOURNAL_LINE<br/>Interface View]
        ZI_FAILED_QUEUE[ZI_FAILED_QUEUE<br/>Interface View]
        ZI_JOURNAL_HISTORY[ZI_JOURNAL_HISTORY<br/>Interface View]
        ZI_EXCHANGE_RATE[ZI_EXCHANGE_RATE<br/>Interface View]
    end

    subgraph "Database Layer"
        ZEA_JOURNAL_HDR[(ZEA_JOURNAL_HDR<br/>전표 헤더)]
        ZEA_JOURNAL_LINE[(ZEA_JOURNAL_LINE<br/>전표 라인)]
        ZEA_FAILED_QUEUE[(ZEA_FAILED_QUEUE<br/>실패 큐)]
        ZEA_JOURNAL_HISTORY[(ZEA_JOURNAL_HISTORY<br/>전표 이력)]
        ZEA_EXCHANGE_RATE[(ZEA_EXCHANGE_RATE<br/>환율 스냅샷)]
    end

    subgraph "Behavior Layer"
        BDEF[Behavior Definition<br/>ZR_JOURNAL]
        BP[Behavior Pool<br/>ZBP_R_JOURNAL]
        VALIDATION[Validations]
        DETERMINATION[Determinations]
        ACTION[Actions]
    end

    subgraph "External Systems"
        APPROVAL[Approval Module<br/>RFC/HTTP]
        BUDGET[Budget Module<br/>Event Bus]
        RATE_SVC[Exchange Rate Service<br/>Internal API]
        SAP_BAPI[SAP BAPI<br/>BAPI_ACC_DOCUMENT_POST]
    end

    UI --> SRV_BIND
    UPLOAD --> SRV_BIND
    MONITOR --> SRV_BIND
    SRV_BIND --> SRV_DEF
    SRV_DEF --> ZC_JOURNAL
    SRV_DEF --> ZC_JOURNAL_LINE
    SRV_DEF --> ZC_FAILED_QUEUE
    SRV_DEF --> ZC_JOURNAL_HISTORY

    ZC_JOURNAL --> ZR_JOURNAL
    ZC_JOURNAL_LINE --> ZR_JOURNAL_LINE
    ZC_FAILED_QUEUE --> ZR_FAILED_QUEUE
    ZC_JOURNAL_HISTORY --> ZR_JOURNAL_HISTORY

    ZR_JOURNAL --> ZI_JOURNAL
    ZR_JOURNAL_LINE --> ZI_JOURNAL_LINE
    ZR_FAILED_QUEUE --> ZI_FAILED_QUEUE
    ZR_JOURNAL_HISTORY --> ZI_JOURNAL_HISTORY

    ZI_JOURNAL --> ZEA_JOURNAL_HDR
    ZI_JOURNAL_LINE --> ZEA_JOURNAL_LINE
    ZI_FAILED_QUEUE --> ZEA_FAILED_QUEUE
    ZI_JOURNAL_HISTORY --> ZEA_JOURNAL_HISTORY
    ZI_EXCHANGE_RATE --> ZEA_EXCHANGE_RATE

    ZR_JOURNAL --> BDEF
    BDEF --> BP
    BP --> VALIDATION
    BP --> DETERMINATION
    BP --> ACTION

    BP --> SAP_BAPI
    BP --> RATE_SVC
    BP --> BUDGET
    APPROVAL --> BP
```

### RAP Architecture Layers

#### 1. Database Layer (테이블)

- **ZEA_JOURNAL_HDR**: 전표 헤더 정보
- **ZEA_JOURNAL_LINE**: 전표 라인 정보
- **ZEA_FAILED_QUEUE**: 실패 큐 관리
- **ZEA_JOURNAL_HISTORY**: 전표 이력 추적
- **ZEA_EXCHANGE_RATE**: 환율 스냅샷

#### 2. Interface Layer (ZI\_\*)

- 재사용 가능한 데이터 모델
- 테이블 조인 및 Associations
- 계산 필드 및 기본 비즈니스 로직

#### 3. Root Layer (ZR\_\*)

- 트랜잭셔널 동작 정의
- Compositions (부모-자식 관계)
- Behavior Definition 연결점

#### 4. Consumption Layer (ZC\_\*)

- UI 프로젝션 및 사용자 인터페이스
- 리다이렉트된 연관 관계
- UI Annotations

#### 5. Service Layer

- Service Definition 및 Binding
- OData V4 서비스 노출

### Data Flow

1. **전표 생성 플로우**

   - 결재 모듈 → RFC/HTTP → Behavior Pool
   - 입력 검증 → 멱등키 확인 → 데이터 매핑
   - 환율 스냅샷 생성 → DB 저장
   - SAP BAPI 호출 → 응답 처리
   - 상태 업데이트 → 이력 기록

2. **재처리 플로우**

   - 실패 감지 → 실패 큐 적재
   - Background Job → 재시도 대상 조회
   - 재시도 실행 → 성공/실패 판단
   - 성공 시 큐 제거, 실패 시 카운트 증가

3. **UI 상호작용 플로우**
   - Fiori UI → OData 서비스
   - Service Binding → Consumption View
   - Root View → Behavior Pool
   - 비즈니스 로직 실행 → 결과 반환

## Components and Interfaces

### 1. CDS Views

#### Interface Views (ZI\_\*)

**ZI_JOURNAL (전표 헤더 Interface View)**

```sql
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '전표 헤더 Interface View'
define view entity ZI_JOURNAL
  as select from zea_journal_hdr as Journal
  association [0..*] to ZI_JOURNAL_LINE as _Lines on Journal.journal_id = _Lines.journal_id
  association [0..1] to ZI_EXCHANGE_RATE as _ExchangeRate on Journal.journal_id = _ExchangeRate.journal_id
  association [0..*] to ZI_JOURNAL_HISTORY as _History on Journal.journal_id = _History.journal_id
{
  key journal_id as JournalId,
      source_doc_id as SourceDocId,
      source_type as SourceType,
      status as Status,
      posting_date as PostingDate,
      currency_code as CurrencyCode,
      total_debit as TotalDebit,
      total_credit as TotalCredit,
      idempotent_key as IdempotentKey,
      sap_document_number as SapDocumentNumber,

      // 계산 필드
      case status
        when 'SUCCESS' then 3  // Green
        when 'PENDING' then 2  // Yellow
        when 'PROCESSING' then 2  // Yellow
        when 'FAILED' then 1   // Red
        when 'RETRY_WAIT' then 2  // Yellow
        else 0
      end as StatusCriticality,

      // 관리 필드
      @Semantics.systemDateTime.createdAt: true
      created_at as CreatedAt,
      @Semantics.systemDateTime.lastChangedAt: true
      updated_at as UpdatedAt,
      @Semantics.user.createdBy: true
      created_by as CreatedBy,
      @Semantics.user.lastChangedBy: true
      updated_by as UpdatedBy,

      // Associations
      _Lines,
      _ExchangeRate,
      _History
}
```

**ZI_JOURNAL_LINE (전표 라인 Interface View)**

```sql
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '전표 라인 Interface View'
define view entity ZI_JOURNAL_LINE
  as select from zea_journal_line as Line
  association to parent ZI_JOURNAL as _Journal on $projection.JournalId = _Journal.JournalId
{
  key line_id as LineId,
  key journal_id as JournalId,
      line_no as LineNo,
      gl_account as GlAccount,
      debit_amount as DebitAmount,
      credit_amount as CreditAmount,
      cost_center as CostCenter,
      project_id as ProjectId,
      tax_code as TaxCode,
      description as Description,

      // 계산 필드
      case
        when debit_amount > 0 then 'S'  // Debit
        when credit_amount > 0 then 'H' // Credit
        else ''
      end as DebitCreditIndicator,

      @Semantics.systemDateTime.createdAt: true
      created_at as CreatedAt,

      // Association
      _Journal
}
```

#### Root Views (ZR\_\*)

**ZR_JOURNAL (전표 헤더 Root View)**

```sql
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '전표 헤더 Root View'
define root view entity ZR_JOURNAL
  provider contract transactional_query
  as projection on ZI_JOURNAL
{
  key JournalId,
      SourceDocId,
      SourceType,
      Status,
      PostingDate,
      CurrencyCode,
      TotalDebit,
      TotalCredit,
      IdempotentKey,
      SapDocumentNumber,
      StatusCriticality,
      CreatedAt,
      UpdatedAt,
      CreatedBy,
      UpdatedBy,

      // Compositions
      composition [0..*] of ZR_JOURNAL_LINE as _Lines,
      composition [0..*] of ZR_JOURNAL_HISTORY as _History,

      // Associations
      _ExchangeRate
}
```

#### Consumption Views (ZC\_\*)

**ZC_JOURNAL (전표 헤더 Consumption View)**

```sql
@EndUserText.label: '전표 관리'
@AccessControl.authorizationCheck: #NOT_REQUIRED
@Metadata.allowExtensions: true
define root view entity ZC_JOURNAL
  provider contract transactional_query
  as projection on ZR_JOURNAL
{
  key JournalId,
      SourceDocId,
      SourceType,
      Status,
      PostingDate,
      CurrencyCode,
      TotalDebit,
      TotalCredit,
      IdempotentKey,
      SapDocumentNumber,
      StatusCriticality,
      CreatedAt,
      UpdatedAt,
      CreatedBy,
      UpdatedBy,

      // Redirected Associations
      composition [0..*] of ZC_JOURNAL_LINE as _Lines,
      composition [0..*] of ZC_JOURNAL_HISTORY as _History
}
```

### 2. Behavior Definition

**ZR_JOURNAL Behavior Definition**

```abap
managed implementation in class zbp_r_journal unique;
strict ( 2 );
with draft;

define behavior for ZR_JOURNAL alias Journal
persistent table zea_journal_hdr
draft table zea_journal_hdr_d
etag master UpdatedAt
lock master total etag LastChangedAt
authorization master ( global )
{
  field ( readonly )
    JournalId,
    CreatedAt,
    CreatedBy,
    UpdatedAt,
    UpdatedBy;

  field ( mandatory : create )
    SourceDocId,
    SourceType,
    PostingDate,
    CurrencyCode,
    IdempotentKey;

  create;
  update;
  delete;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  // Actions
  action createFromApproval parameter ZCL_JOURNAL_TYPES=>ty_approval_data result [1] $self;
  action retryJournal result [1] $self;
  action cancelJournal result [1] $self;

  // Determinations
  determination setJournalId on modify { create; }
  determination setStatus on modify { create; }
  determination calculateTotals on modify { field TotalDebit, TotalCredit; }
  determination captureExchangeRate on modify { create; field CurrencyCode; }

  // Validations
  validation validateIdempotentKey on save { create; field IdempotentKey; }
  validation validateBalance on save { create, update; field TotalDebit, TotalCredit; }
  validation validateMandatoryFields on save { create; }
  validation validateBusinessLogic on save { create, update; }

  // Compositions
  composition [0..*] of ZR_JOURNAL_LINE as _Lines;
  composition [0..*] of ZR_JOURNAL_HISTORY as _History;

  mapping for zea_journal_hdr
  {
    JournalId = journal_id;
    SourceDocId = source_doc_id;
    SourceType = source_type;
    Status = status;
    PostingDate = posting_date;
    CurrencyCode = currency_code;
    TotalDebit = total_debit;
    TotalCredit = total_credit;
    IdempotentKey = idempotent_key;
    SapDocumentNumber = sap_document_number;
    CreatedAt = created_at;
    UpdatedAt = updated_at;
    CreatedBy = created_by;
    UpdatedBy = updated_by;
  }
}

define behavior for ZR_JOURNAL_LINE alias JournalLine
persistent table zea_journal_line
draft table zea_journal_line_d
etag master CreatedAt
lock dependent by _Journal
authorization dependent by _Journal
{
  update;
  delete;

  field ( readonly )
    LineId,
    JournalId,
    CreatedAt;

  field ( mandatory : create )
    LineNo,
    GlAccount;

  // Determinations
  determination setLineId on modify { create; }
  determination calculateDebitCredit on modify { create, update; field DebitAmount, CreditAmount; }

  // Validations
  validation validateGlAccount on save { create, update; field GlAccount; }
  validation validateAmounts on save { create, update; field DebitAmount, CreditAmount; }
  validation validateCostObjects on save { create, update; field CostCenter, ProjectId; }

  association _Journal to ZR_JOURNAL on $projection.JournalId = _Journal.JournalId;

  mapping for zea_journal_line
  {
    LineId = line_id;
    JournalId = journal_id;
    LineNo = line_no;
    GlAccount = gl_account;
    DebitAmount = debit_amount;
    CreditAmount = credit_amount;
    CostCenter = cost_center;
    ProjectId = project_id;
    TaxCode = tax_code;
    Description = description;
    CreatedAt = created_at;
  }
}
```

### 3. Behavior Pool Implementation

**ZBP_R_JOURNAL (Behavior Pool)**

```abap
CLASS zbp_r_journal DEFINITION
  PUBLIC
  INHERITING FROM cl_abap_behavior_handler
  FINAL.

  PRIVATE SECTION.
    METHODS:
      " Determinations
      setJournalId FOR DETERMINE ON MODIFY
        IMPORTING keys FOR Journal~setJournalId,

      setStatus FOR DETERMINE ON MODIFY
        IMPORTING keys FOR Journal~setStatus,

      calculateTotals FOR DETERMINE ON MODIFY
        IMPORTING keys FOR Journal~calculateTotals,

      captureExchangeRate FOR DETERMINE ON MODIFY
        IMPORTING keys FOR Journal~captureExchangeRate,

      " Validations
      validateIdempotentKey FOR VALIDATE ON SAVE
        IMPORTING keys FOR Journal~validateIdempotentKey,

      validateBalance FOR VALIDATE ON SAVE
        IMPORTING keys FOR Journal~validateBalance,

      validateMandatoryFields FOR VALIDATE ON SAVE
        IMPORTING keys FOR Journal~validateMandatoryFields,

      validateBusinessLogic FOR VALIDATE ON SAVE
        IMPORTING keys FOR Journal~validateBusinessLogic,

      " Actions
      createFromApproval FOR MODIFY
        IMPORTING keys FOR ACTION Journal~createFromApproval
        RESULT result,

      retryJournal FOR MODIFY
        IMPORTING keys FOR ACTION Journal~retryJournal
        RESULT result,

      cancelJournal FOR MODIFY
        IMPORTING keys FOR ACTION Journal~cancelJournal
        RESULT result,

      " Helper Methods
      generate_journal_id
        RETURNING VALUE(rv_journal_id) TYPE sysuuid_x16,

      check_idempotent_key
        IMPORTING iv_key TYPE string
        RETURNING VALUE(rv_exists) TYPE abap_bool,

      call_sap_bapi
        IMPORTING is_journal TYPE zea_journal_hdr
                  it_lines TYPE zea_journal_line_t
        RETURNING VALUE(rs_result) TYPE zcl_journal_types=>ty_bapi_result,

      capture_exchange_rate
        IMPORTING iv_journal_id TYPE sysuuid_x16
                  iv_currency TYPE waers
        RETURNING VALUE(rs_rate) TYPE zea_exchange_rate,

      create_audit_log
        IMPORTING iv_journal_id TYPE sysuuid_x16
                  iv_action TYPE string
                  iv_payload TYPE string OPTIONAL.

ENDCLASS.

CLASS zbp_r_journal IMPLEMENTATION.

  METHOD setJournalId.
    " 전표 ID 자동 생성
    READ ENTITIES OF zr_journal IN LOCAL MODE
      ENTITY Journal
        FIELDS ( JournalId )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_journals).

    LOOP AT lt_journals INTO DATA(ls_journal) WHERE JournalId IS INITIAL.
      ls_journal-JournalId = generate_journal_id( ).
    ENDLOOP.

    MODIFY ENTITIES OF zr_journal IN LOCAL MODE
      ENTITY Journal
        UPDATE FIELDS ( JournalId )
        WITH VALUE #( FOR ls_j IN lt_journals ( %tky = ls_j-%tky JournalId = ls_j-JournalId ) ).
  ENDMETHOD.

  METHOD validateIdempotentKey.
    " 멱등키 중복 검증
    READ ENTITIES OF zr_journal IN LOCAL MODE
      ENTITY Journal
        FIELDS ( IdempotentKey )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_journals).

    LOOP AT lt_journals INTO DATA(ls_journal).
      IF check_idempotent_key( ls_journal-IdempotentKey ) = abap_true.
        APPEND VALUE #( %tky = ls_journal-%tky ) TO failed-journal.
        APPEND VALUE #(
          %tky = ls_journal-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = |멱등키 { ls_journal-IdempotentKey }가 이미 존재합니다|
          )
          %element-IdempotentKey = if_abap_behv=>mk-on
        ) TO reported-journal.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD validateBalance.
    " 차변/대변 균형 검증
    READ ENTITIES OF zr_journal IN LOCAL MODE
      ENTITY Journal
        FIELDS ( TotalDebit TotalCredit )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_journals).

    LOOP AT lt_journals INTO DATA(ls_journal).
      IF ls_journal-TotalDebit <> ls_journal-TotalCredit.
        APPEND VALUE #( %tky = ls_journal-%tky ) TO failed-journal.
        APPEND VALUE #(
          %tky = ls_journal-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = |차변 합계({ ls_journal-TotalDebit })와 대변 합계({ ls_journal-TotalCredit })가 일치하지 않습니다|
          )
          %element-TotalDebit = if_abap_behv=>mk-on
          %element-TotalCredit = if_abap_behv=>mk-on
        ) TO reported-journal.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD createFromApproval.
    " 결재 데이터로부터 전표 생성
    DATA: lt_journals TYPE TABLE FOR CREATE zr_journal,
          lt_lines TYPE TABLE FOR CREATE zr_journal\_Lines.

    LOOP AT keys INTO DATA(ls_key).
      " 결재 데이터 매핑 로직
      DATA(ls_approval_data) = ls_key-%param.

      " 전표 헤더 생성
      APPEND VALUE #(
        %cid = |CID_{ sy-tabix }|
        SourceDocId = ls_approval_data-source_doc_id
        SourceType = ls_approval_data-source_type
        PostingDate = ls_approval_data-posting_date
        CurrencyCode = ls_approval_data-currency_code
        IdempotentKey = ls_approval_data-idempotent_key
        Status = 'PENDING'
      ) TO lt_journals.

      " 전표 라인 생성
      LOOP AT ls_approval_data-lines INTO DATA(ls_line).
        APPEND VALUE #(
          %cid_ref = |CID_{ sy-tabix }|
          %target = VALUE #( (
            %cid = |LINE_{ sy-tabix }_{ sy-tabix }|
            LineNo = ls_line-line_no
            GlAccount = ls_line-gl_account
            DebitAmount = ls_line-debit_amount
            CreditAmount = ls_line-credit_amount
            CostCenter = ls_line-cost_center
            Description = ls_line-description
          ) )
        ) TO lt_lines.
      ENDLOOP.
    ENDLOOP.

    " EML로 전표 생성
    MODIFY ENTITIES OF zr_journal IN LOCAL MODE
      ENTITY Journal
        CREATE FIELDS ( SourceDocId SourceType PostingDate CurrencyCode IdempotentKey Status )
        WITH lt_journals
      ENTITY Journal
        CREATE BY \_Lines
        FIELDS ( LineNo GlAccount DebitAmount CreditAmount CostCenter Description )
        WITH lt_lines
      MAPPED DATA(ls_mapped)
      FAILED DATA(ls_failed)
      REPORTED DATA(ls_reported).

    " 결과 반환
    result = VALUE #( FOR ls_j IN lt_journals ( %cid = ls_j-%cid %param = ls_j ) ).
  ENDMETHOD.

ENDCLASS.
```

### 4. Service Definition

**ZUI_JOURNAL_O4 (Service Definition)**

```abap
@EndUserText.label: '전표 관리 서비스'
define service ZUI_JOURNAL_O4 {
  expose ZC_JOURNAL as Journal;
  expose ZC_JOURNAL_LINE as JournalLine;
  expose ZC_FAILED_QUEUE as FailedQueue;
  expose ZC_JOURNAL_HISTORY as JournalHistory;
  expose ZI_EXCHANGE_RATE as ExchangeRate;
}
```

### 5. UI Annotations (Metadata Extension)

**ZC_JOURNAL.ddlx (Metadata Extension)**

```abap
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '전표',
    typeNamePlural: '전표 목록',
    title: {
      type: #STANDARD,
      value: 'JournalId'
    },
    description: {
      value: 'SourceDocId'
    }
  }
}
annotate view ZC_JOURNAL with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      type: #COLLECTION,
      label: '일반 정보'
    },
    {
      id: 'General',
      type: #FIELDGROUP_REFERENCE,
      parentId: 'GeneralInfo',
      targetQualifier: 'General'
    },
    {
      id: 'Lines',
      type: #LINEITEM_REFERENCE,
      label: '전표 라인',
      targetElement: '_Lines'
    },
    {
      id: 'History',
      type: #LINEITEM_REFERENCE,
      label: '처리 이력',
      targetElement: '_History'
    }
  ]

  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }],
    fieldGroup: [{ qualifier: 'General', position: 10 }]
  }
  @EndUserText.label: '전표 ID'
  JournalId;

  @UI: {
    lineItem: [{ position: 20, importance: #HIGH }],
    identification: [{ position: 20 }],
    fieldGroup: [{ qualifier: 'General', position: 20 }]
  }
  @EndUserText.label: '원본 문서 ID'
  SourceDocId;

  @UI: {
    lineItem: [{ position: 30, importance: #HIGH, criticality: 'StatusCriticality' }],
    identification: [{ position: 30 }],
    fieldGroup: [{ qualifier: 'General', position: 30 }]
  }
  @EndUserText.label: '상태'
  Status;

  @UI: {
    lineItem: [{ position: 40, importance: #MEDIUM }],
    identification: [{ position: 40 }],
    fieldGroup: [{ qualifier: 'General', position: 40 }]
  }
  @EndUserText.label: '전기일자'
  PostingDate;

  @UI: {
    lineItem: [{ position: 50, importance: #MEDIUM }],
    identification: [{ position: 50 }],
    fieldGroup: [{ qualifier: 'General', position: 50 }]
  }
  @EndUserText.label: '통화'
  CurrencyCode;

  @UI: {
    lineItem: [{ position: 60, importance: #MEDIUM }],
    identification: [{ position: 60 }],
    fieldGroup: [{ qualifier: 'General', position: 60 }]
  }
  @EndUserText.label: '차변 합계'
  TotalDebit;

  @UI: {
    lineItem: [{ position: 70, importance: #MEDIUM }],
    identification: [{ position: 70 }],
    fieldGroup: [{ qualifier: 'General', position: 70 }]
  }
  @EndUserText.label: '대변 합계'
  TotalCredit;
}
```

## Data Models

### Database Schema

#### ZEA_JOURNAL_HDR (전표 헤더)

```sql
@EndUserText.label : '전표 헤더'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_journal_hdr {
  key client : mandt not null;
  key journal_id : sysuuid_x16 not null;
  source_doc_id : sysuuid_x16 not null;
  source_type : char10 not null;
  status : char20 not null;
  posting_date : dats not null;
  currency_code : waers not null;
  total_debit : curr23_2 not null;
  total_credit : curr23_2 not null;
  idempotent_key : char50 not null;
  sap_document_number : char10;
  created_at : timestampl not null;
  updated_at : timestampl not null;
  created_by : syuname not null;
  updated_by : syuname not null;
}
```

#### ZEA_JOURNAL_LINE (전표 라인)

```sql
@EndUserText.label : '전표 라인'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_journal_line {
  key client : mandt not null;
  key line_id : sysuuid_x16 not null;
  journal_id : sysuuid_x16 not null;
  line_no : numc3 not null;
  gl_account : saknr not null;
  debit_amount : curr23_2;
  credit_amount : curr23_2;
  cost_center : kostl;
  project_id : sysuuid_x16;
  tax_code : mwskz;
  description : char50;
  created_at : timestampl not null;
}
```

#### ZEA_FAILED_QUEUE (실패 큐)

```sql
@EndUserText.label : '실패 큐'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_failed_queue {
  key client : mandt not null;
  key queue_id : sysuuid_x16 not null;
  journal_id : sysuuid_x16 not null;
  failure_code : char20 not null;
  failure_reason : string;
  retry_count : int4;
  next_retry_at : timestampl;
  last_response : string;
  created_at : timestampl not null;
  updated_at : timestampl not null;
}
```

#### ZEA_EXCHANGE_RATE (환율 스냅샷)

```sql
@EndUserText.label : '환율 스냅샷'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_exchange_rate {
  key client : mandt not null;
  key snapshot_id : sysuuid_x16 not null;
  journal_id : sysuuid_x16 not null;
  base_currency : waers not null;
  target_currency : waers not null;
  rate : dec18_6 not null;
  captured_at : timestampl not null;
  source : char20 not null;
}
```

#### ZEA_JOURNAL_HISTORY (전표 이력)

```sql
@EndUserText.label : '전표 이력'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_journal_history {
  key client : mandt not null;
  key history_id : sysuuid_x16 not null;
  journal_id : sysuuid_x16 not null;
  action_type : char20 not null;
  actor : syuname not null;
  payload : string;
  created_at : timestampl not null;
}
```

### Authorization Objects

#### ZJOURNAL (전표 관리 권한)

```abap
AUTHORIZATION-OBJECT ZJOURNAL
  OBJECT CLASS 'ZEA'
  TEXT '전표 관리 권한'
  FIELD ACTVT AS ACTVT_01 TEXT '활동'
  FIELD JTYPE AS CHAR10 TEXT '전표 유형'
  FIELD BUKRS AS BUKRS TEXT '회사 코드'
```

## Error Handling

### Error Codes and Messages

#### Message Class ZCM_JOURNAL

```abap
MESSAGE-ID zcm_journal.

MESSAGE e001(zcm_journal) WITH &1.
  "멱등키 &1가 이미 존재합니다"

MESSAGE e002(zcm_journal) WITH &1 &2.
  "차변 합계(&1)와 대변 합계(&2)가 일치하지 않습니다"

MESSAGE e003(zcm_journal) WITH &1.
  "계정 코드 &1가 유효하지 않습니다"

MESSAGE e004(zcm_journal) WITH &1.
  "코스트센터 &1가 유효하지 않습니다"

MESSAGE e005(zcm_journal) WITH &1.
  "환율 조회 실패: &1"

MESSAGE w001(zcm_journal) WITH &1.
  "환율 서비스 응답 지연으로 전일 환율(&1)을 사용합니다"

MESSAGE s001(zcm_journal) WITH &1.
  "전표 &1가 성공적으로 생성되었습니다"

MESSAGE s002(zcm_journal) WITH &1.
  "전표 &1 재처리가 완료되었습니다"
```

### Exception Classes

#### ZCX_JOURNAL_ERROR (전표 예외 클래스)

```abap
CLASS zcx_journal_error DEFINITION
  PUBLIC
  INHERITING FROM cx_static_check
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_t100_message.
    INTERFACES if_t100_dyn_msg.

    CONSTANTS:
      BEGIN OF validation_error,
        msgid TYPE symsgid VALUE 'ZCM_JOURNAL',
        msgno TYPE symsgno VALUE '001',
        attr1 TYPE scx_attrname VALUE 'IDEMPOTENT_KEY',
        attr2 TYPE scx_attrname VALUE '',
        attr3 TYPE scx_attrname VALUE '',
        attr4 TYPE scx_attrname VALUE '',
      END OF validation_error,

      BEGIN OF balance_mismatch,
        msgid TYPE symsgid VALUE 'ZCM_JOURNAL',
        msgno TYPE symsgno VALUE '002',
        attr1 TYPE scx_attrname VALUE 'DEBIT_AMOUNT',
        attr2 TYPE scx_attrname VALUE 'CREDIT_AMOUNT',
        attr3 TYPE scx_attrname VALUE '',
        attr4 TYPE scx_attrname VALUE '',
      END OF balance_mismatch.

    DATA: idempotent_key TYPE string,
          debit_amount TYPE curr23_2,
          credit_amount TYPE curr23_2.

    METHODS constructor
      IMPORTING
        textid LIKE if_t100_message=>t100key OPTIONAL
        previous LIKE previous OPTIONAL
        idempotent_key TYPE string OPTIONAL
        debit_amount TYPE curr23_2 OPTIONAL
        credit_amount TYPE curr23_2 OPTIONAL.

ENDCLASS.
```

## Testing Strategy

### Unit Tests

#### ZCL_TEST_JOURNAL_BEHAVIOR (Behavior Pool 테스트)

```abap
CLASS zcl_test_journal_behavior DEFINITION
  FOR TESTING
  DURATION SHORT
  RISK LEVEL HARMLESS.

  PRIVATE SECTION.
    DATA: environment TYPE REF TO if_cds_test_environment,
          journal_double TYPE REF TO if_cds_test_double.

    METHODS:
      setup,
      teardown,
      test_create_journal_success FOR TESTING,
      test_create_journal_duplicate_key FOR TESTING,
      test_validate_balance_mismatch FOR TESTING,
      test_retry_journal_success FOR TESTING.

ENDCLASS.

CLASS zcl_test_journal_behavior IMPLEMENTATION.

  METHOD setup.
    environment = cl_cds_test_environment=>create_for_multiple_cds(
      i_for_entities = VALUE #(
        ( i_for_entity = 'ZR_JOURNAL' )
        ( i_for_entity = 'ZR_JOURNAL_LINE' )
      )
    ).

    journal_double = environment->get_test_double( 'ZI_JOURNAL' ).
  ENDMETHOD.

  METHOD test_create_journal_success.
    " Given
    DATA(lt_test_data) = VALUE zea_journal_hdr_t(
      ( client = sy-mandt
        journal_id = cl_system_uuid=>create_uuid_x16_static( )
        source_doc_id = cl_system_uuid=>create_uuid_x16_static( )
        source_type = 'APPROVAL'
        status = 'PENDING'
        posting_date = sy-datum
        currency_code = 'KRW'
        total_debit = '1000000'
        total_credit = '1000000'
        idempotent_key = 'TEST_KEY_001'
        created_at = cl_abap_tstmp=>utclong2tstmp( utclong_current( ) )
        updated_at = cl_abap_tstmp=>utclong2tstmp( utclong_current( ) )
        created_by = sy-uname
        updated_by = sy-uname )
    ).

    journal_double->insert( lt_test_data ).

    " When
    MODIFY ENTITIES OF zr_journal
      ENTITY Journal
        CREATE FIELDS ( SourceDocId SourceType PostingDate CurrencyCode IdempotentKey )
        WITH VALUE #( (
          %cid = 'CID_001'
          SourceDocId = lt_test_data[ 1 ]-source_doc_id
          SourceType = 'APPROVAL'
          PostingDate = sy-datum
          CurrencyCode = 'KRW'
          IdempotentKey = 'TEST_KEY_002'
        ) )
      MAPPED DATA(ls_mapped)
      FAILED DATA(ls_failed)
      REPORTED DATA(ls_reported).

    " Then
    cl_abap_unit_assert=>assert_initial( ls_failed ).
    cl_abap_unit_assert=>assert_not_initial( ls_mapped-journal ).
  ENDMETHOD.

  METHOD test_create_journal_duplicate_key.
    " Given - 중복 키 테스트 데이터
    DATA(lt_test_data) = VALUE zea_journal_hdr_t(
      ( client = sy-mandt
        journal_id = cl_system_uuid=>create_uuid_x16_static( )
        idempotent_key = 'DUPLICATE_KEY'
        source_type = 'APPROVAL'
        status = 'SUCCESS' )
    ).

    journal_double->insert( lt_test_data ).

    " When - 동일한 멱등키로 생성 시도
    MODIFY ENTITIES OF zr_journal
      ENTITY Journal
        CREATE FIELDS ( SourceDocId SourceType IdempotentKey )
        WITH VALUE #( (
          %cid = 'CID_001'
          SourceDocId = cl_system_uuid=>create_uuid_x16_static( )
          SourceType = 'APPROVAL'
          IdempotentKey = 'DUPLICATE_KEY'
        ) )
      FAILED DATA(ls_failed)
      REPORTED DATA(ls_reported).

    " Then - 실패해야 함
    cl_abap_unit_assert=>assert_not_initial( ls_failed-journal ).
    cl_abap_unit_assert=>assert_not_initial( ls_reported-journal ).
  ENDMETHOD.

ENDCLASS.
```

### Integration Tests

#### ZCL_TEST_JOURNAL_INTEGRATION (통합 테스트)

```abap
CLASS zcl_test_journal_integration DEFINITION
  FOR TESTING
  DURATION MEDIUM
  RISK LEVEL HARMLESS.

  PRIVATE SECTION.
    METHODS:
      test_end_to_end_journal_creation FOR TESTING,
      test_retry_mechanism FOR TESTING,
      test_exchange_rate_capture FOR TESTING.

ENDCLASS.
```

## Deployment Considerations

### Transport Management

#### Development Package Structure

```
ZEACCOUNTING (Main Package)
├── ZEACCOUNTING_JOURNAL (Journal Module)
│   ├── Tables (ZEA_JOURNAL_*)
│   ├── CDS Views (ZI_*, ZR_*, ZC_*)
│   ├── Behavior Definitions
│   ├── Service Definitions
│   └── Classes (ZBP_*, ZCL_*)
├── ZEACCOUNTING_COMMON (Common Objects)
│   ├── Message Classes
│   ├── Exception Classes
│   └── Utility Classes
└── ZEACCOUNTING_AUTH (Authorization)
    ├── Authorization Objects
    └── Roles
```

#### Transport Sequence

1. **Transport 1**: Database Objects

   - Tables (ZEA*JOURNAL*\*)
   - Domains, Data Elements
   - Message Classes

2. **Transport 2**: CDS Views

   - Interface Views (ZI\_\*)
   - Root Views (ZR\_\*)
   - Consumption Views (ZC\_\*)

3. **Transport 3**: Behavior Layer

   - Behavior Definitions
   - Behavior Pools
   - Exception Classes

4. **Transport 4**: Service Layer

   - Service Definitions
   - Service Bindings
   - Metadata Extensions

5. **Transport 5**: Authorization
   - Authorization Objects
   - Roles and Profiles

### Configuration Management

#### Customizing Tables

**ZEA_JOURNAL_CONFIG (전표 설정)**

```sql
define table zea_journal_config {
  key client : mandt not null;
  key config_key : char30 not null;
  config_value : char100 not null;
  description : char255;
  active : abap_bool not null;
}
```

**Configuration Entries:**

- `RETRY_MAX_COUNT`: 최대 재시도 횟수 (기본값: 3)
- `RETRY_INTERVAL`: 재시도 간격(분) (기본값: 5)
- `BAPI_TIMEOUT`: BAPI 타임아웃(초) (기본값: 30)
- `EXCHANGE_RATE_SOURCE`: 환율 소스 (기본값: 'SAP_STANDARD')

### Monitoring and Logging

#### Application Log

```abap
" Application Log Object
OBJECT: ZJOURNAL
SUBOBJECT: CREATE, RETRY, ERROR

" Log Messages
MESSAGE i001(zcm_journal) WITH lv_journal_id INTO DATA(lv_msg).
CALL FUNCTION 'BAL_LOG_MSG_ADD'
  EXPORTING
    i_log_handle = lv_log_handle
    i_s_msg = VALUE #( msgty = 'I' msgid = 'ZCM_JOURNAL' msgno = '001' msgv1 = lv_journal_id ).
```

#### Performance Monitoring

```abap
" Custom Performance Metrics
DATA: lv_start_time TYPE timestampl,
      lv_end_time TYPE timestampl,
      lv_duration TYPE i.

GET TIME STAMP FIELD lv_start_time.
" Business Logic
GET TIME STAMP FIELD lv_end_time.

lv_duration = cl_abap_tstmp=>subtract(
  tstmp1 = lv_end_time
  tstmp2 = lv_start_time
).

" Log performance metrics
IF lv_duration > 2. " 2초 초과 시 경고
  MESSAGE w999(zcm_journal) WITH 'Performance warning' lv_duration.
ENDIF.
```

## Future Enhancements

### 1. Advanced Analytics

#### Real-time Dashboard

- SAP Analytics Cloud 연동
- 전표 생성 트렌드 분석
- 실패 패턴 분석
- 성능 메트릭 시각화

#### Predictive Analytics

- 전표 생성 실패 예측 모델
- 환율 변동 영향 분석
- 처리량 예측 및 용량 계획

### 2. AI/ML Integration

#### Intelligent Error Classification

- 실패 원인 자동 분류
- 해결 방법 추천 시스템
- 패턴 기반 자동 수정

#### Smart Validation

- 머신러닝 기반 이상 거래 탐지
- 계정 코드 자동 추천
- 원가 배부 최적화

### 3. Multi-ERP Support

#### Adapter Pattern

- 다중 ERP 시스템 지원
- 플러그인 아키텍처
- 표준 인터페이스 정의

#### Cloud Integration

- SAP BTP 연동
- 하이브리드 클라우드 지원
- API Management 활용

### 4. Advanced Workflow

#### Approval Workflow

- 전표 승인 워크플로우
- 다단계 검토 프로세스
- 자동 승인 규칙

#### Exception Handling

- 비즈니스 룰 엔진
- 예외 상황 자동 처리
- 에스컬레이션 메커니즘

이 설계 문서는 SAP RAP 아키텍처의 모든 계층을 포괄하며, 확장 가능하고 유지보수가 용이한 전표 관리 시스템을 제공합니다.
