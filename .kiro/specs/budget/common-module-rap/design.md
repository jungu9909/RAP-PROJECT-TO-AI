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

### RAP 3-Layer 아키텍처 원칙 (공식 RAP100/110 기준)

#### 1. Interface View (ZI\_\*) - 데이터 모델 계층

Interface View는 @VDM.viewType에 따라 3가지 패턴으로 구분됩니다.

##### Pattern A: @VDM.viewType:#BASIC (기본 - 가장 많이 사용)

**목적**: 단일 테이블 매핑 + 기본 Association

**허용사항**:

- ✅ Association 정의 (Text, Value Help, 참조 엔티티)
- ✅ @ObjectModel.text.element
- ✅ @Semantics 어노테이션 (user.createdBy, systemDateTime.createdAt 등)
- ✅ 필드명 변환 (snake_case → PascalCase)

**금지사항**:

- ❌ Composition (Root View에서만 정의)
- ❌ Draft 관련 어노테이션
- ❌ Behavior 연결
- ❌ Calculated fields (COMPOSITE에서 사용)
- ❌ WHERE 절 (COMPOSITE 또는 CONSUMPTION에서)

**사용 시기**: 단일 테이블 기본 매핑 (90% 케이스)

**예제 코드**:

```abap
@VDM.viewType: #BASIC
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 인터페이스 뷰'
define view entity ZI_EACODE
  as select from zea_code

  // ✅ Association 정의 가능! (Text, Value Help, 참조 엔티티)
  association [0..1] to ZI_EACODE as _ParentCode
    on $projection.ParentCodeId = _ParentCode.CodeId

  // ✅ Text association (다국어 지원)
  association [0..*] to ZI_EACODE_TEXT as _Text
    on $projection.CodeId = _Text.CodeId
{
  key code_id as CodeId,

  // ✅ @ObjectModel.text.element 사용 가능
  @ObjectModel.text.element: ['CodeNameKo']
  code_value as CodeValue,

  // ✅ @Semantics 어노테이션
  @Semantics.text: true
  code_name_ko as CodeNameKo,

  code_name_en as CodeNameEn,
  code_desc as CodeDesc,
  parent_code_id as ParentCodeId,
  sort_order as SortOrder,
  is_system as IsSystem,
  is_active as IsActive,

  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,
  @Semantics.user.lastChangedBy: true
  last_changed_by as LastChangedBy,
  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt,
  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt,

  // ✅ Association 노출
  _ParentCode,
  _Text
}
```

---

##### Pattern B: @VDM.viewType:#COMPOSITE (복합)

**목적**: 복잡한 비즈니스 로직, 다중 테이블 JOIN

**허용사항**:

- ✅ BASIC의 모든 기능
- ✅ Calculated fields (CASE, CAST, CONCAT)
- ✅ WHERE 절
- ✅ 다중 테이블 JOIN
- ✅ Aggregation (SUM, AVG, COUNT, MAX, MIN)
- ✅ 세션 변수 ($session.system_language, $session.user)

**사용 시기**:

- 다중 테이블 JOIN 필요
- 복잡한 계산 필드 필요
- 비즈니스 로직이 복잡한 경우

**예제 코드**:

```abap
@VDM.viewType: #COMPOSITE
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '시스템 설정 - 인터페이스 뷰'
define view entity ZI_SETTING
  as select from zea_setting

  // ✅ 다중 Association
  association [1..1] to ZI_SETTING_TEXT as _Text
    on  $projection.SettingKey = _Text.SettingKey
    and _Text.Language = $session.system_language  // ✅ 세션 변수

  association [0..1] to ZI_EACODE as _TypeCode
    on  _TypeCode.CodeGroup = 'SETTING_TYPE'
    and _TypeCode.CodeValue = $projection.SettingType
{
  key setting_id as SettingId,

  // ✅ Calculated fields
  @Semantics.text: true
  _Text.SettingName as SettingName,

  // ✅ CASE expression
  case setting_type
    when 'STRING' then '문자열'
    when 'NUMBER' then '숫자'
    when 'BOOLEAN' then '부울'
    when 'JSON' then 'JSON'
    else '알 수 없음'
  end as SettingTypeText,

  // ✅ CAST
  cast('DEFAULT' as abap.char(10)) as DefaultCategory,

  // ✅ CONCAT
  concat_with_space(_Text.SettingName, concat('(', concat(setting_key, ')')), 1) as FullName,

  setting_key as SettingKey,
  setting_value as SettingValue,
  setting_type as SettingType,
  setting_category as SettingCategory,
  setting_desc as SettingDesc,
  is_editable as IsEditable,
  is_public as IsPublic,
  is_active as IsActive,

  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,
  @Semantics.user.lastChangedBy: true
  last_changed_by as LastChangedBy,
  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt,
  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt,

  // ✅ Associations 노출
  _Text,
  _TypeCode
}
```

---

##### Pattern C: @VDM.viewType:#CONSUMPTION (Value Help 전용)

**목적**: Value Help 최적화

**허용사항**:

- ✅ UNION
- ✅ Domain 고정값 조회
- ✅ Aggregation
- ✅ WHERE 절 (필터링)
- ✅ @Search 어노테이션

**사용 시기**: Value Help 전용 View

**예제 코드**:

```abap
@VDM.viewType: #CONSUMPTION
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
define view entity ZI_EACODE_VH
  as select from ZI_EACODE
{
  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: 0.90
  @Search.ranking: #HIGH
  key CodeId,

  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: 0.90
  @Search.ranking: #HIGH
  CodeValue,

  @Semantics.text: true
  CodeNameKo,

  CodeGroup,
  SortOrder
}
where IsActive = 'Y'
```

---

#### 2. Root View (ZR\_\*) - 비즈니스 로직 계층

**목적**: Behavior Definition 연결, Composition 정의

**책임**:

- ✅ Interface View 참조 (테이블 직접 참조 금지!)
- ✅ Composition 정의 (부모-자식 강한 결합)
- ✅ Association 추가 정의 가능
- ✅ Behavior Definition 연결
- ✅ @ObjectModel.representativeKey (업데이트된 어노테이션)

**원칙**:

- 반드시 Interface View를 참조
- Composition은 이 레벨에서만 정의

---

#### 3. Consumption View (ZC\_\*) - 프레젠테이션 계층

**목적**: UI 노출 및 OData 서비스

**책임**:

- ✅ Root View Projection
- ✅ UI 노출용 필드 선택
- ✅ @Search 어노테이션
- ✅ "redirected to" 구문으로 연관관계 리디렉션

