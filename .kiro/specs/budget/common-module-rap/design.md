# Design Document

## Overview

본 문서는 Common Module의 SAP RAP 구현을 위한 상세 설계를 정의합니다. 공통코드 관리, 시스템 설정, ValueHelp, 첨부파일 관리, 로그 관리 등의 기능을 SAP 표준 기능과 커스텀 구현을 조합하여 제공합니다.

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Fiori Elements UI                        │
│  (List Report, Object Page, Value Help Dialog)              │
└─────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   OData V4 Service                          │
│  (Service Definition + Service Binding)                     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                RAP Business Object Layer                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Consumption  │  │ Consumption  │  │ Consumption  │     │
│  │ View (ZC_*)  │  │ View (ZC_*)  │  │ View (ZC_*)  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                 │                 │               │
│         ↓                 ↓                 ↓               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Root View    │  │ Root View    │  │ Root View    │     │
│  │ (ZR_*)       │  │ (ZR_*)       │  │ (ZR_*)       │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                 │                 │               │
│         ↓                 ↓                 ↓               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Interface    │  │ Interface    │  │ Interface    │     │
│  │ View (ZI_*)  │  │ View (ZI_*)  │  │ View (ZI_*)  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  Database Tables (ZEA_*)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Active Table │  │ Active Table │  │ Active Table │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Draft Table  │  │ Draft Table  │  │ Draft Table  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### RAP 3-Layer 아키텍처 원칙

#### 1. Interface View (ZI\_\*) - 데이터 계층

- **목적**: 데이터베이스 테이블과 1:1 매핑
- **책임**:
  - 필드명 변환 (snake_case → PascalCase)
  - Semantics 어노테이션 정의
  - 순수 데이터 매핑만 수행
- **금지사항**:
  - Association 정의 금지
  - 비즈니스 로직 금지
  - 계산 필드 금지

#### 2. Root View (ZR\_\*) - 비즈니스 로직 계층

- **목적**: 비즈니스 로직과 연관관계 정의
- **책임**:
  - Interface View 참조 (테이블 직접 참조 금지)
  - Association 정의 (부모-자식, 참조 관계)
  - Composition 정의 (부모-자식 강한 결합)
  - Value Help 정의
  - Behavior Definition 연결
- **원칙**:
  - 반드시 Interface View를 참조해야 함
  - 모든 연관관계는 이 레벨에서만 정의

#### 3. Consumption View (ZC\_\*) - 프레젠테이션 계층

- **목적**: UI 노출 및 사용자 인터페이스
- **책임**:
  - Root View Projection
  - UI 노출용 필드 선택
  - @Search 어노테이션
  - "redirected to" 구문으로 연관관계 리디렉션
- **원칙**:
  - 새로운 Association 정의 금지
  - Root View의 Association을 redirected to로만 사용

### ADT 자동 생성 후 수정 프로세스

#### Step 1: ADT Generate ABAP Repository Objects 실행

```
테이블 선택 (예: ZEA_CODE)
  ↓
Generate 실행
  ↓
자동 생성 파일:
  - ZR_EACODE (Root View - 테이블 직접 참조)
  - ZC_EACODE (Consumption View)
  - ZR_EACODE.bdef (Behavior Definition)
  - ZC_EACODE.bdef (Projection Behavior)
  - ZBP_R_EACODE (Behavior Implementation)
  - ZBP_C_EACODE (Projection Behavior Implementation)
  - ZC_EACODE.ddlx (Metadata Extension)
  - ZUI_EACODE_O4 (Service Definition)
  - ZUI_EACODE_O4 (Service Binding)
  - Access Control (DCLS)
```

#### Step 2: Interface View 수동 생성 (필수)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 인터페이스 뷰'
define view entity ZI_EACODE
  as select from zea_code
{
  key code_id               as CodeId,
      code_group            as CodeGroup,
      code_value            as CodeValue,
      code_name_ko          as CodeNameKo,
      code_name_en          as CodeNameEn,
      code_desc             as CodeDesc,
      parent_code_id        as ParentCodeId,
      sort_order            as SortOrder,
      is_system             as IsSystem,
      is_active             as IsActive,

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt
}
```

#### Step 3: Root View 수정 (필수)

```abap
// 수정 전 (ADT 자동 생성)
define root view entity ZR_EACODE
  as select from ZEA_CODE  // ❌ 테이블 직접 참조
{
  ...
}

// 수정 후 (Interface View 참조)
define root view entity ZR_EACODE
  as select from ZI_EACODE  // ✅ Interface View 참조
  association [0..1] to ZR_EACODE as _ParentCode
    on $projection.ParentCodeId = _ParentCode.CodeId
{
  key CodeId,
      CodeGroup,
      CodeValue,
      CodeNameKo,
      CodeNameEn,
      CodeDesc,
      ParentCodeId,
      SortOrder,
      IsSystem,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // 연관관계
      _ParentCode
}
```

#### Step 4: Behavior Definition 수정

```abap
// Validation, Determination, Action 추가
managed implementation in class zbp_r_eacode unique;
strict ( 2 );
with draft;