**원칙**:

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
├── Tables (수동 생성)
│   ├── ZEA_CODE (공통코드)
│   ├── ZEA_SETTING (시스템 설정)
│   ├── ZEA_FILE (첨부파일)
│   ├── ZEA_LOG (로그)
│   └── ZEA_FISCAL_YEAR (회계연도)
├── Draft Tables (자동 생성 - 수동 생성 금지)
│   ├── ZEA_CODE_D (공통코드 Draft)
│   ├── ZEA_SETTING_D (시스템 설정 Draft)
│   ├── ZEA_FILE_D (첨부파일 Draft)
│   └── ZEA_FISCAL_YEAR_D (회계연도 Draft)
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

### 테이블 생성 방법 (중요)

SAP ADT에서 테이블을 정상적으로 생성하고 활성화하려면 **두 가지 파일**이 모두 필요합니다:

#### 필수 파일 구조

각 테이블마다 다음 두 파일을 생성해야 합니다:

1. **DDL Source 파일** (`.tabl.asddls`)

   - CDS 스타일의 테이블 정의
   - 필드 정의 및 어노테이션 포함
   - 예: `zea_code.tabl.asddls`

2. **메타데이터 XML 파일** (`.tabl.xml`)
   - abapGit 형식의 Dictionary 메타데이터
   - DD02V, DD09L, DD03P_TABLE 구조 포함
   - 예: `zea_code.tabl.xml`

#### 파일 생성 방법

**방법 1: ADT에서 직접 생성 (권장)**

```
1. ADT에서 New > Other ABAP Repository Object > Database Table 선택
2. 테이블 이름 입력 (예: ZEA_CODE)
3. 필드 정의 및 저장
4. 자동으로 .tabl.xml 파일 생성됨
5. Git으로 커밋하면 두 파일 모두 저장됨
```

**방법 2: 수동 생성 (주의 필요)**

```
1. .tabl.asddls 파일 생성 (DDL Source)
2. .tabl.xml 파일 생성 (메타데이터)
3. 두 파일을 모두 Git에 커밋
4. ADT에서 Pull하여 동기화
```

#### 주의사항

⚠️ **`.tabl.asddls` 파일만 생성하면 ADT에서 테이블을 인식하지 못합니다!**

- DDL Source만으로는 테이블이 활성화되지 않음
- 반드시 XML 메타데이터 파일도 함께 생성해야 함
- ADT에서 직접 생성하는 것이 가장 안전함

#### Draft 테이블 생성 정책

**본 프로젝트에서는 Draft 테이블을 수동으로 생성하지 않습니다:**

- ❌ Draft 테이블 수동 생성 안 함 (예: ZEA_CODE_D, ZEA_SETTING_D)
- ✅ Active 테이블만 수동 생성 (예: ZEA_CODE, ZEA_SETTING)
- ✅ Draft 테이블은 Behavior Definition에서 `with draft` 선언 시 **SAP 시스템이 자동 생성**
- Behavior Definition에 `draft table {table_name}_d` 선언은 유지하되, 테이블 파일은 생성하지 않음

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

**주의: 이 테이블은 수동으로 생성하지 않습니다.**

Draft 테이블은 Behavior Definition에서 `with draft` 선언 시 SAP 시스템이 자동으로 생성합니다.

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

**주의: 이 테이블은 수동으로 생성하지 않습니다.**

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

**주의: 이 테이블은 수동으로 생성하지 않습니다.**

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

## Numbering Strategy

### Overview

SAP RAP에서는 엔티티의 키 필드 생성 방식에 따라 두 가지 Numbering 전략을 제공합니다. 각 전략은 비즈니스 요구사항과 사용자 경험에 따라 선택해야 합니다.

### External vs Early Numbering 비교

| 구분             | External Numbering                  | Early Numbering                          |
| ---------------- | ----------------------------------- | ---------------------------------------- |
| **정의**         | 사용자가 직접 키 값을 입력          | 시스템이 자동으로 키 값 생성             |
| **BDEF 선언**    | `early numbering` 없음 (기본값)     | `early numbering` 명시                   |
| **키 필드 특성** | 생성 시 입력 가능, 수정 시 readonly | 항상 readonly                            |
| **Draft 처리**   | Draft 생성 시 키 필요               | Draft 생성 시 자동 할당                  |
| **구현 복잡도**  | 낮음 (중복 검증만 필요)             | 중간 (earlynumbering_create 메서드 구현) |
| **사용자 경험**  | 의미 있는 키 입력 가능              | 자동 생성으로 편리                       |
| **검색 친화성**  | 높음 (의미 있는 키)                 | 낮음 (UUID/숫자)                         |
| **중복 위험**    | 있음 (검증 필요)                    | 없음 (시스템 보장)                       |
| **적용 사례**    | 공통코드, 설정, 회계연도            | 첨부파일, 로그, 트랜잭션                 |

### Common Module 엔티티별 추천 전략

| 엔티티                         | 전략            | 키 타입            | 이유                                                             |
| ------------------------------ | --------------- | ------------------ | ---------------------------------------------------------------- |
| **ZEA_CODE** (공통코드)        | External        | CHAR(20)           | 사용자 친화적 키 필요 (예: `BUDGET_TYPE`, `STATUS_OPEN`)         |
| **ZEA_SETTING** (시스템 설정)  | External        | CHAR(50)           | 의미 있는 설정 키 필요 (예: `DEFAULT_LANGUAGE`, `MAX_FILE_SIZE`) |
| **ZEA_FISCAL_YEAR** (회계연도) | External        | NUMC(4)            | 연도 기반 키 (예: `2024`, `2025`)                                |
| **ZEA_FILE** (첨부파일)        | Early Numbering | UUID (sysuuid_x16) | 보안 및 자동 생성 필요                                           |
| **ZEA_LOG** (로그)             | Early Numbering | UUID (sysuuid_x16) | 순차적 로그 엔트리 자동 생성                                     |

### 구현 예제

#### 1. External Numbering (공통코드, 시스템 설정, 회계연도)

**특징:**

- 사용자가 의미 있는 ID를 직접 입력
- 생성 시에만 입력 가능, 수정 시 readonly
- 중복 검증 필수

**Behavior Definition:**

```abap
managed implementation in class zbp_r_eacode unique;
strict ( 2 );
with draft;
// early numbering 없음 = External Numbering

define behavior for ZR_EACODE alias Code
persistent table zea_code
draft table zea_code_d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  // 생성 시 입력 가능, 수정 시 readonly
  field ( readonly : update ) CodeId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) CodeId, CodeGroup, CodeValue, CodeNameKo, IsActive;

  // 중복 검증 필수
  validation validateCodeId on save { field CodeId; }
  validation validateCodeGroup on save { field CodeGroup; }
  validation validateCodeValue on save { field CodeValue; }

  determination setDefaultValues on modify { create; }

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

**Behavior Implementation (중복 검증):**

```abap
CLASS lhc_eacode DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS validateCodeId FOR VALIDATE ON SAVE
      IMPORTING keys FOR eacode~validateCodeId.
ENDCLASS.

CLASS lhc_eacode IMPLEMENTATION.
  METHOD validateCodeId.
    " 1. Read entities
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY eacode
        FIELDS ( CodeId )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    " 2. Check for duplicates in database
    SELECT code_id
      FROM zea_code
      FOR ALL ENTRIES IN @lt_codes
      WHERE code_id = @lt_codes-CodeId
      INTO TABLE @DATA(lt_existing_codes).

    " 3. Report errors for duplicates
    LOOP AT lt_codes INTO DATA(ls_code).
      IF line_exists( lt_existing_codes[ code_id = ls_code-CodeId ] ).
        APPEND VALUE #( %tky = ls_code-%tky ) TO failed-eacode.
        APPEND VALUE #(
          %tky = ls_code-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = |코드 ID { ls_code-CodeId }는 이미 존재합니다.|
          )
          %element-CodeId = if_abap_behv=>mk-on
        ) TO reported-eacode.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

**장점:**

- ✅ 사용자가 의미 있는 ID 입력 가능 (예: `BUDGET_TYPE`, `STATUS_OPEN`)
- ✅ 관리 및 검색 용이
- ✅ 비즈니스 로직에서 키 값 직접 참조 가능
- ✅ 구현 복잡도 낮음

**단점:**

- ❌ 중복 검증 필요
- ❌ 사용자 입력 의존
- ❌ 명명 규칙 필요

---

#### 2. Early Numbering (첨부파일, 로그)

**특징:**

- 시스템이 자동으로 UUID 또는 순차 번호 생성
- Draft 생성 시에도 안전하게 처리
- 중복 불가능 (시스템 보장)

**Behavior Definition:**

```abap
managed implementation in class zbp_r_file unique;
strict ( 2 );
with draft;
early numbering;  // ⬅️ Early Numbering 활성화

define behavior for ZR_FILE alias File
persistent table zea_file
draft table zea_file_d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  // 키 필드는 항상 readonly
  field ( readonly ) FileId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) FileName, MimeType;

  determination setDefaultValues on modify { create; }

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  mapping for zea_file
  {
    FileId = file_id;
    FileName = file_name;
    MimeType = mime_type;
    FileContent = file_content;
    EntityType = entity_type;
    EntityId = entity_id;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

**Behavior Implementation (RAP110 패턴):**

```abap
CLASS lhc_file DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS earlynumbering_create FOR NUMBERING
      IMPORTING entities FOR CREATE file.
ENDCLASS.

CLASS lhc_file IMPLEMENTATION.
  METHOD earlynumbering_create.
    " 1. Ensure ID is not set yet (idempotent - for draft)
    DATA(entities_wo_id) = entities.
    DELETE entities_wo_id WHERE FileId IS NOT INITIAL.
    CHECK entities_wo_id IS NOT INITIAL.

    " 2. Get UUID for each entity
    TRY.
        " UUID 생성 (Option A: UUID 방식)
        DATA(lt_uuid) = cl_system_uuid=>create_uuid_x16_static(
          iv_number = lines( entities_wo_id )
        ).

        " 3. Assign UUIDs to entities
        LOOP AT entities_wo_id INTO DATA(entity).
          DATA(lv_index) = sy-tabix.

          APPEND VALUE #(
            %cid = entity-%cid
            %key = entity-%key
            %is_draft = entity-%is_draft
            FileId = lt_uuid[ lv_index ]
          ) TO mapped-file.
        ENDLOOP.

      CATCH cx_uuid_error INTO DATA(lx_uuid).
        " UUID 생성 실패 시 에러 처리
        LOOP AT entities_wo_id INTO entity.
          APPEND VALUE #( %cid = entity-%cid ) TO failed-file.
          APPEND VALUE #(
            %cid = entity-%cid
            %msg = new_message_with_text(
              severity = if_abap_behv_message=>severity-error
              text = 'UUID 생성에 실패했습니다.'
            )
          ) TO reported-file.
        ENDLOOP.
    ENDTRY.
  ENDMETHOD.
ENDCLASS.
```

**Alternative: 순차 번호 방식 (로그 엔티티)**

```abap
METHOD earlynumbering_create.
  " 1. Ensure ID is not set yet
  DATA(entities_wo_id) = entities.
  DELETE entities_wo_id WHERE LogId IS NOT INITIAL.
  CHECK entities_wo_id IS NOT INITIAL.

  " 2. Check both active and draft tables
  SELECT MAX( log_id ) FROM zea_log INTO @DATA(max_active).
  SELECT MAX( log_id ) FROM zea_log_d INTO @DATA(max_draft).

  " 3. Use the higher value
  DATA(max_id) = COND #( WHEN max_draft > max_active
                         THEN max_draft
                         ELSE max_active ).

  " 4. Assign sequential IDs
  LOOP AT entities_wo_id INTO DATA(entity).
    max_id += 1.

    APPEND VALUE #(
      %cid = entity-%cid
      %key = entity-%key
      %is_draft = entity-%is_draft
      LogId = |{ max_id ALPHA = IN }|  " Zero-padded: 0000000001
    ) TO mapped-log.
  ENDLOOP.