define behavior for ZR_EACODE alias ZrEacode
persistent table zea_code
draft table zeacode_d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  field ( readonly ) CodeId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) CodeGroup, CodeValue, CodeNameKo, IsActive;

  // Validation 추가
  validation validateCodeGroup on save { field CodeGroup; }
  validation validateCodeValue on save { field CodeValue; }
  validation validateParentCode on save { field ParentCodeId; }
  validation validateSystemCode on save { field IsSystem; }

  // Determination 추가
  determination setDefaultValues on modify { create; }
  determination checkDuplicateCode on save { field CodeGroup, CodeValue; }

  // Action 추가
  action ( features : instance ) setActive result [1] $self;
  action ( features : instance ) setInactive result [1] $self;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  mapping for zea_code
  {
    CodeId = code_id;
    CodeGroup = code_group;
    CodeValue = code_value;
    CodeNameKo = code_name_ko;
    CodeNameEn = code_name_en;
    CodeDesc = code_desc;
    ParentCodeId = parent_code_id;
    SortOrder = sort_order;
    IsSystem = is_system;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

#### Step 5: Behavior Implementation 구현

```abap
// zbp_r_eacode.clas.locals_imp.abap
CLASS lhc_zr_eacode DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS validateCodeGroup FOR VALIDATE ON SAVE
      IMPORTING keys FOR ZrEacode~validateCodeGroup.

    METHODS validateCodeValue FOR VALIDATE ON SAVE
      IMPORTING keys FOR ZrEacode~validateCodeValue.

    METHODS validateParentCode FOR VALIDATE ON SAVE
      IMPORTING keys FOR ZrEacode~validateParentCode.

    METHODS validateSystemCode FOR VALIDATE ON SAVE
      IMPORTING keys FOR ZrEacode~validateSystemCode.

    METHODS setDefaultValues FOR DETERMINE ON MODIFY
      IMPORTING keys FOR ZrEacode~setDefaultValues.

    METHODS checkDuplicateCode FOR DETERMINE ON SAVE
      IMPORTING keys FOR ZrEacode~checkDuplicateCode.

    METHODS setActive FOR MODIFY
      IMPORTING keys FOR ACTION ZrEacode~setActive RESULT result.

    METHODS setInactive FOR MODIFY
      IMPORTING keys FOR ACTION ZrEacode~setInactive RESULT result.
ENDCLASS.

CLASS lhc_zr_eacode IMPLEMENTATION.
  METHOD validateCodeGroup.
    " 코드 그룹 유효성 검증 로직
  ENDMETHOD.

  METHOD setDefaultValues.
    " UUID 생성 및 기본값 설정
  ENDMETHOD.

  METHOD setActive.
    " 활성화 로직
  ENDMETHOD.
ENDCLASS.
```

#### Step 6: Metadata Extension 개선

```abap
// 한글 레이블 및 UI 최적화
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '공통코드',
    typeNamePlural: '공통코드 목록',
    title: { type: #STANDARD, value: 'CodeNameKo' }
  }
}
annotate view ZC_EACODE with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    }
  ]

  @UI: {
    lineItem: [ { position: 10, importance: #HIGH, label: '코드 그룹' } ],
    identification: [ { position: 10, label: '코드 그룹' } ],
    selectionField: [ { position: 10 } ]
  }
  @EndUserText.label: '코드 그룹'
  CodeGroup;

  @UI: {
    lineItem: [ { position: 20, importance: #HIGH, label: '코드 값' } ],
    identification: [ { position: 20, label: '코드 값' } ]
  }
  @EndUserText.label: '코드 값'
  CodeValue;

  @UI: {
    lineItem: [ { position: 30, importance: #HIGH, label: '코드 이름' } ],
    identification: [ { position: 30, label: '코드 이름' } ]
  }
  @EndUserText.label: '코드 이름'
  CodeNameKo;

  @UI: {
    lineItem: [ { position: 40, label: '영문 이름' } ],
    identification: [ { position: 40, label: '영문 이름' } ]
  }
  @EndUserText.label: '영문 이름'
  CodeNameEn;

  @UI: {
    identification: [ { position: 50, label: '설명' } ]
  }
  @EndUserText.label: '설명'
  CodeDesc;

  @UI: {
    lineItem: [ { position: 50, label: '정렬 순서' } ],
    identification: [ { position: 60, label: '정렬 순서' } ]
  }
  @EndUserText.label: '정렬 순서'
  SortOrder;

  @UI: {
    lineItem: [ { position: 60, importance: #HIGH, label: '사용 여부' } ],
    identification: [ { position: 70, label: '사용 여부' } ],
    selectionField: [ { position: 20 } ]
  }
  @EndUserText.label: '사용 여부'
  IsActive;
}
```

### Package Structure

```
ZEA_DMO_CMM (Common Module Domain Objects)
├── Domains
│   ├── ZE_CODE_GRP (기존 활용)
│   ├── ZE_CODE_VAL (기존 활용)
│   ├── ZE_CODE_NM (기존 활용)
│   ├── ZE_STATUS (기존 활용)
│   ├── ZE_DISP_ORD (기존 활용)
│   ├── ZE_SETTING_KEY (신규)
│   ├── ZE_SETTING_VAL (신규)
│   ├── ZE_SETTING_TYPE (신규)
│   ├── ZE_LOG_LEVEL (신규)
│   ├── ZE_LOG_MODULE (신규)
│   └── ZE_FILE_TYPE (신규)
└── Data Elements
    ├── ZE_CODE_GRP (기존 활용)
    ├── ZE_CODE_VAL (기존 활용)
    ├── ZE_CODE_NM (기존 활용)
    ├── ZE_STATUS (기존 활용)
    ├── ZE_DISP_ORD (기존 활용)
    ├── ZE_SETTING_KEY (신규)
    ├── ZE_SETTING_VAL (신규)
    ├── ZE_SETTING_TYPE (신규)
    ├── ZE_LOG_LEVEL (신규)
    ├── ZE_LOG_MODULE (신규)
    └── ZE_FILE_TYPE (신규)

ZEA_CMM (Common Module)
├── Tables
│   ├── ZEA_CODE (공통코드)
│   ├── ZEACODE_D (공통코드 Draft)
│   ├── ZEA_SETTING (시스템 설정)
│   ├── ZEA_SETTING_D (시스템 설정 Draft)
│   ├── ZEA_FILE (첨부파일)
│   ├── ZEA_FILE_D (첨부파일 Draft)
│   ├── ZEA_LOG (로그)
│   └── ZEA_FISCAL_YEAR (회계연도)
├── CDS Views
│   ├── Interface Views (ZI_*)
│   │   ├── ZI_EACODE (수동 생성 필요)
│   │   ├── ZI_SETTING (수동 생성 필요)
│   │   └── ZI_FISCAL_YEAR (수동 생성 필요)
│   ├── Root Views (ZR_*)
│   │   ├── ZR_EACODE (ADT 자동 생성 → 수정 필요)
│   │   ├── ZR_SETTING (ADT 자동 생성 → 수정 필요)
│   │   └── ZR_FISCAL_YEAR (ADT 자동 생성 → 수정 필요)
│   └── Consumption Views (ZC_*)
│       ├── ZC_EACODE (ADT 자동 생성 → 개선 필요)
│       ├── ZC_SETTING (ADT 자동 생성 → 개선 필요)
│       └── ZC_FISCAL_YEAR (ADT 자동 생성 → 개선 필요)
├── Behavior Definitions
│   ├── ZR_EACODE.bdef (ADT 자동 생성 → 수정 필요)
│   ├── ZC_EACODE.bdef (ADT 자동 생성)
│   ├── ZR_SETTING.bdef (ADT 자동 생성 → 수정 필요)
│   ├── ZC_SETTING.bdef (ADT 자동 생성)
│   ├── ZR_FISCAL_YEAR.bdef (ADT 자동 생성 → 수정 필요)
│   └── ZC_FISCAL_YEAR.bdef (ADT 자동 생성)
├── Behavior Implementations
│   ├── ZBP_R_EACODE (ADT 자동 생성 → locals_imp 구현 필요)
│   ├── ZBP_C_EACODE (ADT 자동 생성)
│   ├── ZBP_R_SETTING (ADT 자동 생성 → locals_imp 구현 필요)
│   ├── ZBP_C_SETTING (ADT 자동 생성)
│   ├── ZBP_R_FISCAL_YEAR (ADT 자동 생성 → locals_imp 구현 필요)
│   └── ZBP_C_FISCAL_YEAR (ADT 자동 생성)
├── Access Control (DCLS)
│   ├── ZR_EACODE.dcls (ADT 자동 생성)
│   ├── ZC_EACODE.dcls (ADT 자동 생성)
│   ├── ZR_SETTING.dcls (ADT 자동 생성)
│   ├── ZC_SETTING.dcls (ADT 자동 생성)
│   ├── ZR_FISCAL_YEAR.dcls (ADT 자동 생성)
│   └── ZC_FISCAL_YEAR.dcls (ADT 자동 생성)
├── Metadata Extensions (DDLX)
│   ├── ZC_EACODE.ddlx (ADT 자동 생성 → 개선 필요)
│   ├── ZC_SETTING.ddlx (ADT 자동 생성 → 개선 필요)
│   └── ZC_FISCAL_YEAR.ddlx (ADT 자동 생성 → 개선 필요)
├── Service Definitions
│   ├── ZUI_EACODE_O4 (ADT 자동 생성)
│   ├── ZUI_SETTING_O4 (ADT 자동 생성)
│   ├── ZUI_FISCAL_YEAR_O4 (ADT 자동 생성)
│   └── ZUI_CMM_COMMON (통합 서비스 - 수동 생성 선택적)
└── Service Bindings
    ├── ZUI_EACODE_O4 (ADT 자동 생성)
    ├── ZUI_SETTING_O4 (ADT 자동 생성)
    ├── ZUI_FISCAL_YEAR_O4 (ADT 자동 생성)
    └── ZUI_CMM_COMMON_O4 (통합 서비스 - 수동 생성 선택적)
```

## Domain and Data Element Design

### 기존 도메인 활용 (zea_dmo 패키지)

| 도메인명      | 데이터 타입 | 길이 | 설명            | 용도                      |
| ------------- | ----------- | ---- | --------------- | ------------------------- |
| ZE_CODE_GRP   | CHAR        | 20   | 코드 그룹       | 공통코드 그룹 식별자      |
| ZE_CODE_VAL   | CHAR        | 20   | 코드 값         | 공통코드 값               |
| ZE_CODE_NM    | CHAR        | 100  | 코드 이름       | 공통코드 이름 (한글/영문) |
| ZE_CODE_TXT   | CHAR        | 200  | 코드 텍스트     | 공통코드 설명             |
| ZE_STATUS     | CHAR        | 1    | 상태            | 사용(Y)/미사용(N)         |
| ZE_DISP_ORD   | NUMC        | 3    | 표시 순서       | 정렬 순서 (001-999)       |
| ZE_DISP_ORD4  | NUMC        | 4    | 표시 순서 4자리 | 정렬 순서 (0001-9999)     |
| ZE_DESC       | CHAR        | 1000 | 설명            | 상세 설명                 |
| ZE_FLAG       | CHAR        | 1    | 플래그          | X/공백                    |
| ZE_YEAR       | NUMC        | 4    | 연도            | 회계연도 (YYYY)           |
| ZE_VALID_FROM | DATS        | 8    | 유효 시작일     | YYYYMMDD                  |
| ZE_VALID_TO   | DATS        | 8    | 유효 종료일     | YYYYMMDD                  |

### 신규 도메인 정의 (zea_dmo_cmm 패키지)

#### 1. ZE_SETTING_KEY (시스템 설정 키)

```xml
<DD01V>
  <DOMNAME>ZE_SETTING_KEY</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000050</LENG>
  <OUTPUTLEN>000050</OUTPUTLEN>
  <DDTEXT>System Setting Key</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 2. ZE_SETTING_VAL (시스템 설정 값)

```xml
<DD01V>
  <DOMNAME>ZE_SETTING_VAL</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000500</LENG>
  <OUTPUTLEN>000500</OUTPUTLEN>
  <DDTEXT>System Setting Value</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 3. ZE_SETTING_TYPE (시스템 설정 타입)

```xml
<DD01V>
  <DOMNAME>ZE_SETTING_TYPE</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000010</LENG>
  <OUTPUTLEN>000010</OUTPUTLEN>
  <VALEXI>X</VALEXI>
  <DDTEXT>System Setting Type</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
<DD07V_TAB>
  <DD07V>
    <DOMNAME>ZE_SETTING_TYPE</DOMNAME>
    <VALPOS>0001</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>STRING</DOMVALUE_L>
    <DDTEXT>문자열</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_SETTING_TYPE</DOMNAME>
    <VALPOS>0002</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>NUMBER</DOMVALUE_L>
    <DDTEXT>숫자</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_SETTING_TYPE</DOMNAME>
    <VALPOS>0003</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>BOOLEAN</DOMVALUE_L>
    <DDTEXT>불린</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_SETTING_TYPE</DOMNAME>
    <VALPOS>0004</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>JSON</DOMVALUE_L>
    <DDTEXT>JSON</DDTEXT>
  </DD07V>
</DD07V_TAB>
```

#### 4. ZE_LOG_LEVEL (로그 레벨)

```xml
<DD01V>
  <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000005</LENG>
  <OUTPUTLEN>000005</OUTPUTLEN>
  <VALEXI>X</VALEXI>
  <DDTEXT>Log Level</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
<DD07V_TAB>
  <DD07V>
    <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
    <VALPOS>0001</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>ERROR</DOMVALUE_L>
    <DDTEXT>오류</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
    <VALPOS>0002</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>WARN</DOMVALUE_L>
    <DDTEXT>경고</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
    <VALPOS>0003</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>INFO</DOMVALUE_L>
    <DDTEXT>정보</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
    <VALPOS>0004</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>DEBUG</DOMVALUE_L>
    <DDTEXT>디버그</DDTEXT>
  </DD07V>
</DD07V_TAB>
```

#### 5. ZE_LOG_MODULE (로그 모듈)

```xml
<DD01V>
  <DOMNAME>ZE_LOG_MODULE</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000020</LENG>
  <OUTPUTLEN>000020</OUTPUTLEN>
  <DDTEXT>Log Module Name</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 6. ZE_FILE_TYPE (파일 타입)

```xml
<DD01V>
  <DOMNAME>ZE_FILE_TYPE</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000010</LENG>
  <OUTPUTLEN>000010</OUTPUTLEN>
  <VALEXI>X</VALEXI>
  <DDTEXT>File Type</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
<DD07V_TAB>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0001</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>PDF</DOMVALUE_L>
    <DDTEXT>PDF</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0002</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>DOC</DOMVALUE_L>
    <DDTEXT>Word</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0003</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>DOCX</DOMVALUE_L>
    <DDTEXT>Word (DOCX)</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0004</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>XLS</DOMVALUE_L>
    <DDTEXT>Excel</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0005</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>XLSX</DOMVALUE_L>
    <DDTEXT>Excel (XLSX)</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0006</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>JPG</DOMVALUE_L>
    <DDTEXT>JPEG Image</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0007</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>PNG</DOMVALUE_L>
    <DDTEXT>PNG Image</DDTEXT>
  </DD07V>
</DD07V_TAB>
```

#### 7. ZE_SETTING_CATE (시스템 설정 카테고리)

```xml
<DD01V>
  <DOMNAME>ZE_SETTING_CATE</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000020</LENG>
  <OUTPUTLEN>000020</OUTPUTLEN>
  <DDTEXT>Setting Category</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 8. ZE_FILE_SIZE (파일 크기)

```xml
<DD01V>
  <DOMNAME>ZE_FILE_SIZE</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>INT8</DATATYPE>
  <LENG>000019</LENG>
  <OUTPUTLEN>000019</OUTPUTLEN>
  <DDTEXT>File Size (Bytes)</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 9. ZE_FILE_PATH (파일 경로)

```xml
<DD01V>
  <DOMNAME>ZE_FILE_PATH</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000255</LENG>
  <OUTPUTLEN>000255</OUTPUTLEN>
  <DDTEXT>File Path</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 10. ZE_FISCAL_STATUS (회계연도 상태)

```xml
<DD01V>
  <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000010</LENG>
  <OUTPUTLEN>000010</OUTPUTLEN>
  <VALEXI>X</VALEXI>
  <DDTEXT>Fiscal Year Status</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
<DD07V_TAB>
  <DD07V>
    <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
    <VALPOS>0001</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>OPEN</DOMVALUE_L>
    <DDTEXT>개방</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
    <VALPOS>0002</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>CLOSED</DOMVALUE_L>
    <DDTEXT>마감</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
    <VALPOS>0003</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>CURRENT</DOMVALUE_L>
    <DDTEXT>현재</DDTEXT>
  </DD07V>
</DD07V_TAB>
```

### 데이터 엘리먼트 정의

모든 도메인에 대응하는 데이터 엘리먼트를 생성합니다. 데이터 엘리먼트는 도메인과 동일한 이름을 사용하며, 필드 레이블(SCRTEXT_S/M/L)을 한글로 정의합니다.

예시 (ZE_SETTING_KEY):

```xml
<DD04V>
  <ROLLNAME>ZE_SETTING_KEY</ROLLNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DOMNAME>ZE_SETTING_KEY</DOMNAME>
  <HEADLEN>55</HEADLEN>
  <SCRLEN1>10</SCRLEN1>
  <SCRLEN2>20</SCRLEN2>
  <SCRLEN3>40</SCRLEN3>
  <DDTEXT>시스템 설정 키</DDTEXT>
  <REPTEXT>설정 키</REPTEXT>
  <SCRTEXT_S>설정키</SCRTEXT_S>
  <SCRTEXT_M>시스템 설정 키</SCRTEXT_M>
  <SCRTEXT_L>시스템 설정 키</SCRTEXT_L>
  <DTELMASTER>E</DTELMASTER>
  <REFKIND>D</REFKIND>
  <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
</DD04V>
```

## Database Tables

### 1. ZEA_CODE (공통코드)

공통코드 마스터 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명                      |
| --------------------- | ----------------------------- | --- | ---- | ------------------------- |
| client                | abap.clnt                     | X   | X    | 클라이언트                |
| code_id               | sysuuid_x16                   | X   | X    | 코드 ID (UUID)            |
| code_group            | ze_code_grp                   |     | X    | 코드 그룹                 |
| code_value            | ze_code_val                   |     | X    | 코드 값                   |
| code_name_ko          | ze_code_nm                    |     | X    | 코드 이름 (한글)          |
| code_name_en          | ze_code_nm                    |     |      | 코드 이름 (영문)          |
| code_desc             | ze_code_txt                   |     |      | 코드 설명                 |
| parent_code_id        | sysuuid_x16                   |     |      | 상위 코드 ID              |
| sort_order            | ze_disp_ord                   |     |      | 정렬 순서                 |
| is_system             | ze_flag                       |     |      | 시스템 코드 여부 (X/공백) |
| is_active             | ze_status                     |     | X    | 사용 여부 (Y/N)           |
| created_by            | abp_creation_user             |     | X    | 생성자                    |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시                  |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자               |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시             |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시        |

#### DDL 정의

```abap
@EndUserText.label : '공통코드'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_code {

  key client              : abap.clnt not null;
  key code_id             : sysuuid_x16 not null;
  code_group              : ze_code_grp not null;
  code_value              : ze_code_val not null;
  code_name_ko            : ze_code_nm not null;
  code_name_en            : ze_code_nm;
  code_desc               : ze_code_txt;
  @AbapCatalog.foreignKey.screenCheck : false
  parent_code_id          : sysuuid_x16
    with foreign key [0..*,0..1] zea_code
      where client = zea_code.client
        and code_id = zea_code.parent_code_id;
  sort_order              : ze_disp_ord;
  is_system               : ze_flag;
  is_active               : ze_status not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 2. ZEA_CODE_D (공통코드 Draft)

공통코드 Draft 테이블 (Managed Draft 지원)

```abap
@EndUserText.label : '공통코드 Draft'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_code_d {

  key client              : abap.clnt not null;
  key code_id             : sysuuid_x16 not null;
  code_group              : ze_code_grp;
  code_value              : ze_code_val;
  code_name_ko            : ze_code_nm;
  code_name_en            : ze_code_nm;
  code_desc               : ze_code_txt;
  parent_code_id          : sysuuid_x16;
  sort_order              : ze_disp_ord;
  is_system               : ze_flag;
  is_active               : ze_status;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
  "%admin"                : include sych_bdl_draft_admin_inc;

}
```

### 3. ZEA_SETTING (시스템 설정)

시스템 전역 설정 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명                                   |
| --------------------- | ----------------------------- | --- | ---- | -------------------------------------- |
| client                | abap.clnt                     | X   | X    | 클라이언트                             |
| setting_id            | sysuuid_x16                   | X   | X    | 설정 ID (UUID)                         |
| setting_key           | ze_setting_key                |     | X    | 설정 키                                |
| setting_value         | ze_setting_val                |     | X    | 설정 값                                |
| setting_type          | ze_setting_type               |     | X    | 설정 타입 (STRING/NUMBER/BOOLEAN/JSON) |
| setting_category      | ze_setting_cate               |     |      | 설정 카테고리                          |
| setting_desc          | ze_desc                       |     |      | 설정 설명                              |
| is_editable           | ze_flag                       |     |      | 편집 가능 여부 (X/공백)                |
| is_public             | ze_flag                       |     |      | 공개 여부 (X/공백)                     |
| is_active             | ze_status                     |     | X    | 사용 여부 (Y/N)                        |
| created_by            | abp_creation_user             |     | X    | 생성자                                 |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시                               |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자                            |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시                          |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시                     |

#### DDL 정의

```abap
@EndUserText.label : '시스템 설정'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_setting {

  key client              : abap.clnt not null;
  key setting_id          : sysuuid_x16 not null;
  @AbapCatalog.uniqueKey : 'SETTING_KEY_UNIQUE'
  setting_key             : ze_setting_key not null;
  setting_value           : ze_setting_val not null;
  setting_type            : ze_setting_type not null;
  setting_category        : ze_setting_cate;
  setting_desc            : ze_desc;
  is_editable             : ze_flag;
  is_public               : ze_flag;
  is_active               : ze_status not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 4. ZEA_SETTING_D (시스템 설정 Draft)

```abap
@EndUserText.label : '시스템 설정 Draft'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_setting_d {

  key client              : abap.clnt not null;
  key setting_id          : sysuuid_x16 not null;
  setting_key             : ze_setting_key;
  setting_value           : ze_setting_val;
  setting_type            : ze_setting_type;
  setting_category        : ze_setting_cate;
  setting_desc            : ze_desc;
  is_editable             : ze_flag;
  is_public               : ze_flag;
  is_active               : ze_status;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
  "%admin"                : include sych_bdl_draft_admin_inc;

}
```

### 5. ZEA_FILE (첨부파일)

첨부파일 메타데이터 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명                       |
| --------------------- | ----------------------------- | --- | ---- | -------------------------- |
| client                | abap.clnt                     | X   | X    | 클라이언트                 |
| file_id               | sysuuid_x16                   | X   | X    | 파일 ID (UUID)             |
| file_name             | abap.char(255)                |     | X    | 파일명                     |
| file_type             | ze_file_type                  |     | X    | 파일 타입 (PDF/DOC/XLS 등) |
| file_size             | ze_file_size                  |     | X    | 파일 크기 (Bytes)          |
| file_path             | ze_file_path                  |     | X    | 파일 경로 (Storage)        |
| mime_type             | abap.char(100)                |     |      | MIME 타입                  |
| entity_type           | abap.char(30)                 |     |      | 연결 엔티티 타입           |
| entity_id             | sysuuid_x16                   |     |      | 연결 엔티티 ID             |
| version               | ze_version                    |     |      | 파일 버전                  |
| is_virus_scanned      | ze_flag                       |     |      | 바이러스 스캔 여부         |
| is_active             | ze_status                     |     | X    | 사용 여부 (Y/N)            |
| created_by            | abp_creation_user             |     | X    | 생성자                     |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시                   |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자                |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시              |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시         |

#### DDL 정의

```abap
@EndUserText.label : '첨부파일'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_file {

  key client              : abap.clnt not null;
  key file_id             : sysuuid_x16 not null;
  file_name               : abap.char(255) not null;
  file_type               : ze_file_type not null;
  file_size               : ze_file_size not null;
  file_path               : ze_file_path not null;
  mime_type               : abap.char(100);
  entity_type             : abap.char(30);
  entity_id               : sysuuid_x16;
  version                 : ze_version;
  is_virus_scanned        : ze_flag;
  is_active               : ze_status not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 6. ZEA_FILE_D (첨부파일 Draft)

```abap
@EndUserText.label : '첨부파일 Draft'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_file_d {

  key client              : abap.clnt not null;
  key file_id             : sysuuid_x16 not null;
  file_name               : abap.char(255);
  file_type               : ze_file_type;
  file_size               : ze_file_size;
  file_path               : ze_file_path;
  mime_type               : abap.char(100);
  entity_type             : abap.char(30);
  entity_id               : sysuuid_x16;
  version                 : ze_version;
  is_virus_scanned        : ze_flag;
  is_active               : ze_status;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
  "%admin"                : include sych_bdl_draft_admin_inc;

}
```

### 7. ZEA_LOG (로그)

시스템 로그 테이블 (읽기 전용)

#### 필드 정의

| 필드명      | 데이터 엘리먼트     | 키  | 필수 | 설명                              |
| ----------- | ------------------- | --- | ---- | --------------------------------- |
| client      | abap.clnt           | X   | X    | 클라이언트                        |
| log_id      | sysuuid_x16         | X   | X    | 로그 ID (UUID)                    |
| log_level   | ze_log_level        |     | X    | 로그 레벨 (ERROR/WARN/INFO/DEBUG) |
| log_module  | ze_log_module       |     | X    | 모듈명                            |
| log_message | abap.char(500)      |     | X    | 로그 메시지                       |
| log_detail  | abap.string(0)      |     |      | 로그 상세 (JSON)                  |
| user_id     | syuname             |     |      | 사용자 ID                         |
| created_at  | abp_creation_tstmpl |     | X    | 생성일시                          |

#### DDL 정의

```abap
@EndUserText.label : '시스템 로그'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #DISPLAY_ONLY
define table zea_log {

  key client              : abap.clnt not null;
  key log_id              : sysuuid_x16 not null;
  log_level               : ze_log_level not null;
  log_module              : ze_log_module not null;
  log_message             : abap.char(500) not null;
  log_detail              : abap.string(0);
  user_id                 : syuname;
  created_at              : abp_creation_tstmpl not null;

}
```

### 8. ZEA_FISCAL_YEAR (회계연도)

회계연도 마스터 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명                       |
| --------------------- | ----------------------------- | --- | ---- | -------------------------- |
| client                | abap.clnt                     | X   | X    | 클라이언트                 |
| fiscal_year_id        | sysuuid_x16                   | X   | X    | 회계연도 ID (UUID)         |
| fiscal_year           | ze_year                       |     | X    | 회계연도 (YYYY)            |
| start_date            | ze_valid_from                 |     | X    | 시작일                     |
| end_date              | ze_valid_to                   |     | X    | 종료일                     |
| fiscal_status         | ze_fiscal_status              |     | X    | 상태 (OPEN/CLOSED/CURRENT) |
| is_current            | ze_flag                       |     |      | 현재 회계연도 여부         |
| description           | ze_desc                       |     |      | 설명                       |
| created_by            | abp_creation_user             |     | X    | 생성자                     |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시                   |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자                |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시              |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시         |

#### DDL 정의

```abap
@EndUserText.label : '회계연도'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_fiscal_year {

  key client              : abap.clnt not null;
  key fiscal_year_id      : sysuuid_x16 not null;
  @AbapCatalog.uniqueKey : 'FISCAL_YEAR_UNIQUE'
  fiscal_year             : ze_year not null;
  start_date              : ze_valid_from not null;
  end_date                : ze_valid_to not null;
  fiscal_status           : ze_fiscal_status not null;
  is_current              : ze_flag;
  description             : ze_desc;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

## RAP Object File Structure

SAP RAP 개발 시 각 오브젝트 타입별로 생성해야 하는 파일 구조는 다음과 같습니다.

### 기본 구조 개요

SAP RAP은 크게 **BO 구조 (Business Object Structure)** 를 기준으로 아래 세 그룹의 오브젝트를 가집니다:

| 구분             | 주요 오브젝트                                | 역할 요약                                          |
| ---------------- | -------------------------------------------- | -------------------------------------------------- |
| 데이터 정의 계층 | Table, Interface CDS, Projection CDS         | DB Table과 Entity 구조 정의                        |
| 비헤이비어 계층  | Behavior Definition, Behavior Implementation | Create/Update/Delete/Draft 등 트랜잭션 로직 정의   |
| 서비스 계층      | Service Definition, Service Binding          | 외부로 노출(API/Fiori App)할 Entity 정의 및 바인딩 |

### 계층 간 연계 관계

```
DB Table
   ↓
Interface CDS (ZI_*)
   ↓
Root CDS (ZR_*) + Behavior Definition
   ↓
Behavior Implementation (Class)
   ↓
Consumption CDS (ZC_*)
   ↓
Service Definition
   ↓
Service Binding
```

### 1. Interface View (ZI\_\*)

Interface View는 데이터베이스 테이블과 직접 매핑되는 기본 뷰입니다.

**필수 파일:**

- `{view_name}.ddls.asddls` - CDS View 소스 코드
- `{view_name}.ddls.xml` - CDS View 메타데이터

**파일 예시:**

```
zi_code.ddls.asddls    // CDS View 정의
zi_code.ddls.xml       // 메타데이터 (DDLNAME, DDTEXT, SOURCE_TYPE)
```

**XML 메타데이터 구조:**

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DDLS" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DDLS>
    <DDLNAME>ZI_CODE</DDLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DDTEXT>공통코드 - 인터페이스 뷰</DDTEXT>
    <SOURCE_TYPE>V</SOURCE_TYPE>
   </DDLS>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 2. Root View (ZR\_\*)

Root View는 비즈니스 로직과 연관관계를 정의하는 뷰입니다.

**필수 파일:**

- `{view_name}.ddls.asddls` - CDS View 소스 코드
- `{view_name}.ddls.xml` - CDS View 메타데이터

**파일 예시:**

```
zr_code.ddls.asddls    // CDS View 정의 (associations 포함)
zr_code.ddls.xml       // 메타데이터
```

### 3. Consumption View (ZC\_\*)

Consumption View는 UI에 노출되는 프로젝션 뷰입니다.

**필수 파일:**

- `{view_name}.ddls.asddls` - CDS View 소스 코드
- `{view_name}.ddls.xml` - CDS View 메타데이터

**파일 예시:**

```
zc_code.ddls.asddls    // Projection View 정의
zc_code.ddls.xml       // 메타데이터
```

### 4. Behavior Definition (BDEF)

Behavior Definition은 CRUD 작업, Validation, Determination, Action을 정의합니다.

**필수 파일:**

- `{view_name}.bdef.asddls` - Behavior Definition 소스 코드
- `{view_name}.bdef.xml` - Behavior Definition 메타데이터

**파일 예시:**

```
zr_code.bdef.asddls    // Behavior Definition
zr_code.bdef.xml       // 메타데이터
```

**XML 메타데이터 구조:**

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_BDEF" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <BDEF>
    <NAME>ZR_CODE</NAME>
    <DESCRIPTION>공통코드 Behavior Definition</DESCRIPTION>
   </BDEF>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 5. Behavior Implementation (ZBP\_\*)

Behavior Implementation은 Validation, Determination, Action의 실제 로직을 구현하는 ABAP 클래스입니다.

**필수 파일:**

- `{class_name}.clas.abap` - 클래스 정의 및 구현
- `{class_name}.clas.locals_imp.abap` - Local Implementation (선택적)
- `{class_name}.clas.testclasses.abap` - Unit Test 클래스 (선택적)
- `{class_name}.clas.xml` - 클래스 메타데이터

**파일 예시:**

```
zbp_r_code.clas.abap              // Behavior Pool 클래스
zbp_r_code.clas.locals_imp.abap   // Local Implementation
zbp_r_code.clas.testclasses.abap  // Unit Tests
zbp_r_code.clas.xml               // 메타데이터
```

### 6. Metadata Extension (DDLX)

Metadata Extension은 UI Annotations를 정의합니다.

**필수 파일:**

- `{view_name}.ddlx.asddlxs` - Metadata Extension 소스 코드
- `{view_name}.ddlx.xml` - Metadata Extension 메타데이터

**파일 예시:**

```
zc_code.ddlx.asddlxs   // UI Annotations
zc_code.ddlx.xml       // 메타데이터
```

### 7. Service Definition (SRVD)

Service Definition은 OData 서비스에 노출할 엔티티를 정의합니다.

**필수 파일:**

- `{service_name}.srvd.srvdsrv` - Service Definition 소스 코드
- `{service_name}.srvd.xml` - Service Definition 메타데이터

**파일 예시:**

```
zui_cmm_common.srvd.srvdsrv   // Service Definition
zui_cmm_common.srvd.xml       // 메타데이터
```

### 8. Service Binding (SRVB)

Service Binding은 Service Definition을 OData 프로토콜에 바인딩합니다.

**필수 파일:**

- `{binding_name}.srvb.xml` - Service Binding 메타데이터

**파일 예시:**

```
zui_cmm_common_o4.srvb.xml    // OData V4 Service Binding
```

### 파일 생성 체크리스트

각 RAP 오브젝트를 생성할 때 다음 파일들이 모두 생성되었는지 확인해야 합니다:

| 오브젝트 타입             | .asddls/.abap | .xml | .locals_imp.abap | .testclasses.abap | 비고                    |
| ------------------------- | ------------- | ---- | ---------------- | ----------------- | ----------------------- |
| Interface View (ZI\_\*)   | ✓             | ✓    | -                | -                 | 2개 파일                |
| Root View (ZR\_\*)        | ✓             | ✓    | -                | -                 | 2개 파일                |
| Consumption View (ZC\_\*) | ✓             | ✓    | -                | -                 | 2개 파일                |
| Behavior Definition       | ✓             | ✓    | -                | -                 | 2개 파일                |
| Behavior Implementation   | ✓             | ✓    | ✓ (선택)         | ✓ (선택)          | 최소 2개, 최대 4개 파일 |
| Metadata Extension        | ✓             | ✓    | -                | -                 | 2개 파일                |
| Service Definition        | ✓             | ✓    | -                | -                 | 2개 파일                |
| Service Binding           | -             | ✓    | -                | -                 | 1개 파일                |

### ADT 개발 순서 (권장)

1. **데이터베이스 테이블 생성** (`ZEA_CODE`, `ZEA_CODE_D`)

   - Active 테이블과 Draft 테이블 생성
   - 필드 정의 및 키 설정

2. **Interface CDS View 생성** (`ZI_CODE`)

   - 테이블 기반 필드 매핑
   - Semantics 어노테이션 추가

3. **Root CDS View 생성** (`ZR_CODE`)

   - Interface View 기반
   - Association 정의

4. **Behavior Definition 생성** (`ZR_CODE.bdef`)

   - managed implementation 정의
   - CRUD 작업, Validation, Determination, Action 정의
   - Behavior Implementation 클래스 자동 생성됨

5. **Behavior Implementation 구현** (`ZBP_R_CODE`)

   - Global Class는 자동 생성됨
   - `locals_imp.abap`에 실제 로직 구현
   - Validation, Determination, Action 메서드 구현

6. **Consumption CDS View 생성** (`ZC_CODE`)

   - Root View 기반 Projection
   - @Search 어노테이션 추가

7. **Metadata Extension 생성** (선택적, `ZC_CODE.ddlx`)

   - UI Annotations 정의
   - @UI.lineItem, @UI.identification 등

8. **Service Definition 생성** (`ZUI_CMM_COMMON`)

   - Consumption View 노출

9. **Service Binding 생성 및 Publish** (`ZUI_CMM_COMMON_O4`)
   - OData V4 - UI 바인딩
   - Publish 실행

### Behavior Implementation 상세 구조

Behavior Implementation 클래스는 다음과 같은 구조를 가집니다:

#### zbp_r_code.clas.abap (Global Class)

```abap
CLASS zbp_r_code DEFINITION
  PUBLIC
  ABSTRACT
  FINAL
  FOR BEHAVIOR OF zr_code.

ENDCLASS.

CLASS zbp_r_code IMPLEMENTATION.
ENDCLASS.
```

#### zbp_r_code.clas.locals_imp.abap (Local Implementation)

```abap
CLASS lhc_code DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    " Validation Methods
    METHODS validateCodeGroup FOR VALIDATE ON SAVE
      IMPORTING keys FOR Code~validateCodeGroup.

    METHODS validateCodeValue FOR VALIDATE ON SAVE
      IMPORTING keys FOR Code~validateCodeValue.

    " Determination Methods
    METHODS setDefaultValues FOR DETERMINE ON MODIFY
      IMPORTING keys FOR Code~setDefaultValues.

    METHODS checkDuplicateCode FOR DETERMINE ON SAVE
      IMPORTING keys FOR Code~checkDuplicateCode.

    " Action Methods
    METHODS setActive FOR MODIFY
      IMPORTING keys FOR ACTION Code~setActive RESULT result.

    METHODS setInactive FOR MODIFY
      IMPORTING keys FOR ACTION Code~setInactive RESULT result.
ENDCLASS.

CLASS lhc_code IMPLEMENTATION.
  METHOD validateCodeGroup.
    " 코드 그룹 유효성 검증 로직
  ENDMETHOD.

  METHOD setDefaultValues.
    " 기본값 설정 로직
  ENDMETHOD.

  METHOD setActive.
    " 활성화 로직
  ENDMETHOD.
ENDCLASS.
```

#### zbp_r_code.clas.testclasses.abap (Unit Tests - 선택적)

```abap
CLASS ltcl_code DEFINITION FINAL FOR TESTING
  DURATION SHORT
  RISK LEVEL HARMLESS.

  PRIVATE SECTION.
    METHODS test_validate_code_group FOR TESTING.
    METHODS test_set_default_values FOR TESTING.
ENDCLASS.

CLASS ltcl_code IMPLEMENTATION.
  METHOD test_validate_code_group.
    " 테스트 로직
  ENDMETHOD.
ENDCLASS.
```

## CDS Views Design

### 공통코드 (Common Code)

#### ZI_EACODE (Interface View) - 수동 생성 필요

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 인터페이스 뷰'
define view entity ZI_EACODE
  as select from zea_code
{
  key code_id               as CodeId,              // 코드 ID
      code_group            as CodeGroup,           // 코드 그룹
      code_value            as CodeValue,           // 코드 값
      code_name_ko          as CodeNameKo,          // 코드 이름 (한글)
      code_name_en          as CodeNameEn,          // 코드 이름 (영문)
      code_desc             as CodeDesc,            // 코드 설명
      parent_code_id        as ParentCodeId,        // 상위 코드 ID
      sort_order            as SortOrder,           // 정렬 순서
      is_system             as IsSystem,            // 시스템 코드 여부
      is_active             as IsActive,            // 사용 여부

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,           // 생성자
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,           // 생성일시
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,       // 최종 변경자
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,       // 최종 변경일시
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt   // 로컬 최종 변경일시
}
```

#### ZR_EACODE (Root View) - ADT 자동 생성 후 수정 필요

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 루트 뷰'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZR_EACODE
  as select from ZI_EACODE  // ✅ Interface View 참조 (테이블 직접 참조 금지)
  association [0..1] to ZR_EACODE as _ParentCode on $projection.ParentCodeId = _ParentCode.CodeId
{
  key CodeId,
      CodeGroup,
      CodeValue,
      CodeNameKo,
      CodeNameEn,
      CodeDesc,
      ParentCodeId,
      SortOrder,
      IsSystem,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // 연관관계
      _ParentCode
}
```

#### ZC_EACODE (Consumption View) - ADT 자동 생성 후 개선 필요

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 소비 뷰'
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_EACODE
  provider contract transactional_query
  as projection on ZR_EACODE
{
  key CodeId,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      CodeGroup,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      CodeValue,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      CodeNameKo,
      CodeNameEn,
      CodeDesc,
      ParentCodeId,
      SortOrder,
      IsSystem,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // 연관관계
      _ParentCode : redirected to ZC_EACODE
}
```

### 시스템 설정 (System Setting)

#### ZI_SETTING (Interface View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '시스템 설정 - 인터페이스 뷰'
define view entity ZI_SETTING
  as select from zea_setting
{
  key setting_id            as SettingId,           // 설정 ID
      setting_key           as SettingKey,          // 설정 키
      setting_value         as SettingValue,        // 설정 값
      setting_type          as SettingType,         // 설정 타입
      setting_category      as SettingCategory,     // 설정 카테고리
      setting_desc          as SettingDesc,         // 설정 설명
      is_editable           as IsEditable,          // 편집 가능 여부
      is_public             as IsPublic,            // 공개 여부
      is_active             as IsActive,            // 사용 여부

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt
}
```

#### ZR_SETTING (Root View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '시스템 설정 - 루트 뷰'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZR_SETTING
  as select from ZI_SETTING
{
  key SettingId,
      SettingKey,
      SettingValue,
      SettingType,
      SettingCategory,
      SettingDesc,
      IsEditable,
      IsPublic,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt
}
```

#### ZC_SETTING (Consumption View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '시스템 설정 - 소비 뷰'
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_SETTING
  provider contract transactional_query
  as projection on ZR_SETTING
{
  key SettingId,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      SettingKey,
      SettingValue,
      SettingType,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      SettingCategory,
      SettingDesc,
      IsEditable,
      IsPublic,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt
}
```

### 회계연도 (Fiscal Year)

#### ZI_FISCAL_YEAR (Interface View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회계연도 - 인터페이스 뷰'
define view entity ZI_FISCAL_YEAR
  as select from zea_fiscal_year
{
  key fiscal_year_id        as FiscalYearId,       // 회계연도 ID
      fiscal_year           as FiscalYear,         // 회계연도
      start_date            as StartDate,          // 시작일
      end_date              as EndDate,            // 종료일
      fiscal_status         as FiscalStatus,       // 상태
      is_current            as IsCurrent,          // 현재 회계연도 여부
      description           as Description,        // 설명

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt
}
```

#### ZR_FISCAL_YEAR (Root View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회계연도 - 루트 뷰'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZR_FISCAL_YEAR
  as select from ZI_FISCAL_YEAR
{
  key FiscalYearId,
      FiscalYear,
      StartDate,
      EndDate,
      FiscalStatus,
      IsCurrent,
      Description,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt
}
```

#### ZC_FISCAL_YEAR (Consumption View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회계연도 - 소비 뷰'
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_FISCAL_YEAR
  provider contract transactional_query
  as projection on ZR_FISCAL_YEAR
{
  key FiscalYearId,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      FiscalYear,
      StartDate,
      EndDate,
      FiscalStatus,
      IsCurrent,
      Description,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt
}
```

## Behavior Definitions

### ZR_CODE (공통코드 Behavior)

```abap
managed implementation in class zbp_r_code unique;
strict ( 2 );
with draft;

define behavior for ZR_CODE alias Code
persistent table zea_code
draft table zea_code_d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  field ( readonly ) CodeId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) CodeGroup, CodeValue, CodeNameKo, IsActive;

  validation validateCodeGroup on save { field CodeGroup; }
  validation validateCodeValue on save { field CodeValue; }
  validation validateParentCode on save { field ParentCodeId; }
  validation validateSystemCode on save { field IsSystem; }

  determination setDefaultValues on modify { create; }
  determination checkDuplicateCode on save { field CodeGroup, CodeValue; }

  action ( features : instance ) setActive result [1] $self;
  action ( features : instance ) setInactive result [1] $self;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  mapping for zea_code
  {
    CodeId = code_id;
    CodeGroup = code_group;
    CodeValue = code_value;
    CodeNameKo = code_name_ko;
    CodeNameEn = code_name_en;
    CodeDesc = code_desc;
    ParentCodeId = parent_code_id;
    SortOrder = sort_order;
    IsSystem = is_system;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### ZR_SETTING (시스템 설정 Behavior)

```abap
managed implementation in class zbp_r_setting unique;
strict ( 2 );
with draft;

define behavior for ZR_SETTING alias Setting
persistent table zea_setting
draft table zea_setting_d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  field ( readonly ) SettingId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) SettingKey, SettingValue, SettingType, IsActive;

  validation validateSettingKey on save { field SettingKey; }
  validation validateSettingValue on save { field SettingValue, SettingType; }
  validation validateEditableFlag on save { field IsEditable; }

  determination setDefaultValues on modify { create; }
  determination checkDuplicateKey on save { field SettingKey; }

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  mapping for zea_setting
  {
    SettingId = setting_id;
    SettingKey = setting_key;
    SettingValue = setting_value;
    SettingType = setting_type;
    SettingCategory = setting_category;
    SettingDesc = setting_desc;
    IsEditable = is_editable;
    IsPublic = is_public;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### ZR_FISCAL_YEAR (회계연도 Behavior)

```abap
managed implementation in class zbp_r_fiscal_year unique;
strict ( 2 );

define behavior for ZR_FISCAL_YEAR alias FiscalYear
persistent table zea_fiscal_year
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  field ( readonly ) FiscalYearId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) FiscalYear, StartDate, EndDate, FiscalStatus;

  validation validateFiscalYear on save { field FiscalYear; }
  validation validateDateRange on save { field StartDate, EndDate; }
  validation validateCurrentYear on save { field IsCurrent; }

  determination setDefaultValues on modify { create; }
  determination checkDuplicateYear on save { field FiscalYear; }
  determination updateCurrentYear on save { field IsCurrent; }

  action ( features : instance ) setAsCurrent result [1] $self;
  action ( features : instance ) closeFiscalYear result [1] $self;

  mapping for zea_fiscal_year
  {
    FiscalYearId = fiscal_year_id;
    FiscalYear = fiscal_year;
    StartDate = start_date;
    EndDate = end_date;
    FiscalStatus = fiscal_status;
    IsCurrent = is_current;
    Description = description;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

## Service Definitions

### ZUI_CMM_COMMON (공통 모듈 서비스)

```abap
@EndUserText.label: '공통 모듈 서비스'
define service ZUI_CMM_COMMON {
  expose ZC_CODE as Code;
  expose ZC_SETTING as Setting;
  expose ZC_FISCAL_YEAR as FiscalYear;
}
```

## Service Binding

- **Service Binding Name**: ZUI_CMM_COMMON_O4
- **Binding Type**: OData V4 - UI
- **Service Definition**: ZUI_CMM_COMMON

## UI Annotations

### ZC_CODE Metadata Extension

```abap
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '공통코드',
    typeNamePlural: '공통코드 목록',
    title: { type: #STANDARD, value: 'CodeNameKo' }
  }
}
annotate view ZC_CODE with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    }
  ]

  @UI: {
    lineItem: [ { position: 10, importance: #HIGH } ],
    identification: [ { position: 10 } ],
    selectionField: [ { position: 10 } ]
  }
  CodeGroup;

  @UI: {
    lineItem: [ { position: 20, importance: #HIGH } ],
    identification: [ { position: 20 } ]
  }
  CodeValue;

  @UI: {
    lineItem: [ { position: 30, importance: #HIGH } ],
    identification: [ { position: 30 } ]
  }
  CodeNameKo;

  @UI: {
    lineItem: [ { position: 40 } ],
    identification: [ { position: 40 } ]
  }
  CodeNameEn;

  @UI: {
    identification: [ { position: 50 } ]
  }
  CodeDesc;

  @UI: {
    lineItem: [ { position: 50 } ],
    identification: [ { position: 60 } ]
  }
  SortOrder;

  @UI: {
    lineItem: [ { position: 60, importance: #HIGH } ],
    identification: [ { position: 70 } ],
    selectionField: [ { position: 20 } ]
  }
  IsActive;
}
```

### ZC_SETTING Metadata Extension

```abap
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '시스템 설정',
    typeNamePlural: '시스템 설정 목록',
    title: { type: #STANDARD, value: 'SettingKey' }
  }
}
annotate view ZC_SETTING with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    }
  ]

  @UI: {
    lineItem: [ { position: 10, importance: #HIGH } ],
    identification: [ { position: 10 } ]
  }
  SettingKey;

  @UI: {
    lineItem: [ { position: 20, importance: #HIGH } ],
    identification: [ { position: 20 } ]
  }
  SettingValue;

  @UI: {
    lineItem: [ { position: 30 } ],
    identification: [ { position: 30 } ],
    selectionField: [ { position: 10 } ]
  }
  SettingType;

  @UI: {
    lineItem: [ { position: 40 } ],
    identification: [ { position: 40 } ],
    selectionField: [ { position: 20 } ]
  }
  SettingCategory;

  @UI: {
    identification: [ { position: 50 } ]
  }
  SettingDesc;

  @UI: {
    lineItem: [ { position: 50, importance: #HIGH } ],
    identification: [ { position: 60 } ],
    selectionField: [ { position: 30 } ]
  }
  IsActive;
}
```

### ZC_FISCAL_YEAR Metadata Extension

```abap
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '회계연도',
    typeNamePlural: '회계연도 목록',
    title: { type: #STANDARD, value: 'FiscalYear' }
  }
}
annotate view ZC_FISCAL_YEAR with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    }
  ]

  @UI: {
    lineItem: [ { position: 10, importance: #HIGH } ],
    identification: [ { position: 10 } ],
    selectionField: [ { position: 10 } ]
  }
  FiscalYear;

  @UI: {
    lineItem: [ { position: 20, importance: #HIGH } ],
    identification: [ { position: 20 } ]
  }
  StartDate;

  @UI: {
    lineItem: [ { position: 30, importance: #HIGH } ],
    identification: [ { position: 30 } ]
  }
  EndDate;

  @UI: {
    lineItem: [ { position: 40 } ],
    identification: [ { position: 40 } ],
    selectionField: [ { position: 20 } ]
  }
  FiscalStatus;

  @UI: {
    lineItem: [ { position: 50, importance: #HIGH } ],
    identification: [ { position: 50 } ]
  }
  IsCurrent;

  @UI: {
    identification: [ { position: 60 } ]
  }
  Description;
}
```

## Error Handling

### 에러 메시지 클래스

- **Message Class**: ZCM_COMMON
- **Message Numbers**:
  - 001: 코드 그룹이 유효하지 않습니다
  - 002: 코드 값이 중복되었습니다
  - 003: 시스템 코드는 삭제할 수 없습니다
  - 004: 하위 코드가 존재하여 삭제할 수 없습니다
  - 005: 설정 키가 중복되었습니다
  - 006: 설정 값이 유효하지 않습니다
  - 007: 편집 불가능한 설정입니다
  - 008: 회계연도가 중복되었습니다
  - 009: 종료일이 시작일보다 이전입니다
  - 010: 이미 현재 회계연도가 존재합니다

## Testing Strategy

### 단위 테스트

- ABAP Unit Test를 사용하여 Behavior Implementation 클래스 테스트
- Validation 로직 테스트
- Determination 로직 테스트
- Action 로직 테스트

### 통합 테스트

- Fiori Elements Preview를 사용한 UI 테스트
- OData Service 테스트 (Postman 또는 SAP Gateway Client)
- Draft 기능 테스트

## Performance Optimization

### 인덱스 정의

- ZEA_CODE: (code_group, code_value) 복합 인덱스
- ZEA_SETTING: (setting_key) 유니크 인덱스
- ZEA_FISCAL_YEAR: (fiscal_year) 유니크 인덱스
- ZEA_LOG: (created_at) 인덱스 (로그 조회 성능 향상)

### 캐싱 전략

- 공통코드: Application Server 메모리 캐싱 (5분 TTL)
- 시스템 설정: Shared Memory 캐싱 (변경 시 무효화)
- 회계연도: Application Server 메모리 캐싱 (1일 TTL)

## Security Considerations

### 권한 객체

- **ZEA_CODE**: S_TABU_DIS (테이블 유지보수 권한)
- **ZEA_SETTING**: 커스텀 권한 객체 ZEA_SETTING (관리자만 접근)
- **ZEA_LOG**: 읽기 전용 (S_TABU_DIS 읽기 권한)

### 데이터 보안

- 민감한 설정 값은 암호화 저장 (is_public=false)
- 로그 데이터는 90일 후 자동 아카이브
- 개인정보 포함 로그는 자동 마스킹

## Data Initialization

### ZCREATE_COMMON_DATA 클래스

공통 모듈의 기초 데이터를 생성하는 유틸리티 클래스입니다.

#### 패키지 정보

- **Package**: ZEA_CORE
- **Class Name**: ZCREATE_COMMON_DATA
- **Description**: eAccounting Common or Core or Value Help

#### 클래스 구조

```abap
CLASS zcreate_common_data DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.

  PRIVATE SECTION.
    METHODS:
      insert_common_codes RAISING cx_uuid_error,
      insert_system_settings RAISING cx_uuid_error,
      insert_fiscal_years RAISING cx_uuid_error,
      get_uuid RETURNING VALUE(rv_uuid) TYPE sysuuid_x16 RAISING cx_uuid_error.

ENDCLASS.
```

#### 기능 설명

1. **insert_common_codes**: 공통코드 기초 데이터 생성

   - FILE_TYPE: PDF, DOC, DOCX, XLS, XLSX, JPG, PNG
   - SETTING_TYPE: STRING, NUMBER, BOOLEAN, JSON
   - SETTING_CATEGORY: SYSTEM, DATABASE, UI, SECURITY, INTEGRATION
   - LOG_LEVEL: ERROR, WARN, INFO, DEBUG, TRACE
   - FISCAL_STATUS: OPEN, CLOSED, CURRENT, PLANNING

2. **insert_system_settings**: 시스템 설정 기초 데이터 생성

   - SYSTEM_INITIALIZED: 시스템 초기화 여부 (편집 불가)
   - DEFAULT_LANGUAGE: 기본 언어 설정 (KO)
   - DEFAULT_CURRENCY: 기본 통화 설정 (KRW)

3. **insert_fiscal_years**: 회계연도 기초 데이터 생성

   - 2024 회계연도 (현재)
   - 2025 회계연도 (계획)

4. **get_uuid**: UUID 생성 헬퍼 메서드
   - cl_system_uuid=>create_uuid_x16_static() 사용

#### 실행 방법

F9 키를 눌러 if_oo_adt_classrun 인터페이스를 통해 실행합니다.

#### 실행 결과

```
공통 모듈 기초 데이터 생성 시작...
✓ 공통코드 데이터 생성 완료
✓ 시스템 설정 데이터 생성 완료
✓ 회계연도 데이터 생성 완료
공통 모듈 기초 데이터 생성 완료!
```

#### 주의사항

- 기존 데이터를 삭제하고 새로 생성합니다 (DELETE FROM 사용)
- 프로덕션 환경에서는 신중하게 사용해야 합니다
- 시스템 코드(is_system='X')로 생성되어 일반 사용자가 삭제할 수 없습니다

## Integration Points

### SAP 표준 기능 연동

- **GOS (Generic Object Services)**: 첨부파일 관리 (선택적 구현)
- **BAL (Business Application Log)**: 애플리케이션 로그 (선택적 구현)
- **Background Job**: 로그 아카이브 배치 작업

### 다른 모듈과의 연동

- 모든 모듈에서 공통코드 조회 API 사용
- 모든 모듈에서 시스템 설정 조회 API 사용
- 모든 모듈에서 회계연도 정보 조회 API 사용