ENDMETHOD.
```

**장점:**

- ✅ 자동 ID 생성으로 사용자 편의성 높음
- ✅ Draft 환경에서 안전
- ✅ 중복 불가능 (시스템 보장)
- ✅ 보안성 높음 (UUID 사용 시)

**단점:**

- ❌ ID가 의미 없음 (UUID 또는 숫자)
- ❌ 검색 시 불편
- ❌ 구현 복잡도 중간

---

### 선택 가이드

다음 질문에 답하여 적절한 Numbering 전략을 선택하세요:

1. **사용자가 키 값을 알아야 하는가?**

   - YES → External Numbering
   - NO → Early Numbering

2. **키 값이 비즈니스 의미를 가지는가?**

   - YES → External Numbering
   - NO → Early Numbering

3. **검색 시 키 값으로 찾는가?**

   - YES → External Numbering
   - NO → Early Numbering

4. **대량 생성이 빈번한가?**

   - YES → Early Numbering
   - NO → External Numbering

5. **보안이 중요한가?**
   - YES → Early Numbering (UUID)
   - NO → External Numbering

### 마이그레이션 고려사항

기존 External Numbering에서 Early Numbering으로 변경 시:

1. **기존 데이터 보존**: 기존 키 값은 유지
2. **BDEF 수정**: `early numbering` 추가
3. **Implementation 추가**: `earlynumbering_create` 메서드 구현
4. **UI 수정**: 키 필드 입력 제거
5. **테스트**: Draft 시나리오 철저히 테스트

반대 방향 변경은 권장하지 않습니다 (데이터 일관성 문제).

---

## Side Effects

### 개요

Side Effects는 RAP에서 UI 필드 변경 시 자동으로 다른 필드를 갱신하거나 검증을 트리거하는 메커니즘입니다. Draft 모드에서 사용자 경험을 크게 향상시킵니다.

### Side Effects가 필요한 이유

Draft 사용 시 Side Effects가 없으면:

- ❌ 코드 그룹 변경 → 유효성 재검증 안 됨
- ❌ 설정 값 변경 → UI 갱신 안 됨
- ❌ 필드 간 의존성 반영 안 됨

Side Effects 적용 후:

- ✅ 필드 변경 시 자동으로 관련 필드 갱신
- ✅ 유효성 검증 자동 트리거
- ✅ 사용자에게 즉각적인 피드백 제공

### Side Effects 패턴

#### 1. Field → Field (필드 간 의존성)

필드 A가 변경되면 필드 B를 자동으로 갱신합니다.

```abap
side effects
{
  // 코드 그룹 변경 시 코드 값 갱신
  field CodeGroup affects field CodeValue;

  // 여러 필드가 하나의 필드에 영향
  field ( CodeNameKo, CodeNameEn ) affects field DisplayName;
}
```

#### 2. Field → Entity (필드 변경 시 전체 엔티티 갱신)

```abap
side effects
{
  // 설정 타입 변경 시 전체 엔티티 갱신
  field SettingType affects entity;
}
```

#### 3. Determine Action → Messages (검증 후 메시지 갱신)

```abap
side effects
{
  // 유효성 검증 후 메시지 갱신
  determine action validateCodeGroup
    executed on field CodeGroup
    affects messages;

  determine action validateCodeValue
    executed on field CodeValue
    affects messages;
}
```

#### 4. Field → Association (연관 엔티티 갱신)

```abap
side effects
{
  // 부모 코드 변경 시 연관 엔티티 갱신
  field ParentCodeId affects entity _ParentCode;
}
```

### Common Module Side Effects 구현

#### ZR_EACODE (공통코드)

```abap
managed implementation in class zbp_r_eacode unique;
strict ( 2 );
with draft;

define behavior for ZR_EACODE alias Code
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

  validation validateCodeGroup on save { field CodeGroup; }
  validation validateCodeValue on save { field CodeValue; }
  validation validateParentCode on save { field ParentCodeId; }
  validation validateSystemCode on save { field IsSystem; }
  validation checkDuplicateCode on save { field CodeGroup, CodeValue; }

  determination setDefaultValues on modify { create; }

  action ( features : instance ) setActive result [1] $self;
  action ( features : instance ) setInactive result [1] $self;

  // ⬇️ Side Effects 정의
  side effects
  {
    // Field → Field: 코드 그룹 변경 시 관련 필드 갱신
    field CodeGroup affects field CodeValue;

    // Field → Field: 이름 변경 시 표시명 갱신
    field ( CodeNameKo, CodeNameEn ) affects field CodeValue;

    // Field → Association: 부모 코드 변경 시 연관 엔티티 갱신
    field ParentCodeId affects entity _ParentCode;

    // Determine Action → Messages: 유효성 검증 후 메시지 갱신
    determine action validateCodeGroup
      executed on field CodeGroup
      affects messages;

    determine action validateCodeValue
      executed on field CodeValue
      affects messages;

    determine action validateParentCode
      executed on field ParentCodeId
      affects messages;

    determine action checkDuplicateCode
      executed on field CodeGroup, CodeValue
      affects messages;
  }

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare
  {
    validation validateCodeGroup;
    validation validateCodeValue;
    validation validateParentCode;
    validation validateSystemCode;
    validation checkDuplicateCode;
  }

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

#### ZC_EACODE (Projection Behavior)

```abap
projection;
strict ( 2 );

define behavior for ZC_EACODE alias Code
{
  use create;
  use update;
  use delete;

  use action setActive;
  use action setInactive;

  // ⬇️ Base의 Side Effects 노출
  use side effects;

  use draft;
}
```

#### ZR_SETTING (시스템 설정)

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

  // ⬇️ Side Effects 정의
  side effects
  {
    // Field → Field: 설정 타입 변경 시 설정 값 검증 트리거
    field SettingType affects field SettingValue;

    // Field → Entity: 설정 카테고리 변경 시 전체 엔티티 갱신
    field SettingCategory affects entity;

    // Determine Action → Messages: 유효성 검증 후 메시지 갱신
    determine action validateSettingKey
      executed on field SettingKey
      affects messages;

    determine action validateSettingValue
      executed on field SettingValue, SettingType
      affects messages;

    determine action validateEditableFlag
      executed on field IsEditable
      affects messages;

    determine action checkDuplicateKey
      executed on field SettingKey
      affects messages;
  }

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare
  {
    validation validateSettingKey;
    validation validateSettingValue;
    validation validateEditableFlag;
    validation checkDuplicateKey;
  }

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

#### ZR_FISCAL_YEAR (회계연도)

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

  // ⬇️ Side Effects 정의
  side effects
  {
    // Field → Field: 시작일/종료일 변경 시 상태 갱신
    field ( StartDate, EndDate ) affects field FiscalStatus;

    // Field → Entity: 현재 회계연도 변경 시 전체 목록 갱신
    field IsCurrent affects entity;

    // Determine Action → Messages: 유효성 검증 후 메시지 갱신
    determine action validateFiscalYear
      executed on field FiscalYear
      affects messages;

    determine action validateDateRange
      executed on field StartDate, EndDate
      affects messages;

    determine action validateCurrentYear
      executed on field IsCurrent
      affects messages;

    determine action checkDuplicateYear
      executed on field FiscalYear
      affects messages;
  }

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

### Side Effects 테스트 체크리스트

- [ ] 필드 변경 시 관련 필드가 자동으로 갱신되는가?
- [ ] 유효성 검증 후 에러 메시지가 즉시 표시되는가?
- [ ] Draft 모드에서 Side Effects가 정상 작동하는가?
- [ ] 연관 엔티티가 올바르게 갱신되는가?
- [ ] 성능 저하 없이 Side Effects가 작동하는가?

### Side Effects 모범 사례

1. **최소한의 Side Effects**: 필요한 경우에만 정의
2. **명확한 의존성**: 필드 간 의존성을 명확하게 정의
3. **성능 고려**: 너무 많은 Side Effects는 성능 저하 유발
4. **테스트 필수**: 모든 Side Effects는 철저히 테스트
5. **문서화**: Side Effects의 목적과 동작을 명확히 문서화

---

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

## Value Help Design

### 개요

SAP Fiori Elements에서 사용자 친화적인 데이터 입력을 위해 Value Help 기능을 제공합니다. Value Help는 사용자가 필드에 값을 입력할 때 검색 가능한 팝업을 통해 올바른 값을 선택할 수 있도록 지원합니다.

### Value Help 설계 원칙

1. **검색 가능성**: 모든 Value Help는 검색 기능을 제공해야 함
2. **다국어 지원**: 한글과 영문 모두 검색 가능해야 함
3. **컨텍스트 인식**: 상황에 맞는 필터링된 데이터 제공
4. **성능 최적화**: 대량 데이터에 대한 페이지네이션 지원
5. **사용자 경험**: 직관적인 컬럼 구성과 정렬 순서
   설계
   용 가능하도록alue Help 사: 키보드만으로도 V
6. **접근성**패턴 사용p alue Hel V한 필드는 동일한**일관성**: 유사. 페이지네이션 적용
   7\*: 대량 데이터는
7. **성능 고려\*터는 미리 필터링링**: 불필요한 데이텍스트 필터
8. **컨로 설정기본 검색 필드필드를 중요한 필드**: 가장
9. **검색 정렬주 찾는 순서로가 가장 자*: 사용자서* **정렬 순
10. 컬럼이 가장 이상적 수**: 3~5개*적절한 컬럼 * 사용 2.이블운 한글 레 이해하기 쉬블**: 사용자가\*\*명확한 컬럼 레이범 사례

11. lue Help 모

### Va시되지 않습니다.

elp에 표e H터는 Valu한이 없는 데이사용자가 권

```

CHECKCheck: #ation.authorizrolsContcesbap
@Ac`a
``없음
# 3. 권한

### 않습니다.Help가 열리지면 Value 지 않으제공하터를 용자가 필수 필

사p,
```

CodeGrouue: troryer.mandatlt.finsumptionp
@Coba

````a필터 누락필수  2.
####`
DIF.
``tity.
ENted-enO repor) T'
    )
  터가 없습니다= '선택 가능한 데이t     tex
  informationy->severitessage=ap_behv_my = if_abseverit      text(
_with_ssageg = new_me  %ms-%tky
  ity_ent %tky = lsUE #(
   PPEND VAL ATIAL.
 elp IS INIF lt_value_hp
I
```aba
elp 데이터 없음 1. Value H##리

## 처lue Help 에러
### Va니다.
두에서 검색이 수행됩검색하면 두 필드 모또는 영문으로 자가 한글
사용n,
````

ameE
CodeNnking: #LOWarch.raSe
@0.8eshold: essThrfuzzinue
@Search.ment: trSearchEledefault

@Search.ameKo,EDIUM
CodeNnking: #Mearch.ra.8
@SThreshold: 0ch.fuzzinesstrue
@Searement: archElaultSech.defap
@Sear지원

````ab# 다국어 검색 ###

En,
```odeName: 'EN'
C.languageicsemantameKo,

@SdeN'
Coe: 'KOguagantics.lano,

@Sem
CodeNameKs.text: true@Semantic``abap

`용
트 어노테이션 활 텍스###

#elp 다국어 지원 Value H##
#가?
검증이 작동하는lp 사용 시 유효성 He 필드에서 Value  [ ] 필수 반영되는가?
-이 올바르게 필드에한 값
- [ ] 선택관적인가?의 컬럼 구성이 직팝업alue Help
- [ ] V능이 양호한가? 성[ ] 대량 데이터에서?
-  정렬 순서가 올바른가[ ]이 작동하는가?
- 반 필터링스트 기컨텍 [ ] 색되는가?
-문 모두 검과 영
- [ ] 한글가 검색 가능한가?ue Help] 모든 Val

- [  체크리스트e Help 테스트# Valu
##``
선순위
` 검색 우         //      #HIGH      ranking:0)
@Search..0 ~ 1. 임계값 (0     // 유사도    shold: 0.8 inessThreuzz
@Search.f색 필드 // 기본 검  rue     ment: thEleSearcfault@Search.de``abap
검색 최적화

`### 3.
````

#0건10,00 // 최대 tegory: #M .sizeCael.resultSet
@ObjectMod/ 최대 1,000건ory: #S /egsizeCatsultSet.del.rejectMo
@Ob대 100건 최y: #XS //eCategoresultSet.sizdel.r
@ObjectMo

```abap Size 제한
esult Set2. R
####
```

);ives_actt_code_id, ide (paren_co ON zea_code~003zeaEX
CREATE INDe);ue, is_activode_valup, cgroode_code (cON zea_de~002 ea_coDEX zINe);
CREATE is_activode_group, zea_code (c~001 ONDEX zea_code IN
CREATEDE 테이블 인덱스 ZEA_CO`sql
--``활용

인덱스 #### 1.

Help 성능 최적화## Value 함께 표시

#. 회계연도 설명과 연도부터 표시
3 최신시 2.태의 회계연도만 표는 CURRENT 상EN 또에서 OP*VHSCAL_YEARFI ZI_CURRENT*면:

1. 필드를 클릭하

사용자가 회계연도) (회계연도 선택lue Help5: 동적 필터링 Va### 시나리오 #으로 표시
이름표시 3. 한글, JSON 옵션 EANMBER, BOOLING, NU표시 2. STR 코드 PE' 그룹의ING*TY'SETTH에서 BY_GROUP_V_EACODE*릭하면:

1. ZI 필드를 클
   사용자가 설정 타입)
   p (설정 타입 선택lue Hel메인 고정값 Va오 4: 도나리#### 시코드만 표시

룹 내의 3. 현재 코드 그과 함께 표시
상위 코드 이름 2.조 표시\_VH에서 계층 구EACODE_TREE면:

1. ZI\_를 클릭하드 필드 상위 코
   사용자가위 코드 선택)
   (상Help e 형 Valu 시나리오 3: 계층 정렬

#### 기준→ 코드 값순서 만 표시

3. 정렬 해당 그룹의 코드Y_GROUP_VH에서\_EACODE_B링
4. ZI 기준으로 필터 선택된 코드 그룹을. 이미 클릭하면:
   1가 코드 값 필드를사용자 값 선택)

Help (코드e Valu텍스트 기반 : 컨나리오 2

#### 시기준 오름차순 정렬

3. 코드 그룹 색 가능영문 검글/목록 표시
4. 한룹 코드 그 활성 모든CODE_VH에서EA면:
5. ZI\_ 그룹 필드를 클릭하가 코드

사용자그룹 선택)(코드 Help 1: 단순 Value 시나리오 리오

####p 사용 시나## Value Hel`

#}
``hangedAt;
alLastC true
LocUI.hidden: @At;

Changedtrue
Lasthidden: @UI.dBy;

gehanue
LastC: tr @UI.hiddentedAt;

true
Creahidden:
@UI.eatedBy;

Cren: true
@UI.hidd
IsSystem;: true
UI.hiddene;

@tiv부'
IsAc '사용 여Text.label:EndUser
}
@ ]ition: 20 }os [ { ponField:ectiel,
stion: 70 } ]n: [ { posientificatio ],
idH }rtance: #HIG60, impon: [ { positiom: eIte lin  
 : { @UI;

SortOrder 순서''정렬el: serText.lab
@EndU ]
}ion: 60 } [ { positcation:tifiden],
i} tion: 50 em: [ { posilineIt: {

@UIntCodeId;Pare }
]
]
}
]
EM }
AS_LINEIType: # { t ons: [
zati visuali ],
}
SC tion: #Airecder', dby: 'SortOr { r: [
sortOrde {
t: [
ationVariansent
pre ],R }
FILTEp', usage: #Grount: 'Coderoup', elemement: 'CodeGlEle { loca : [
Bindingtional addi},

      d': 'CodeInt     elemeH',

REE_VI_EACODE_T 'Z name: {
entity:  
 {
ition: [efineHelpDn.valutioConsump상위 코드'
@abel: 'Text.l @EndUser
}
55 } ]tion:[ { posication: dentifi: {
i@UI
sc;
eDe'설명'
Codl: abeUserText.l@End
} ]
}position: 50: [ { ionificatident: {

@UIodeNameEn;
름'
C영문 이 'Text.label: @EndUser }
]
sition: 40 }: [ { potification iden,
]n: 40 } [ { positiotem:
lineI
@UI: {eNameKo;
름'
Codlabel: '코드 이rText.}
@EndUse: 30 } ]
on positi [ {tification:idenH } ],
ance: #HIG30, import{ position: em: [ lineIt@UI: {
ue;

CodeVal }
]

    ]  }
      ]
               NEITEM }

AS_LI { type: # [
s: ation visualiz
],}
ion: #ASC rect', di'CodeValue { by: ,
C }ASction: # diretOrder',{ by: 'Sor rder: [
sortO {
nt: [
nVariasentatio pre ],

}e: #FILTERp', usagGroument: 'Code eleeGroup',ent: 'CodocalElem { l
inding: [onalB additi },

CodeValue'nt: 'meele
Y_GROUP_VH',ACODE_BZI_E name: 'y: {
tit
en {: [
ionpDefinitalueHeltion.v @Consump 값'
'코드t.label:erTex@EndUs} ]
}
20 position: on: [ { dentificati i } ],
ce: #HIGH20, importann: itiopos: [ { ineItemI: {
l;

@Uroup ]
CodeG]
}
}
]
}
NEITEM: #AS_LIpe { ty  
 : [ualizations vis ],
ASC }
direction: #p', 'CodeGrou { by:
tOrder: [ sor  
 {  
 onVariant: [ntatise pre ,
p'
}Grou: 'Codelement
eCODE_VH','ZI_EA name: {
ntity: e
{
n: [lpDefinitiovalueHensumption.드 그룹'
@Cobel: '코erText.laEndUs }
@ 10 } ]
{ position:ionField: [ct],
sele} osition: 10 tion: [ { pntifica],
ide#HIGH } : rtance 10, imposition: potem: [ {neI{
li @UI: ;

CodeIdruehidden: t ]

@UI.}
on: 10
ositi,
pl: '기본 정보' labe
ENCE,EFERTION_RICA #IDENTIFpe: tyDARD,
ose: #STAN purpo',
Inferal id: 'Gen  
 {
facet: [h
{
@UI.ODE wit view ZC_EACateot }
}
ann
NameKo' }lue: 'CodeDARD, va#STANype: title: { t드 목록',
'공통코l: ura typeNamePl '공통코드',
typeName:
{ headerInfo:{
UI:
@ayer: #CORE
@Metadata.l

````abapp 컬럼 정의
Value Hel서 xtension에 Metadata E 최적화

####p UI# Value Hel``

##edAt
}
`calLastChang
      LodAt,astChangeBy,
      LChangedLast
   edAt,      CreatedBy,
      Creatription,
 Desc
     rrent,   IsCu   ,

tusscalSta]
      Fi }
         ]
             }
 AL_STATUS' 'FISCalue: nstantVcoroup',  'CodeG  { element:       ue' },
   odeValement: 'C, elscalStatus''FialElement:    { loc        : [
 indingonalB      additi    },
    e'
      odeValu element: 'C         OUP_VH',
  Y_GR_EACODE_B: 'ZIme          nay: {
  ntit   e {
       [
       ition: lpDefinvalueHeonsumption.
      @CEndDate,

      artDate,     St

 Year,      Fiscalhold: 0.8
inessThres.fuzz  @Searche
    : trumentultSearchEleSearch.defa   @

 lYearId,cay Fis
  keEAR
{L_Y on ZR_FISCAprojectiony
  as onal_quersactitract tranvider conpro  ISCAL_YEAR
y ZC_Fentite root view true
definarchable: earch.seue
@Sions: trnslowExteMetadata.al 소비 뷰'
@연도 -'회계xt.label: UserTe
@EndHECKnCheck: #Ctiol.authorizassControAcce
@abapw)

``` VieonsumptionEAR (회계연도 CISCAL_Y_F#### ZC
}
````

stChangedAtLaLocal dAt,
LastChange dBy,
astChange LtedAt,

      CreatedBy,
      Creative,  IsAc
    ublic,sP Ible,
     Edita
      IsettingDesc,   S,

gory SettingCate.8
Threshold: 0ssuzzineearch.fue
@St: trmenchEleearh.defaultSrcSea @
]
} }

         ngCategory'timent: 'Setele

_VH',EGORYG_CATSETTIN'ZI_: name ntity: {
e {
: [
pDefinitionvalueHelnsumption.
@Co
ettingType,
S ] }
]
E' }
SETTING_TYPlue: 'tantVa, consCodeGroup'ement: ' { el },
alue': 'CodeVe', elementgTyp 'SettinalElement: { loc  
 ding: [inalBtion addi,
}
Value'ent: 'Code elem
\_VH',\_GROUPDE_BYACO_E name: 'ZI entity: {
{

     ition: [lpDefinon.valueHesumpti    @Conalue,

gV Settin
gKey,
Settind: 0.8
holzzinessThresh.fuSearc
@et: truemenarchElSerch.defaultSea

      @d,y SettingI{

ke
TINGn on ZR_SETojectioas pr
ery_quionalransactntract t provider co
C_SETTINGew entity Zoot viine rue
deftrhable: earch.searcns: true
@Sensio.allowExt
@Metadata- 소비 뷰'설정 '시스템 rText.label:@EndUse
heck: #CHECKorizationCthol.auAccessContr```abap
@

ew)tion Vi 설정 Consump (시스템 ZC_SETTING
####``CODE
}`\_EActed to ZC : redireode_ParentC 관관계
// 연

tChangedAt,LasLocal ChangedAt,

      LastedBy,astChang  L,
    reatedAtBy,
      C     CreatedActive,
    Isem,
     IsSyst  er,
     SortOrd

ntCodeId,
re Pa ]
}
]
Id' }
'Code: elementCodeId',: 'ParentementlocalEl { ,
: #FILTER }roup', usagement: 'CodeGoup', ele'CodeGralElement: oc { l g: [
lBindin additiona },
'
t: 'CodeId elemen \_VH',
ODE_TREEme: 'ZI_EAC na : {
entity {
inition: [
DefHelpaluetion.vsump@Con sc,

    DeCode   meEn,
       CodeNa,

CodeNameKo 0.8
Threshold:zziness@Search.fu
t: truearchElemenaultSe.defarch @Se

    CodeValue,     0.8

sThreshold: h.fuzzinesrc @Sea true
ment:SearchEleultefa @Search.d]
}

            ]alue' }

CodeV element: 'ue',eVal 'Codlement:ocalE { l},
LTER #FI usage: Group',ent: 'CodelemeGroup', e 'CodalElement: { loc[
Binding: onal additi },
deValue'
ement: 'Co el \_VH',
E_BY_GROUP: 'ZI_EACOD name y: {
entit {
ition: [
HelpDefinion.valuempt @Consu,

    oup CodeGr.8
     old: 0essThreshfuzzinrch. @Sea
     ment: truerchEleultSeach.defa @Sear    ]
          }
     ]

' }
: 'CodeGroupelementeGroup', ment: 'Cod{ localEle inding: [
itionalB add
},roup'
deGelement: 'Co  
 H',DE_V 'ZI_EACO name: entity: {

              {tion: [

DefinilueHelption.vaonsump @C,

Id key Code{
R_EACODE
ction on Zje
as proery_qualsactionontract tranrovider cDE
pty ZC_EACOot view enti
define roe: trueablrchrch.searue
@Seasions: txtena.allowE'
@Metadat'공통코드 - 소비 뷰: abelt.l@EndUserTexHECK
#C: nCheckauthorizatiossControl.ap
@Acce```abn View)

ptionsumDE (공통코드 CoCO# ZC_EA 적용

###어노테이션 Value Help ###```

ENT'
'CURRus = alStat'
or Fiscatus = 'OPENalSt
Fiscewhertion
}
Descrip : true
xttics.te @Seman

     tatus,alS      FiscdDate,

      En StartDate,ar,

         FiscalYe

ue.text: trics @Semant #HIGH
anking:@Search.r0.8
Threshold: fuzzinessearch. @S t: true
chElemenearch.defaultS
@SearYearId,
y Fiscal#HIGH
keg: h.rankinrc @Sea: 0.8
sThreshold.fuzzines @Searchent: true
emSearchElfaultearch.de
{
@SFISCAL_YEARect from ZI_el
as sR_VHAL_YEAURRENT_FISCtity ZI_Cew envie #XS
defintegory:Set.sizeCaltodel.resu@ObjectMle: true
h.searchab'
@Searcelp연도 Value H'현재 회계: labelerText.dUs@EnECK
#CHck:ionChel.authorizatAccessContro
@```abap니다.

alue Help입회계연도만 표시하는 V
현재 활성화된 p)
Value Hel (현재 회계연도 SCAL*YEAR_VH_FINTCURREZI*. #### 6`

n
}
``scriptio De
text: truentics. @Semarent,

IsCur
tus,FiscalSta
,ate EndDStartDate,

      calYear,
      Fis

truecs.text: anti @Sem
#HIGHng:earch.ranki @Sld: 0.8
hreshozinessTearch.fuz @S
nt: truechEleme.defaultSearearch @SarId,

lYesca Fi#HIGH
keyanking: h.rarc
@Sed: 0.8resholinessThh.fuzz @Searc
ent: truechElem.defaultSear @Search_YEAR
{
I_FISCALom Z fras selectH
AL_YEAR_V ZI_FISCew entity vine #XS
defiategory:et.sizeCel.resultSjectMod
@Obe: true.searchablchelp'
@Sear연도 Value H.label: '회계serTextHECK
@EndUheck: #CrizationCthorol.aussCont
@Acce

```abapHelp입니다.
Value 위한 택을 회계연도 선elp)

Value H_VH (회계연도 _FISCAL_YEAR# 5. ZI``

###gCategory
`tin Set
group by
  'Y'IsActive =where
  yCount
}
as Categor count(*)
ory,
ingCateg  key Sette
ext: truics.tmant
      @Seing: #HIGHarch.rank@Se     .8
 d: 0sholhreuzzinessT@Search.f
      nt: trueemeultSearchElSearch.defa   @   TING
{
ETrom ZI_S select f as_VH
 ING_CATEGORYZI_SETTntity ine view e
defategory: #XSeCt.sizultSeodel.restMtrue
@Objecle: earchabh.s
@Searc' Value Help: '설정 카테고리t.labelrTexECK
@EndUseCheck: #CHuthorizationtrol.acessCon@Ac``abap
입니다.

`alue Help리 선택을 위한 V시스템 설정 카테고Help)

alue 정 카테고리 VY_VH (설EGORETTING_CAT## 4. ZI_S'
```

##tive = 'YIsAc
Code.re
whee
}tive.IsAc Codder,
Or Code.Sort ,

CodeNamearentNameKo as Pt.Code_Paren true
: tics.textSeman

      @arentCodeId,e.Pod,
      CDesc Code.Code    deNameEn,

Code.Co

o,deNameK Code.Co true
t:ntics.tex
@Sema: #MEDIUMarch.ranking @Se.8
shold: 0Thre.fuzzinessearchue
@Snt: trrchElemeSeach.default @Sear
Value,
Code.CodeIGH
ng: #HSearch.ranki8
@d: 0.ssThresholh.fuzzine @Searc
ement: truearchEl.defaultSearch@Se p,

de.CodeGrou CoId,

dee.Co Cod
keying: #HIGHch.rankSear @
ld: 0.8shohreuzzinessT@Search.frue
lement: thErcefaultSeaarch.dSe @ d
{
rent.CodeId = \_PaentCodeI.Parodeent on Cas \_Par_EACODE .1] to ZIociation [0. assde
as Co_EACODE ZIt from
as selecE_VHODE_TREity ZI_EACne view entXS
defiory: #izeCateg.s.resultSetjectModel
@Obtruesearchable: arch.@Sep'
el드 Value H층형 공통코bel: '계rText.laK
@EndUse#CHECheck: onCati.authorizccessControlabap
@A다.

```e Help입니표시하는 Valu계층형 코드를 계를 가진 식 관

부모-자Value Help) 코드 층형EE_VH (계_EACODE_TR## 3. ZI
```

##'Y'ive = ere
IsAct
whActive
}
IsortOrder,
SDesc, Code

ameEn,
CodeNW#LOanking: @Search.r
0.8d:olshinessThrearch.fuzz @Se
: truementltSearchEleearch.defau @S

meKo, CodeNat: true
mantics.tex @SeIUM
ing: #MEDank @Search.r0.8
hreshold: nessTearch.fuzzi
@Sment: trueSearchElech.default
@Searalue,
odeVIGH
C: #Hking.ran @Search 0.8
reshold:essThch.fuzzinear@S  
 t: truehElemenSearcdefaultrch. @Sea

     roup,
      CodeG truetory:r.manda.filteonsumption @C,

       key CodeIding: #HIGH

rank @Search.: 0.8
sholdreuzzinessTh @Search.f
ement: trueSearchElh.defaultearc
@S_EACODE
{from ZI as select \_GROUP_VH
EACODE_BYentity ZI_e view #XS
defineCategory: sultSet.siztModel.re@Objecue
le: trh.searchabarc Help'
@Sealue그룹별 공통코드 V코드 abel: 'Text.lser
@EndUk: #CHECKionCheczatrithool.aussContrap
@Acce.

````abHelp입니다alue 기반 V표시하는 컨텍스트 그룹에 속한 코드만
특정 코드 ue Help)
룹별 ValH (코드 그UP_VACODE_BY_GRO_E ZI`

#### 2.ve = 'Y'
``
  IsActieree
}
whivsAct     Irder,
       SortOId,
arentCode
      Pesc,odeD  C

    odeNameEn,      C: #LOW
anking   @Search.r0.8
   : oldinessThresh@Search.fuzz
      rue: tentearchElem.defaultS@Search     ameKo,

 odeN  Cue
    s.text: tr  @SemanticMEDIUM
    : #.ranking@Search      .8
 0old:sThreshesuzzin.f @Searche
     trut: chElementSearrch.defaul   @Sealue,

   eVa   CodH
   king: #HIGran@Search.
    eshold: 0.8essThrzzin @Search.fu     ue
nt: trarchElemech.defaultSe     @Searp,

   CodeGrou
    HIGHng: #earch.ranki
      @Seshold: 0.8sThrnesrch.fuzziSeaue
      @ment: trarchEleultSedefa @Search.

 CodeId,keyIGH
  : #Hking.ran@Search0.8
      reshold: uzzinessTharch.f@Se
  uetrchElement: ultSeardefa @Search.{

om ZI_EACODEect frselas   EACODE_VH
ZI_entity w  viedefinegory: #XS
izeCateSet.sresultectModel.: true
@Objh.searchable'
@Searcelp H '공통코드 ValueText.label:dUser
@EnECK: #CHckrizationCheauthol.cessContro``abap
@Ac
`다.
iew입니lp Vlue He한 Va코드 선택을 위elp)

공통e H코드 ValuCODE_VH (공통 ZI_EA
#### 1.
S Viewsp 전용 CD Value Hel서

###정렬 순성과 컬럼 구 직관적인 경험**:자 지원
5. **사용한 페이지네이션 터에 대적화**: 대량 데이*성능 최공
4. *터링된 데이터 제 필식**: 상황에 맞는스트 인컨텍해야 함
3. ** 검색 가능모두과 영문 지원**: 한글함
2. **다국어 기능을 제공해야 는 검색  Value Help 모든*검색 가능성**:. *칙

1 Help 설계 원
### Value도록 지원합니다.
수 있바른 값을 선택할 을 통해 올팝업한 색 가능때 검 필드에 값을 입력할 용자가p는 사 Helalue V합니다.제공기능을 lp alue He데이터 입력을 위해 V인 에서 사용자 친화적i Elements Fior

SAP### 개요
Design
Value Help
##

### V
alue Help 전용 CDS Views

공통모듈은 다른 모듈에서 재사용 가능한 Value Help View를 제공합니다. 상세 설계는 별도 문서를 참조하세요.

**참조**: #[[file:value-help-design.md]]

#### 주요 Value Help Views

1. **ZI_EACODE_VH**: 공통코드 기본 Value Help
   - 모든 활성 공통코드 표시
   - 한글/영문 검색 지원
   - 코드 그룹, 코드 값, 코드 이름으로 검색 가능

2. **ZI_EACODE_BY_GROUP_VH**: 코드 그룹별 Value Help
   - 특정 코드 그룹의 코드만 표시
   - 컨텍스트 기반 필터링
   - 정렬 순서 기준 정렬

3. **ZI_EACODE_TREE_VH**: 계층형 코드 Value Help
   - 부모-자식 관계 표시
   - 상위 코드 이름 함께 표시
   - 계층 구조 탐색 지원

4. **ZI_SETTING_CATEGORY_VH**: 설정 카테고리 Value Help
   - 설정 카테고리 목록 표시
   - 카테고리별 설정 개수 표시

5. **ZI_FISCAL_YEAR_VH**: 회계연도 Value Help
   - 모든 회계연도 표시
   - 회계연도 설명 함께 표시

6. **ZI_CURRENT_FISCAL_YEAR_VH**: 현재 회계연도 Value Help
   - OPEN 또는 CURRENT 상태의 회계연도만 표시
   - 최신 연도부터 표시

### Value Help 적용 예시

#### 공통코드 필드에 Value Help 적용

```abap
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZI_EACODE_BY_GROUP_VH',
      element: 'CodeValue'
    },
    additionalBinding: [
      { localElement: 'CodeGroup', element: 'CodeGroup', usage: #FILTER },
      { localElement: 'CodeValue', element: 'CodeValue' }
    ]
  }
]
CodeValue;
````

#### 시스템 설정 타입에 Value Help 적용

```abap
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZI_EACODE_BY_GROUP_VH',
      element: 'CodeValue'
    },
    additionalBinding: [
      { localElement: 'SettingType', element: 'CodeValue' },
      { element: 'CodeGroup', constantValue: 'SETTING_TYPE' }
    ]
  }
]
SettingType;
```

### Value Help 사용 가이드라인

1. **검색 가능성**: 모든 Value Help는 한글/영문 검색 지원
2. **컨텍스트 인식**: 상황에 맞는 필터링된 데이터 제공
3. **성능 최적화**: 대량 데이터는 페이지네이션 적용
4. **일관성**: 유사한 필드는 동일한 Value Help 패턴 사용
5. **재사용성**: 다른 모듈에서 공통 Value Help 재사용

### Value Help 테스트 체크리스트

- [ ] 모든 Value Help가 검색 가능한가?
- [ ] 한글과 영문 모두 검색되는가?
- [ ] 컨텍스트 기반 필터링이 작동하는가?
- [ ] 정렬 순서가 올바른가?
- [ ] 대량 데이터에서 성능이 양호한가?
- [ ] Value Help 팝업의 컬럼 구성이 직관적인가?
- [ ] 선택한 값이 올바르게 필드에 반영되는가?
