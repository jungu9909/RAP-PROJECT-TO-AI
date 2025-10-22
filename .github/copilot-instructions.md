# GitHub Copilot Instructions for SAP RAP Development

> Auto-generated from Claude Code Skills and Kiro Steering Files

## Core Guidelines

# SAP RAP 개발 가이드

이 문서는 SAP RAP (RESTFUL ABAP Programming) 개발 시 일관성과 품질을 보장하기 위한 핵심 가이드입니다.

## 프로젝트 구조

SAP RAP 프로젝트는 다음 3계층 아키텍처를 따릅니다:

```
Database Table(s) (ZEA_*)
    ↓
Interface View (ZI_*) - 재사용 가능한 데이터 모델
    - 단일/다중 테이블 조인 가능
    - Associations (표준, 텍스트, Value Help)
    - 계산 필드 (CONCAT, CASE, CAST)
    - WHERE 절 필터링
    - Aggregations (선택적)
    ↓
Root View (ZR_*) - 트랜잭셔널 동작 레이어
    - Interface View 참조
    - Compositions (부모-자식)
    - 비즈니스 로직 오케스트레이션
    ↓
Consumption View (ZC_*) - UI 프로젝션
    - UI 전용 필드
    - 리다이렉트된 연관
```

## 명명 규칙

- **테이블**: `ZEA_[ENTITY]` (예: `ZEA_CODE`, `ZEA_SETTING`)
- **Interface View**: `ZI_[ENTITY]` (예: `ZI_EACODE`, `ZI_SETTING`)
- **Root View**: `ZR_[ENTITY]` (예: `ZR_EACODE`, `ZR_SETTING`)
- **Consumption View**: `ZC_[ENTITY]` (예: `ZC_EACODE`, `ZC_SETTING`)
- **Behavior Pool**: `ZBP_R_[ENTITY]` (예: `ZBP_R_EACODE`)
- **Metadata Extension**: `ZC_[ENTITY]` (예: `ZC_EACODE.ddlx`)

## 핵심 원칙

### 1. CDS View 생성

- Interface View는 재사용 가능한 데이터 모델 (BASIC/COMPOSITE/CONSUMPTION 타입)
  - Associations 포함 가능
  - 계산 필드, 조인, WHERE 절 사용 가능
  - Compositions는 사용 불가 (Root View에서만)
- Root View는 Interface View 참조
  - Compositions (부모-자식 관계) 정의
  - 추가 Associations 정의
- Consumption View는 `as projection on` 사용, 연관은 `redirected to` 사용
- 모든 레이블은 한글로 작성

### 2. Behavior 구현

- Validation은 `on save` 타이밍 사용
- Determination은 `on modify` 타이밍 사용
- 모든 EML 작업에 `IN LOCAL MODE` 사용 (Behavior Pool 내부)
- 에러 메시지는 한글로 작성
- `failed`와 `reported` 테이블 모두에 에러 보고

### 3. UI Annotations

- Metadata Extension 파일 사용 (`.ddlx`)
- `@Metadata.layer: #CORE` 사용
- 모든 사용자 대면 필드에 한글 레이블 추가
- 관리 필드는 별도 섹션으로 그룹화
- 기술 필드는 `@UI.hidden: true`로 숨김

### 4. 에러 처리

```abap
" 에러 보고 패턴
APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
APPEND VALUE #(
  %tky = ls_entity-%tky
  %msg = new_message_with_text(
    severity = if_abap_behv_message=>severity-error
    text = '한글 에러 메시지'
  )
  %element-field_name = if_abap_behv=>mk-on
) TO reported-entity.
```

### 5. EML 작업

```abap
" READ 패턴
READ ENTITIES OF zr_entity IN LOCAL MODE
  ENTITY entity
    FIELDS ( field1 field2 )
    WITH CORRESPONDING #( keys )
  RESULT DATA(lt_entities).

" MODIFY 패턴
MODIFY ENTITIES OF zr_entity IN LOCAL MODE
  ENTITY entity
    UPDATE FIELDS ( field1 )
    WITH VALUE #(
      FOR ls_entity IN lt_entities (
        %tky = ls_entity-%tky
        field1 = 'NEW_VALUE'
      )
    ).
```

## 스킬 참조

프로젝트에는 다음 전문 스킬 문서들이 있습니다:

#[[file:.claude/skills/sap-cds-generator/SKILL.md]] #[[file:.claude/skills/sap-behavior-impl/SKILL.md]] #[[file:.claude/skills/sap-eml-operations/SKILL.md]] #[[file:.claude/skills/sap-korean-labels/SKILL.md]] #[[file:.claude/skills/sap-fiori-annotations/SKILL.md]] #[[file:.claude/skills/sap-rap-advanced/SKILL.md]] #[[file:.claude/skills/sap-test-generator/SKILL.md]]

## 작업 흐름

### 새 엔티티 생성 시:

1. **CDS Views 생성** (sap-cds-generator 스킬 참조)

   - Interface View (ZI\_\*)
   - Root View (ZR\_\*)
   - Consumption View (ZC\_\*)

2. **Behavior Definition 생성** (sap-behavior-impl 스킬 참조)

   - BDEF 파일 생성
   - Validations, Determinations, Actions 정의

3. **Behavior Implementation** (sap-eml-operations 스킬 참조)

   - Behavior Pool 클래스 구현
   - EML 작업으로 로직 구현

4. **UI Annotations 추가** (sap-korean-labels 스킬 참조)

   - Metadata Extension 생성
   - 한글 레이블 추가
   - Facets, LineItems 정의

5. **Service Definition & Binding**
   - Service Definition 생성
   - Service Binding 생성 (OData V4)

## 품질 체크리스트

- [ ] 모든 CDS View에 한글 레이블 있음
- [ ] Behavior Pool에서 IN LOCAL MODE 사용
- [ ] 에러 메시지가 한글로 작성됨
- [ ] 관리 필드가 읽기 전용으로 설정됨
- [ ] 시스템 코드 보호 로직 구현됨
- [ ] 필수 필드 검증 구현됨
- [ ] 중복 체크 검증 구현됨 (필요 시)
- [ ] UI에서 기술 필드가 숨겨짐

## 코드 스타일

- ABAP 코드는 소문자 사용
- 변수명은 명확하고 설명적으로
- 주석은 한글로 작성
- 일관된 들여쓰기 사용
- EML 작업은 명확한 구조로 작성

---

# SAP RAP 코드 패턴

이 문서는 SAP RAP 코드 작성 시 자동으로 참조되는 패턴 가이드입니다.

## Validation 패턴

### 필수 필드 검증

```abap
METHOD validateRequired.
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field_name )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  LOOP AT lt_entities INTO DATA(ls_entity)
    WHERE field_name IS INITIAL.

    APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
    APPEND VALUE #(
      %tky = ls_entity-%tky
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text = '필드는 필수입니다.'
      )
      %element-field_name = if_abap_behv=>mk-on
    ) TO reported-entity.
  ENDLOOP.
ENDMETHOD.
```

### 중복 체크 검증

```abap
METHOD validateDuplicate.
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( key_field )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  LOOP AT lt_entities INTO DATA(ls_entity).
    SELECT SINGLE FROM ztable
      FIELDS key_field
      WHERE key_field = @ls_entity-key_field
      INTO @DATA(lv_exists).

    IF sy-subrc = 0.
      APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '중복된 값이 존재합니다.'
        )
      ) TO reported-entity.
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

### 시스템 코드 보호

```abap
METHOD validateSystemCode.
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( is_system )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  LOOP AT lt_entities INTO DATA(ls_entity)
    WHERE is_system = abap_true.

    APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
    APPEND VALUE #(
      %tky = ls_entity-%tky
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text = '시스템 코드는 수정/삭제할 수 없습니다.'
      )
    ) TO reported-entity.
  ENDLOOP.
ENDMETHOD.
```

## Determination 패턴

### 기본값 설정

```abap
METHOD setDefaultValues.
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field1 field2 )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( field1 field2 )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          field1 = COND #( WHEN ls_entity-field1 IS INITIAL
                          THEN 'DEFAULT_VALUE'
                          ELSE ls_entity-field1 )
          field2 = COND #( WHEN ls_entity-field2 IS INITIAL
                          THEN abap_true
                          ELSE ls_entity-field2 )
        )
      ).
ENDMETHOD.
```

### 계산 필드 업데이트

```abap
METHOD calculateTotal.
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( quantity price )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( total )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          total = ls_entity-quantity * ls_entity-price
        )
      ).
ENDMETHOD.
```

## Action 패턴

### 상태 변경 액션

```abap
METHOD setActive.
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( is_active )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          is_active = abap_true
        )
      ).

  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_result).

  result = VALUE #(
    FOR ls_result IN lt_result (
      %tky = ls_result-%tky
      %param = ls_result
    )
  ).
ENDMETHOD.
```

## CDS View 패턴

### Interface View 템플릿

```cds
// BASIC Interface View - 단순 테이블 노출
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '[한글 설명]'
@VDM.viewType:#BASIC
define view entity ZI_[ENTITY]
  as select from [TABLE]

  // Associations 사용 가능
  association [0..1] to ZI_PARENT as _Parent
    on $projection.ParentId = _Parent.Id
{
  key field1,
  key field2,
      field3,

      // 계산 필드 사용 가능
      @Semantics.text: true
      concat(field1, field2) as DisplayText,

      @Semantics.user.createdBy: true
      created_by,
      @Semantics.systemDateTime.createdAt: true
      created_at,
      @Semantics.user.lastChangedBy: true
      last_changed_by,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at,

      // Association 노출
      _Parent
}

// COMPOSITE Interface View - 복잡한 비즈니스 로직
// - 다중 테이블 조인 가능
// - WHERE 절 사용 가능
// - 중첩 association 접근 가능
// - CASE, CAST, COALESCE 등 표현식 사용 가능
```

### Root View 템플릿

```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '[한글 설명]'
define root view entity ZR_[ENTITY]
  as select from ZI_[ENTITY]

  association [0..1] to ZI_PARENT as _Parent
    on $projection.ParentId = _Parent.Id
{
  key field1,
  key field2,
      field3,

      created_by,
      created_at,
      last_changed_by,
      last_changed_at,

      _Parent
}
```

### Consumption View 템플릿

```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '[한글 설명]'
@Metadata.allowExtensions: true
@Search.searchable: true

define view entity ZC_[ENTITY]
  as projection on ZR_[ENTITY]
{
      @Search.defaultSearchElement: true
  key field1,
  key field2,
      field3,

      created_by,
      created_at,
      last_changed_by,
      last_changed_at,

      _Parent : redirected to ZC_PARENT
}
```

## Behavior Definition 패턴

### Managed with Draft 템플릿

```abap
managed implementation in class zbp_r_[entity] unique;
strict ( 2 );
with draft;

define behavior for ZR_[ENTITY] alias [Entity]
persistent table [TABLE]
draft table [DRAFT_TABLE]
lock master total etag last_changed_at
authorization master ( instance )
etag master local_last_changed_at
{
  create;
  update;
  delete;

  draft action Edit;
  draft action Activate;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  field ( readonly )
    created_by,
    created_at,
    last_changed_by,
    last_changed_at,
    local_last_changed_at;

  field ( mandatory )
    field1,
    field2;

  validation validateField1 on save
  {
    field field1;
    create;
    update;
  }

  determination setDefaultValues on modify
  {
    create;
  }

  mapping for [TABLE]
  {
    field1 = field1;
    field2 = field2;
  }
}
```

## Metadata Extension 패턴

### 기본 구조

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '[엔티티명]',
    typeNamePlural: '[엔티티명 복수]',
    title: {
      type: #STANDARD,
      value: 'FieldName'
    }
  }
}
annotate view ZC_[ENTITY] with
{
  @UI.selectionField: [{ position: 10 }]
  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  @UI.identification: [{ position: 10 }]
  @EndUserText.label: '한글 레이블'
  Field1;

  @UI.facet: [
    {
      id: 'BasicInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    }
  ]
}
```

## 일반 원칙

1. **항상 IN LOCAL MODE 사용** (Behavior Pool 내부)
2. **에러는 failed와 reported 모두에 보고**
3. **한글 메시지 사용**
4. **%tky로 엔티티 키 참조**
5. **CORRESPONDING #( keys ) 사용**
6. **명확한 변수명 사용**
7. **일관된 코드 스타일 유지**

---

## Detailed Skills

# SAP Behavior Implementation Skill

This skill helps generate SAP RAP Behavior Definitions and their implementations following SAP best practices.

## When to Use

- User asks to create Behavior Definition for an entity
- User wants to add Validations, Determinations, or Actions
- User needs to implement business logic in RAP
- User asks for managed or unmanaged behavior implementation

## Behavior Definition Structure

### Managed Implementation (with Draft)
```abap
managed implementation in class zbp_r_[entity] unique;
strict ( 2 );
with draft;

define behavior for ZR_[ENTITY] alias [Entity]
persistent table [TABLE_NAME]
draft table [DRAFT_TABLE]
lock master total etag last_changed_at
authorization master ( instance )
etag master local_last_changed_at
{
  // Standard operations
  create;
  update;
  delete;

  // Draft operations
  draft action Edit;
  draft action Activate;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  // Field properties
  field ( readonly )
    created_by,
    created_at,
    last_changed_by,
    last_changed_at,
    local_last_changed_at;

  field ( mandatory )
    field1,
    field2;

  // Validations
  validation validateField1 on save
  {
    field field1;
    create;
    update;
  }

  // Determinations
  determination setDefaultValues on modify
  {
    create;
  }

  // Actions
  action ( features : instance ) setActive result [1] $self;

  // Associations
  association _Child { create; with draft; }

  // Mapping
  mapping for [TABLE_NAME]
  {
    field1 = field1;
    field2 = field2;
  }
}
```

## Implementation Components

### 1. Validations

**Definition in BDEF:**
```abap
validation validateFieldName on save
{
  field field_name;
  create;
  update;
}
```

**Implementation in Behavior Pool:**
```abap
METHOD validateFieldName.
  " Read entities
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field_name )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  LOOP AT lt_entities INTO DATA(ls_entity).
    " Validation logic
    IF ls_entity-field_name IS INITIAL.
      " Report error
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %state_area = 'VALIDATE_FIELD'
      ) TO reported-entity.

      APPEND VALUE #(
        %tky = ls_entity-%tky
        %state_area = 'VALIDATE_FIELD'
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '필드명은 필수입니다.'
        )
        %element-field_name = if_abap_behv=>mk-on
      ) TO reported-entity.

      APPEND VALUE #(
        %tky = ls_entity-%tky
        %state_area = 'VALIDATE_FIELD'
      ) TO failed-entity.
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

### 2. Determinations

**Definition in BDEF:**
```abap
determination setDefaultValues on modify
{
  create;
}
```

**Implementation in Behavior Pool:**
```abap
METHOD setDefaultValues.
  " Read entities
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field1 field2 )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Remove entities where values are already set
  DELETE lt_entities WHERE field1 IS NOT INITIAL.
  CHECK lt_entities IS NOT INITIAL.

  " Set default values
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( field1 field2 )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          field1 = 'DEFAULT_VALUE'
          field2 = abap_true
        )
      )
    REPORTED DATA(update_reported).

  " Set the changing parameter
  reported = CORRESPONDING #( DEEP update_reported ).
ENDMETHOD.
```

### Draft Determine Action Prepare
When using draft, validations and determinations must be executed before activation:

**Definition in BDEF:**
```abap
draft determine action Prepare
{
  validation validateField1;
  validation validateField2;
  determination setDefaultValues;
}
```

### 3. Actions

#### A. Simple Action (No Parameter)
**Definition in BDEF:**
```abap
action setActive result [1] $self;
```

**Implementation in Behavior Pool:**
```abap
METHOD setActive.
  " Modify entities
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( is_active )
      WITH VALUE #(
        FOR key IN keys (
          %tky = key-%tky
          is_active = abap_true
        )
      )
    FAILED failed
    REPORTED reported.

  " Read changed data for action result
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      ALL FIELDS WITH
      CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Set the action result parameter
  result = VALUE #(
    FOR ls_entity IN lt_entities (
      %tky = ls_entity-%tky
      %param = ls_entity
    )
  ).
ENDMETHOD.
```

#### B. Action with Parameter
**Abstract Entity for Parameter:**
```cds
@EndUserText.label: 'Discount Parameters'
define abstract entity ZD_DiscountParams
{
  discount_percent : abap.int1;
}
```

**Definition in BDEF:**
```abap
action deductDiscount parameter ZD_DiscountParams result [1] $self;
```

**Implementation in Behavior Pool:**
```abap
METHOD deductDiscount.
  DATA travels_for_update TYPE TABLE FOR UPDATE zr_travel.
  DATA(keys_with_valid_discount) = keys.

  " Check and handle invalid discount values
  LOOP AT keys_with_valid_discount ASSIGNING FIELD-SYMBOL(<key>)
    WHERE %param-discount_percent IS INITIAL
       OR %param-discount_percent > 100
       OR %param-discount_percent <= 0.

    " Report invalid discount value
    APPEND VALUE #( %tky = <key>-%tky ) TO failed-travel.
    APPEND VALUE #(
      %tky = <key>-%tky
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text = '할인율은 0보다 크고 100 이하여야 합니다.'
      )
      %element-TotalPrice = if_abap_behv=>mk-on
      %op-%action-deductDiscount = if_abap_behv=>mk-on
    ) TO reported-travel.

    " Remove invalid entry
    DELETE keys_with_valid_discount.
  ENDLOOP.

  " Check valid discount values exist
  CHECK keys_with_valid_discount IS NOT INITIAL.

  " Read relevant travel instance data
  READ ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      FIELDS ( BookingFee )
      WITH CORRESPONDING #( keys_with_valid_discount )
    RESULT DATA(lt_travels).

  LOOP AT lt_travels ASSIGNING FIELD-SYMBOL(<travel>).
    DATA(discount_percent) =
      keys_with_valid_discount[ KEY draft %tky = <travel>-%tky ]-%param-discount_percent.
    DATA(percentage) = discount_percent / 100.
    DATA(reduced_fee) = <travel>-BookingFee * ( 1 - percentage ).

    APPEND VALUE #(
      %tky = <travel>-%tky
      BookingFee = reduced_fee
    ) TO travels_for_update.
  ENDLOOP.

  " Update data with reduced fee
  MODIFY ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      UPDATE FIELDS ( BookingFee )
      WITH travels_for_update.

  " Read changed data for action result
  READ ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      ALL FIELDS WITH CORRESPONDING #( lt_travels )
    RESULT DATA(lt_travels_with_discount).

  " Set action result
  result = VALUE #(
    FOR travel IN lt_travels_with_discount (
      %tky = travel-%tky
      %param = travel
    )
  ).
ENDMETHOD.
```

#### C. Factory Action (Copy Instance)
**Definition in BDEF:**
```abap
factory action copyTravel [1];
```

**Implementation in Behavior Pool:**
```abap
METHOD copyTravel.
  DATA travels TYPE TABLE FOR CREATE zr_travel\\travel.

  " Remove travel instances with initial %cid
  READ TABLE keys WITH KEY %cid = '' INTO DATA(key_with_initial_cid).
  ASSERT key_with_initial_cid IS INITIAL.

  " Read the data from the travel instances to be copied
  READ ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_travel_read)
    FAILED failed.

  LOOP AT lt_travel_read ASSIGNING FIELD-SYMBOL(<travel>).
    " Fill in travel container for creating new travel instance
    APPEND VALUE #(
      %cid = keys[ KEY entity %key = <travel>-%key ]-%cid
      %is_draft = keys[ KEY entity %key = <travel>-%key ]-%param-%is_draft
      %data = CORRESPONDING #( <travel> EXCEPT TravelID )
    ) TO travels ASSIGNING FIELD-SYMBOL(<new_travel>).

    " Adjust the copied travel instance data
    <new_travel>-BeginDate = cl_abap_context_info=>get_system_date( ).
    <new_travel>-EndDate = cl_abap_context_info=>get_system_date( ) + 30.
    <new_travel>-OverallStatus = 'O'. "Open
  ENDLOOP.

  " Create new BO instance
  MODIFY ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      CREATE FIELDS ( AgencyID CustomerID BeginDate EndDate
                      BookingFee TotalPrice CurrencyCode
                      OverallStatus Description )
        WITH travels
    MAPPED DATA(mapped_create).

  " Set the new BO instances
  mapped-travel = mapped_create-travel.
ENDMETHOD.
```

## Common Validation Patterns

### 1. Required Field Validation
```abap
IF ls_entity-field_name IS INITIAL.
  APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text = '필드는 필수입니다.'
    )
    %element-field_name = if_abap_behv=>mk-on
  ) TO reported-entity.
ENDIF.
```

### 2. Duplicate Check Validation
```abap
SELECT FROM ztable
  FIELDS field1, field2
  WHERE field1 = @ls_entity-field1
    AND field2 = @ls_entity-field2
  INTO @DATA(ls_duplicate).
ENDSELECT.

IF sy-subrc = 0.
  " Duplicate found
  APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text = '중복된 값이 존재합니다.'
    )
  ) TO reported-entity.
ENDIF.
```

### 3. System Code Protection
```abap
IF ls_entity-is_system = abap_true.
  APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text = '시스템 코드는 삭제할 수 없습니다.'
    )
  ) TO reported-entity.
ENDIF.
```

### 4. Foreign Key Validation
```abap
SELECT SINGLE FROM zi_parent
  FIELDS id
  WHERE id = @ls_entity-parent_id
  INTO @DATA(lv_parent_id).

IF sy-subrc <> 0.
  APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text = '존재하지 않는 상위 코드입니다.'
    )
    %element-parent_id = if_abap_behv=>mk-on
  ) TO reported-entity.
ENDIF.
```

## Common Determination Patterns

### 1. Set Default Values on Create
```abap
field1 = COND #( WHEN ls_entity-field1 IS INITIAL
                THEN 'DEFAULT'
                ELSE ls_entity-field1 )
```

### 2. Auto-numbering
```abap
TRY.
    cl_numberrange_runtime=>number_get(
      EXPORTING
        nr_range_nr = '01'
        object = 'Z_ENTITY'
      IMPORTING
        number = DATA(lv_number)
    ).
    field_id = lv_number.
  CATCH cx_number_ranges INTO DATA(lx_error).
    " Handle error
ENDTRY.
```

### 3. Calculate Derived Fields
```abap
total_amount = line_amount * quantity.
```

### 4. Update Current Flag
```abap
" Reset all other records
UPDATE ztable
  SET is_current = abap_false
  WHERE is_current = abap_true.

" Set current record
is_current = abap_true.
```

## Behavior Implementation Class Structure

```abap
CLASS lhc_entity DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    " Validations
    METHODS validateField1 FOR VALIDATE ON SAVE
      IMPORTING keys FOR entity~validateField1.

    " Determinations
    METHODS setDefaultValues FOR DETERMINE ON MODIFY
      IMPORTING keys FOR entity~setDefaultValues.

    " Actions
    METHODS setActive FOR MODIFY
      IMPORTING keys FOR ACTION entity~setActive RESULT result.
ENDCLASS.

CLASS lhc_entity IMPLEMENTATION.
  " Method implementations here
ENDCLASS.
```

## Error Message Best Practices

### 1. Use Korean Messages
```abap
text = '필드는 필수입니다.'
text = '중복된 값이 존재합니다.'
text = '시스템 코드는 삭제할 수 없습니다.'
```

### 2. Mark Specific Fields
```abap
%element-field_name = if_abap_behv=>mk-on
```

### 3. Use Appropriate Severity
```abap
severity = if_abap_behv_message=>severity-error    " Error (blocks save)
severity = if_abap_behv_message=>severity-warning  " Warning (allows save)
severity = if_abap_behv_message=>severity-information  " Info
```

## Output Format

When generating behavior implementation:
1. Create `.bdef` file for Behavior Definition
2. Create `.clas.locals_imp.abap` for implementation
3. Organize methods by type: Validations, Determinations, Actions
4. Add Korean comments and messages
5. Follow SAP naming conventions

## Example Usage

User: "Add validation to check if CodeGroup is not empty for ZR_EACODE"

Assistant should:
1. Add validation definition to zr_eacode.bdef
2. Implement validateCodeGroup method in zbp_r_eacode.clas.locals_imp.abap
3. Use Korean error messages
4. Mark the CodeGroup field in error

## Important Notes

- Always use `IN LOCAL MODE` for READ/MODIFY ENTITIES
- Report errors to both `failed` and `reported` tables
- Use `%tky` for entity keys in operations
- Use Korean for all user-facing messages
- Follow strict(2) syntax rules
- Handle draft operations for managed scenarios

---

# SAP CDS Generator Skill

This skill helps generate SAP RAP CDS Views following the standard 3-layer architecture pattern.

## When to Use

- User asks to create CDS views for a table
- User requests Interface View (ZI_*), Root View (ZR_*), or Consumption View (ZC_*)
- User wants to follow SAP RAP best practices for CDS views
- User needs to generate value help views

## 3-Layer Architecture

```
Database Table(s) (ZEA_*)
    ↓
Interface View (ZI_*) - Reusable data model, can include:
    - Single table OR joins
    - Associations (standard, text, value help)
    - Calculated fields (CONCAT, CASE, CAST)
    - WHERE clauses for filtering
    - Aggregations (optional)
    ↓
Root View (ZR_*) - Transactional behavior layer
    - References Interface View
    - Adds compositions (parent-child)
    - Business logic orchestration
    ↓
Consumption View (ZC_*) - UI projection
    - UI-specific fields
    - Redirected associations
```

## Interface View Types (@VDM.viewType)

### Type 1: BASIC Interface View
**Purpose**: Foundation views with minimal transformation

**When to use:**
- Simple table exposure with basic associations
- Foundation for other views
- Direct field mapping with text retrieval

**Example:**
```cds
@VDM.viewType:#BASIC
@EndUserText.label: '스포츠 - Basic'
define view entity ZI_SPORT
  as select from zsport
  association [1..1] to ZI_CategoryType as _CategoryType
    on $projection.CategoryType = _CategoryType.CategoryTypeCode
{
  @ObjectModel.text.element: ['SportName']
  key sport_id as SportID,

  @Semantics.text: true
  sport_name as SportName,

  category_type as CategoryType,

  // Access association field
  _CategoryType.CategoryTypeText as CategoryTypeText,

  // Expose association
  _CategoryType
}
```

### Type 2: COMPOSITE Interface View
**Purpose**: Complex business logic and data composition

**When to use:**
- Join multiple tables
- Include calculated fields
- Complex associations
- WHERE clause filtering
- Business-centric data model

**Example 1: Multiple Associations + Calculated Fields**
```cds
@VDM.viewType:#COMPOSITE
@EndUserText.label: '선수 정보 - Composite'
define view entity ZI_PLAYER
  as select from zplayer as Player
  association [1..1] to ZI_SPORT as _Sport
    on $projection.SportID = _Sport.SportID
  association [0..1] to ZI_TEAM as _Team
    on $projection.TeamID = _Team.TeamID
{
  key Player.player_id as PlayerID,

  Player.first_name as FirstName,
  Player.last_name as LastName,

  // Calculated field - CONCAT
  @Semantics.text: true
  @Semantics.name.fullName: true
  concat(Player.last_name, Player.first_name) as PlayerName,

  @ObjectModel.text.element: ['TeamName']
  Player.team_id as TeamID,

  // Access nested association
  _Team.TeamName as TeamName,
  _Team.TeamPictureAttachment as TeamPictureAttachment,

  // CASE expression
  @Semantics.imageUrl: true
  case picture_url
    when '' then cast('❌' as abap.char(1024))
    else cast(picture_url as abap.char(1024))
  end as PictureIcon,

  // Associations
  _Sport,
  _Team
}
```

**Example 2: Text Retrieval with Session Language**
```cds
@VDM.viewType:#COMPOSITE
@EndUserText.label: '부서 정보'
define view entity ZI_EA_COMM_DEPT
  as select from zea_dept
  association [1..1] to ZI_DEPT_TEXT as _DeptText
    on  $projection.DeptId = _DeptText.DeptId
    and _DeptText.Language = $session.system_language
{
  key dept_id as DeptId,

  @Semantics.text: true
  _DeptText.DeptName as DeptName,

  // CAST for type conversion
  cast('MGMT' as abap.char(10)) as DeptType,

  // CASE expression for text mapping
  case is_use
    when 'Y' then '사용'
    when 'N' then '미사용'
    else ''
  end as UseText,

  _DeptText
}
```

**Example 3: Child View with WHERE Clause**
```cds
@VDM.viewType:#COMPOSITE
@EndUserText.label: '홈팀 선수'
define view entity ZI_PLAYER_HOME
  as select from zplayer_home as HomePlayer
  association to parent ZR_MATCH as _Match
    on $projection.MatchID = _Match.MatchID
  association [0..1] to ZI_PLAYER as _Player
    on $projection.PlayerID = _Player.PlayerID
{
  key match_id as MatchID,
  key player_id as PlayerID,

  _Match.HomeTeamID as HomeTeamID,
  _Player.TeamPictureAttachment as HomeTeamAttachment,

  _Match,
  _Player
}
where
  _Match.HomeTeamID = _Player.TeamID  // Filter logic
```

**Example 4: Inner Join**
```cds
@VDM.viewType:#COMPOSITE
define view entity ZI_FLIGHT_WITH_CARRIER
  as select from zdemo_carr as Carrier
  inner join zdemo_flsch as Flight
    on Carrier.carrid = Flight.carrid
{
  key Carrier.carrid as CarrierId,
  Carrier.carrname as CarrierName,
  Flight.cityfrom as CityFrom,
  Flight.cityto as CityTo
}
```

**Example 5: Aggregation**
```cds
@VDM.viewType:#COMPOSITE
define view entity ZI_FLIGHT_STATS
  as select from zdemo_fli
{
  key carrid as CarrierId,
  currency as Currency,

  @Semantics.amount.currencyCode: 'Currency'
  sum(paymentsum) as TotalPayment,

  avg(seatsocc as abap.dec(15,2)) as AvgSeatsOccupied,

  min(seatsocc) as MinSeatsOccupied,
  max(seatsocc) as MaxSeatsOccupied,

  count(*) as FlightCount
}
group by
  carrid,
  currency
```

### Type 3: CONSUMPTION Interface View
**Purpose**: Value Help views optimized for search

**When to use:**
- Value Help definitions
- Union for fallback data
- Search-optimized views

**Example: Union with Domain Values**
```cds
@VDM.viewType:#CONSUMPTION
@EndUserText.label: '부서 유형 - Value Help'
define view entity ZI_DEPT_TYPE_VH
  as select from DDCDS_CUSTOMER_DOMAIN_VALUE_T(p_domain_name: 'ZE_DEPT_TYPE')
{
  key domain_name as DomainName,
  key value_position as ValuePosition,
  value_low as DeptType,
  text as DeptTypeName
}
where domain_name = 'ZE_DEPT_TYPE'
  and language = $session.system_language

// Union for fallback if domain doesn't exist
union select from DD07T as DomainText
{
  key 'ZE_DEPT_TYPE' as DomainName,
  key as_integer(DomainText.valpos) as ValuePosition,
  DomainText.domvalue_l as DeptType,
  DomainText.ddtext as DeptTypeName
}
where DomainText.domname = 'ZE_DEPT_TYPE'
  and DomainText.ddlanguage = $session.system_language

// Hardcoded fallback values
union select from dd02l as Dummy
{
  key 'ZE_DEPT_TYPE' as DomainName,
  key cast(1 as abap.int4) as ValuePosition,
  cast('MGMT' as abap.char(10)) as DeptType,
  cast('관리부서' as abap.char(40)) as DeptTypeName
}
where Dummy.tabname = 'DD02L'
```

## Generation Steps

### Step 1: Analyze Requirements
1. Identify data source(s): Single table or multiple?
2. Determine view type: BASIC, COMPOSITE, or CONSUMPTION?
3. Check for:
   - Foreign keys → Associations needed
   - Text tables → Text retrieval needed
   - Value helps → Value help views needed
   - Calculations → Expressions needed

### Step 2: Generate Interface View (ZI_*)

#### Pattern A: BASIC Interface View (Simple)
```cds
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '공통코드 - Basic'
@VDM.viewType:#BASIC
@ObjectModel.usageType:{
  serviceQuality: #X,
  sizeCategory: #S,
  dataClass: #MIXED
}

define view entity ZI_EACODE
  as select from zea_code
  association [0..1] to ZI_EACODE as _ParentCode
    on $projection.ParentCode = _ParentCode.CodeValue
{
  @ObjectModel.text.element: ['CodeNameKo']
  key code_group as CodeGroup,
  key code_value as CodeValue,

  @Semantics.text: true
  code_name_ko as CodeNameKo,
  code_name_en as CodeNameEn,

  parent_code as ParentCode,
  sort_order as SortOrder,
  is_active as IsActive,

  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,

  // Expose association
  _ParentCode
}
```

#### Pattern B: COMPOSITE Interface View (Complex)
```cds
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '매치 정보 - Composite'
@VDM.viewType:#COMPOSITE
@ObjectModel.usageType:{
  serviceQuality: #X,
  sizeCategory: #S,
  dataClass: #MIXED
}

define view entity ZI_MATCH
  as select from zmatch
  association [1..1] to ZI_TEAM as _HomeTeam
    on $projection.HomeTeamID = _HomeTeam.TeamID
  association [1..1] to ZI_TEAM as _AwayTeam
    on $projection.AwayTeamID = _AwayTeam.TeamID
  association [1..1] to ZI_TOURNAMENT as _Tournament
    on $projection.TournamentID = _Tournament.TournamentID
{
  key match_id as MatchID,

  @ObjectModel.text.element: ['TournamentName']
  tournament_id as TournamentID,
  _Tournament.TournamentName as TournamentName,

  @ObjectModel.text.element: ['HomeTeamName']
  home_team_id as HomeTeamID,
  @Semantics.text: true
  _HomeTeam.TeamName as HomeTeamName,

  @ObjectModel.text.element: ['AwayTeamName']
  away_team_id as AwayTeamID,
  @Semantics.text: true
  _AwayTeam.TeamName as AwayTeamName,

  match_date as MatchDate,

  // Calculated field
  concat(concat(_HomeTeam.TeamName, ' vs '), _AwayTeam.TeamName) as MatchTitle,

  // CASE expression
  case status
    when 'S' then '예정'
    when 'P' then '진행중'
    when 'F' then '종료'
    else ''
  end as StatusText,

  // Associations
  _Tournament,
  _HomeTeam,
  _AwayTeam
}
```

**Key Rules for Interface Views:**
- ✅ CAN have associations
- ✅ CAN have calculated fields (CONCAT, CASE, CAST)
- ✅ CAN join multiple tables
- ✅ CAN have WHERE clauses
- ✅ CAN aggregate data (SUM, AVG, etc.)
- ✅ CAN access nested associations
- ❌ CANNOT have compositions (use Root View)
- ❌ CANNOT have draft (use Root View)

### Step 3: Generate Root View (ZR_*)
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '[한글 엔티티 설명]'
define root view entity ZR_[ENTITY_NAME]
  as select from ZI_[ENTITY_NAME]

  // Associations
  association [0..1] to ZI_PARENT as _Parent
    on $projection.ParentId = _Parent.Id
{
  key field1,
  key field2,
      field3,
      field4,

      // Administrative fields
      created_by,
      created_at,
      last_changed_by,
      last_changed_at,

      // Associations
      _Parent
}
```

**Rules:**
- Reference Interface View (not table directly)
- Define all Associations here
- Define all Compositions here (for parent-child)
- Add value help definitions
- Keep Korean labels

### Step 4: Generate Consumption View (ZC_*)
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '[한글 UI 설명]'
@Metadata.allowExtensions: true

@Search.searchable: true
define view entity ZC_[ENTITY_NAME]
  as projection on ZR_[ENTITY_NAME]
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
  key field1,

  key field2,
      field3,
      field4,

      // Administrative fields (read-only in UI)
      created_by,
      created_at,
      last_changed_by,
      last_changed_at,

      // Redirected associations
      _Parent : redirected to ZC_PARENT
}
```

**Rules:**
- Use `as projection on ZR_*`
- Add @Search annotations for searchable fields
- Use `redirected to` for all associations
- Add @Metadata.allowExtensions for UI annotations
- Keep Korean labels

### Step 5: Generate Value Help View (if needed)
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '[한글] Value Help'

@Search.searchable: true
define view entity ZI_[ENTITY_NAME]_VH
  as select from ZI_[ENTITY_NAME]
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
  key field1,

      @Search.defaultSearchElement: true
      field2,

      field3
}
```

## Naming Conventions

- **Interface View**: `ZI_[ENTITY_NAME]` (e.g., `ZI_EACODE`, `ZI_SETTING`)
- **Root View**: `ZR_[ENTITY_NAME]` (e.g., `ZR_EACODE`, `ZR_SETTING`)
- **Consumption View**: `ZC_[ENTITY_NAME]` (e.g., `ZC_EACODE`, `ZC_SETTING`)
- **Value Help View**: `ZI_[ENTITY_NAME]_VH` (e.g., `ZI_EACODE_VH`)

## Common Annotations

### Semantic Annotations
```cds
@Semantics.user.createdBy: true
@Semantics.systemDateTime.createdAt: true
@Semantics.user.lastChangedBy: true
@Semantics.systemDateTime.lastChangedAt: true
@Semantics.amount.currencyCode: 'Currency'
@Semantics.quantity.unitOfMeasure: 'Unit'
```

### Search Annotations
```cds
@Search.searchable: true
@Search.defaultSearchElement: true
@Search.fuzzinessThreshold: 0.8
@Search.ranking: #HIGH
```

### Value Help Annotations (in Root View)
```cds
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZI_PARENT_VH',
      element: 'Id'
    },
    additionalBinding: [
      { localElement: 'Name', element: 'Name' }
    ]
  }
]
```

## Output Format

When generating CDS views, create separate files:
1. `zi_[entity_name].ddls` - Interface View
2. `zr_[entity_name].ddls` - Root View
3. `zc_[entity_name].ddls` - Consumption View
4. `zi_[entity_name]_vh.ddls` - Value Help View (if needed)

Use Write tool to create each file with proper ABAP CDS syntax.

## Example Usage

User: "Create CDS views for ZEA_CODE table"

Assistant should:
1. Read ZEA_CODE table structure
2. Generate ZI_EACODE (Interface View)
3. Generate ZR_EACODE (Root View with associations)
4. Generate ZC_EACODE (Consumption View with search)
5. Generate ZI_EACODE_VH (Value Help if needed)

## Important Notes

- Always use Korean in @EndUserText.label
- Never reference tables directly in Root/Consumption views
- All associations defined in Root View only
- Use "redirected to" in Consumption View
- Add @Metadata.allowExtensions to Consumption View for UI
- Follow the exact 3-layer pattern: Table → Interface → Root → Consumption

---

# SAP EML Operations Skill

This skill helps you use ABAP Entity Manipulation Language (EML) to interact with RAP Business Objects.

## When to Use

- User asks to read or modify RAP BO instances
- Implementing Validation, Determination, or Action methods
- User mentions "EML", "MODIFY ENTITIES", "READ ENTITIES"
- Working with the RAP transactional buffer
- Need to perform CRUD operations within behavior pool

## EML Overview

**EML (Entity Manipulation Language)** is a subset of ABAP for accessing RAP Business Object data in the transactional buffer.

### Key Concepts

- **Transactional Buffer**: Storage for RAP BO data during an SAP LUW
- **%cid**: Content ID for CREATE operations (temporary ID)
- **%tky**: Transactional Key for UPDATE/DELETE operations
- **IN LOCAL MODE**: Bypass validations and authorization checks
- **MAPPED**: Contains keys of created instances
- **FAILED**: Contains keys of failed operations
- **REPORTED**: Contains error messages

## EML Operation Patterns

### 1. CREATE Operations

#### Basic CREATE (Short Form)
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    CREATE FIELDS ( field1 field2 field3 )
    WITH VALUE #(
      ( %cid = 'CID1'
        field1 = 'VALUE1'
        field2 = 'VALUE2'
        field3 = 'VALUE3' )
      ( %cid = 'CID2'
        field1 = 'VALUE_A'
        field2 = 'VALUE_B'
        field3 = 'VALUE_C' )
    )
  MAPPED DATA(ls_mapped)
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported).
```

#### CREATE with AUTO FILL CID
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    CREATE AUTO FILL CID
    FIELDS ( field1 field2 )
    WITH VALUE #(
      ( field1 = 'VALUE1' field2 = 'VALUE2' )
      ( field1 = 'VALUE3' field2 = 'VALUE4' )
    )
  MAPPED DATA(ls_mapped).
```

#### CREATE in Behavior Pool (IN LOCAL MODE)
```abap
METHOD create_child_records.
  " Create child entities
  MODIFY ENTITIES OF zr_parent IN LOCAL MODE
    ENTITY parent
      CREATE BY \_child
      FIELDS ( field1 field2 )
      WITH VALUE #(
        FOR key IN keys (
          %cid_ref = key-%cid_ref
          %tky = key-%tky
          %target = VALUE #(
            ( %cid = |CHILD1_{ sy-index }|
              field1 = 'VALUE1'
              field2 = 'VALUE2' )
          )
        )
      )
    MAPPED DATA(ls_mapped).
ENDMETHOD.
```

### 2. UPDATE Operations

#### UPDATE Specific Fields
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    UPDATE FIELDS ( field1 field2 )
    WITH VALUE #(
      ( %tky = ls_entity-%tky
        field1 = 'NEW_VALUE1'
        field2 = 'NEW_VALUE2' )
    )
  MAPPED DATA(ls_mapped)
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported).
```

#### UPDATE in Behavior Pool
```abap
METHOD setDefaultValues.
  " Read current data
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field1 field2 )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Update with default values
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( field1 field2 )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          field1 = COND #( WHEN ls_entity-field1 IS INITIAL
                          THEN 'DEFAULT'
                          ELSE ls_entity-field1 )
          field2 = abap_true
        )
      ).
ENDMETHOD.
```

#### UPDATE with %control
```abap
" Explicit control which fields to update
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    UPDATE FROM VALUE #(
      ( %tky = ls_entity-%tky
        field1 = 'NEW_VALUE'
        field2 = 'ANOTHER_VALUE'
        %control-field1 = if_abap_behv=>mk-on  " Update this field
        %control-field2 = if_abap_behv=>mk-on  " Update this field
        %control-field3 = if_abap_behv=>mk-off " Do NOT update
      )
    ).
```

### 3. DELETE Operations

#### DELETE by Key
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    DELETE FROM VALUE #(
      ( %tky = ls_entity1-%tky )
      ( %tky = ls_entity2-%tky )
    )
  MAPPED DATA(ls_mapped)
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported).
```

#### DELETE in Behavior Pool
```abap
METHOD delete_records.
  " Read entities to verify before delete
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( is_system )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Delete non-system records only
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      DELETE FROM VALUE #(
        FOR ls_entity IN lt_entities
          WHERE ( is_system = abap_false )
          ( %tky = ls_entity-%tky )
      )
    FAILED failed
    REPORTED reported.

  " Report error for system records
  LOOP AT lt_entities INTO DATA(ls_entity)
    WHERE is_system = abap_true.

    APPEND VALUE #(
      %tky = ls_entity-%tky
    ) TO failed-entity.

    APPEND VALUE #(
      %tky = ls_entity-%tky
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text = '시스템 코드는 삭제할 수 없습니다.'
      )
    ) TO reported-entity.
  ENDLOOP.
ENDMETHOD.
```

### 4. READ Operations

#### READ All Fields
```abap
READ ENTITIES OF zr_entity
  ENTITY entity
    ALL FIELDS
    WITH VALUE #(
      ( %tky = ls_entity-%tky )
    )
  RESULT DATA(lt_result)
  FAILED DATA(ls_failed).
```

#### READ Specific Fields
```abap
READ ENTITIES OF zr_entity
  ENTITY entity
    FIELDS ( field1 field2 field3 )
    WITH VALUE #(
      ( %tky = ls_entity1-%tky )
      ( %tky = ls_entity2-%tky )
    )
  RESULT DATA(lt_result).
```

#### READ in Behavior Pool (IN LOCAL MODE)
```abap
METHOD validateField.
  " Read entities
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field1 field2 )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Validate and report errors
  LOOP AT lt_entities INTO DATA(ls_entity).
    IF ls_entity-field1 IS INITIAL.
      APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '필드는 필수입니다.'
        )
        %element-field1 = if_abap_behv=>mk-on
      ) TO reported-entity.
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

### 5. READ BY ASSOCIATION

#### Read Associated Entities
```abap
READ ENTITIES OF zr_parent
  ENTITY parent
    BY \_child
    ALL FIELDS
    WITH VALUE #(
      ( %tky = ls_parent-%tky )
    )
  RESULT DATA(lt_children).
```

#### Read with Association Filter
```abap
READ ENTITIES OF zr_parent
  ENTITY parent
    BY \_child
    FIELDS ( field1 field2 )
    WITH VALUE #(
      ( %tky = ls_parent-%tky
        %control-field1 = if_abap_behv=>mk-on )
    )
  RESULT DATA(lt_children)
  LINK DATA(lt_links).
```

### 6. EXECUTE Actions

#### Execute Action (No Parameters)
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    EXECUTE setActive
    FROM VALUE #(
      ( %tky = ls_entity-%tky )
    )
  MAPPED DATA(ls_mapped)
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported)
  RESULT DATA(lt_result).
```

#### Execute Action (With Parameters)
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    EXECUTE calculateTotal
    FROM VALUE #(
      ( %tky = ls_entity-%tky
        %param-discount = 10
        %param-tax_rate = 7 )
    )
  RESULT DATA(lt_result).
```

#### Action Implementation in Behavior Pool
```abap
METHOD setActive.
  " Read current data
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Update is_active flag
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( is_active )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          is_active = abap_true
        )
      ).

  " Return updated data
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_result).

  result = VALUE #(
    FOR ls_result IN lt_result (
      %tky = ls_result-%tky
      %param = ls_result
    )
  ).
ENDMETHOD.
```

### 7. COMMIT and ROLLBACK

#### COMMIT ENTITIES (Persist to Database)
```abap
" Perform modifications
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    CREATE FIELDS ( field1 field2 )
    WITH VALUE #( ( %cid = 'CID1' field1 = 'VALUE1' field2 = 'VALUE2' ) ).

" Commit to database
COMMIT ENTITIES
  RESPONSE OF zr_entity
  FAILED DATA(ls_commit_failed)
  REPORTED DATA(ls_commit_reported).

IF ls_commit_failed IS INITIAL.
  " Success
  MESSAGE 'Data saved successfully' TYPE 'S'.
ELSE.
  " Handle commit failure
  MESSAGE 'Save failed' TYPE 'E'.
ENDIF.
```

#### ROLLBACK ENTITIES
```abap
" In case of error, rollback transaction
ROLLBACK ENTITIES.
```

## Combining Multiple Operations

### Multiple Operations in One Request
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    " Create new records
    CREATE FIELDS ( field1 field2 )
    WITH VALUE #(
      ( %cid = 'CID1' field1 = 'NEW1' field2 = 'VALUE1' )
    )
    " Update existing records
    UPDATE FIELDS ( field2 )
    WITH VALUE #(
      ( %tky = ls_existing-%tky field2 = 'UPDATED' )
    )
    " Delete records
    DELETE FROM VALUE #(
      ( %tky = ls_todelete-%tky )
    )
  MAPPED DATA(ls_mapped)
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported).
```

## Deep Create (Parent + Child)

```abap
MODIFY ENTITIES OF zr_parent
  ENTITY parent
    CREATE FIELDS ( parent_field1 parent_field2 )
    WITH VALUE #(
      ( %cid = 'PARENT1'
        parent_field1 = 'VALUE1'
        parent_field2 = 'VALUE2' )
    )
    " Create child entities via composition
    CREATE BY \_child
    FIELDS ( child_field1 child_field2 )
    WITH VALUE #(
      ( %cid_ref = 'PARENT1'
        %target = VALUE #(
          ( %cid = 'CHILD1'
            child_field1 = 'CHILD_VALUE1'
            child_field2 = 'CHILD_VALUE2' )
          ( %cid = 'CHILD2'
            child_field1 = 'CHILD_VALUE3'
            child_field2 = 'CHILD_VALUE4' )
        )
      )
    )
  MAPPED DATA(ls_mapped).
```

## IN LOCAL MODE Addition

**When to use IN LOCAL MODE:**
- Inside Behavior Pool methods
- Skip authorization checks
- Skip feature control
- Skip validations (except current method)

```abap
" Without IN LOCAL MODE (normal mode)
" - Authorization checks executed
" - Feature control applied
" - All validations triggered
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    CREATE FIELDS ( field1 )
    WITH VALUE #( ( %cid = 'CID1' field1 = 'VALUE' ) ).

" With IN LOCAL MODE
" - NO authorization checks
" - NO feature control
" - NO validations
MODIFY ENTITIES OF zr_entity IN LOCAL MODE
  ENTITY entity
    CREATE FIELDS ( field1 )
    WITH VALUE #( ( %cid = 'CID1' field1 = 'VALUE' ) ).
```

## Error Handling Patterns

### Check FAILED Table
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    UPDATE FIELDS ( field1 )
    WITH VALUE #( ( %tky = ls_entity-%tky field1 = 'VALUE' ) )
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported).

IF ls_failed-entity IS NOT INITIAL.
  " Operation failed
  LOOP AT ls_reported-entity INTO DATA(ls_error).
    " Handle error message
    DATA(lv_message) = ls_error-%msg->if_message~get_text( ).
  ENDLOOP.
ENDIF.
```

### Report Custom Errors
```abap
" Add to failed table
APPEND VALUE #(
  %tky = ls_entity-%tky
  %fail-cause = if_abap_behv=>cause-unauthorized
) TO failed-entity.

" Add to reported table
APPEND VALUE #(
  %tky = ls_entity-%tky
  %msg = new_message_with_text(
    severity = if_abap_behv_message=>severity-error
    text = '권한이 없습니다.'
  )
  %element-field_name = if_abap_behv=>mk-on
) TO reported-entity.
```

## BDEF Derived Types

### Declare Variables with BDEF Types
```abap
" Type for CREATE
DATA lt_create TYPE TABLE FOR CREATE zr_entity.

" Type for UPDATE
DATA lt_update TYPE TABLE FOR UPDATE zr_entity.

" Type for DELETE
DATA lt_delete TYPE TABLE FOR DELETE zr_entity.

" Type for READ result
DATA lt_result TYPE TABLE FOR READ RESULT zr_entity.

" Type for action parameters
DATA lt_action_param TYPE TABLE FOR ACTION IMPORT zr_entity~actionName.
```

## Common EML Patterns in Behavior Pool

### Pattern 1: Read → Validate → Report
```abap
METHOD validateField.
  " 1. Read
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field_to_validate )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " 2. Validate
  LOOP AT lt_entities INTO DATA(ls_entity)
    WHERE field_to_validate IS INITIAL.

    " 3. Report Error
    APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
    APPEND VALUE #(
      %tky = ls_entity-%tky
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text = '필드는 필수입니다.'
      )
      %element-field_to_validate = if_abap_behv=>mk-on
    ) TO reported-entity.
  ENDLOOP.
ENDMETHOD.
```

### Pattern 2: Read → Calculate → Update
```abap
METHOD calculateTotal.
  " 1. Read
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( quantity price )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " 2. Calculate & Update
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( total )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          total = ls_entity-quantity * ls_entity-price
        )
      ).
ENDMETHOD.
```

### Pattern 3: Read → Check → Modify → Report
```abap
METHOD setActive.
  " 1. Read
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " 2. Check permissions
  LOOP AT lt_entities INTO DATA(ls_entity).
    IF ls_entity-is_system = abap_true.
      " 4. Report Error
      APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '시스템 코드는 수정할 수 없습니다.'
        )
      ) TO reported-entity.
      DELETE lt_entities WHERE %tky = ls_entity-%tky.
    ENDIF.
  ENDLOOP.

  " 3. Modify allowed entities
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( is_active )
      WITH VALUE #(
        FOR ls_ent IN lt_entities (
          %tky = ls_ent-%tky
          is_active = abap_true
        )
      ).
ENDMETHOD.
```

## Important Notes

- **Always use IN LOCAL MODE inside Behavior Pool methods**
- **Use %cid for CREATE operations**
- **Use %tky for UPDATE/DELETE operations**
- **Check FAILED table after operations**
- **Report errors to REPORTED table**
- **Mark specific fields with %element-[field] = if_abap_behv=>mk-on**
- **Use CORRESPONDING #( keys ) when keys are passed as parameters**
- **COMMIT ENTITIES only in external API calls, not inside Behavior Pool**
- **ROLLBACK ENTITIES to cancel transaction**

## When NOT to Use EML

- Don't use EML for direct database access (use SELECT instead)
- Don't use COMMIT ENTITIES inside Behavior Pool (framework handles it)
- Don't mix EML with database modifications in same LUW

## Reference

Based on: `abap-cheat-sheets/08_EML_ABAP_for_RAP.md`

---

# SAP Fiori Annotations Reference Skill

This skill provides comprehensive UI annotation patterns for SAP Fiori Elements.

## When to Use

- User wants advanced UI features beyond basic labels
- User asks about charts, criticality, or visual indicators
- Need complex value helps or navigation
- Implementing KPI tiles or analytical features
- User mentions Fiori Elements features

## 1. List Report Annotations

### Selection Variant (Pre-filter)
```cds
@UI.selectionVariant: [
  {
    qualifier: 'ActiveOnly',
    text: '활성 항목만',
    filter: 'IsActive eq true'
  },
  {
    qualifier: 'ThisMonth',
    text: '이번 달',
    filter: 'CreatedAt ge 2024-01-01'
  }
]
```

### Presentation Variant (Sorting & Visualization)
```cds
@UI.presentationVariant: [
  {
    sortOrder: [
      {
        by: 'Priority',
        direction: #DESC
      },
      {
        by: 'CreatedAt',
        direction: #DESC
      }
    ],
    visualizations: [
      {
        type: #AS_LINEITEM
      },
      {
        type: #AS_CHART,
        qualifier: 'StatusChart'
      }
    ],
    requestAtLeast: [ 'Status', 'Priority' ],
    maxItems: 50
  }
]
```

### Line Item with Actions
```cds
@UI.lineItem: [
  {
    position: 10,
    importance: #HIGH,
    label: '상태'
  },
  {
    type: #FOR_ACTION,
    dataAction: 'approve',
    label: '승인',
    position: 100
  },
  {
    type: #FOR_ACTION,
    dataAction: 'reject',
    label: '거부',
    position: 110,
    criticality: 'Criticality',
    criticalityRepresentation: #WITH_ICON
  }
]
Status;
```

## 2. Criticality (Status Colors)

### Field-Level Criticality
```cds
// Criticality values:
// 0 = Grey (Neutral)
// 1 = Red (Negative)
// 2 = Yellow (Critical)
// 3 = Green (Positive)
// 5 = Blue (Information)

@UI.lineItem: [
  {
    position: 20,
    criticality: 'Criticality',
    criticalityRepresentation: #WITH_ICON
  }
]
Status;

// Criticality field (virtual or calculated)
@UI.hidden: true
Criticality : Integer;
```

### Calculation-Based Criticality
```cds
@UI.lineItem: [
  {
    position: 30,
    criticality: 'StockCriticality',
    criticalityRepresentation: #WITH_ICON
  }
]
StockLevel;

// In CDS View
case
  when StockLevel < 10 then 1  // Red
  when StockLevel < 50 then 2  // Yellow
  else 3                        // Green
end as StockCriticality
```

### Data Point with Criticality
```cds
@UI.dataPoint: {
  title: '재고 수준',
  criticality: 'StockCriticality',
  criticalityCalculation: {
    improvementDirection: #MAXIMIZE,
    deviationRangeLowValue: 10,
    toleranceRangeLowValue: 50
  }
}
StockLevel;
```

## 3. Charts

### Basic Chart Definition
```cds
@UI.chart: [
  {
    qualifier: 'StatusChart',
    title: '상태별 분포',
    chartType: #DONUT,
    dimensions: [ 'Status' ],
    measures: [ 'Count' ],
    measureAttributes: [
      {
        measure: 'Count',
        role: #AXIS_1
      }
    ]
  }
]
```

### Chart Types
```cds
// Donut Chart
@UI.chart: [{
  chartType: #DONUT,
  dimensions: [ 'Category' ],
  measures: [ 'Amount' ]
}]

// Bar Chart
@UI.chart: [{
  chartType: #BAR,
  dimensions: [ 'Month' ],
  measures: [ 'Revenue', 'Cost' ]
}]

// Line Chart
@UI.chart: [{
  chartType: #LINE,
  dimensions: [ 'Date' ],
  measures: [ 'Sales' ]
}]

// Column Chart
@UI.chart: [{
  chartType: #COLUMN,
  dimensions: [ 'Product' ],
  measures: [ 'Quantity' ]
}]

// Bubble Chart
@UI.chart: [{
  chartType: #BUBBLE,
  dimensions: [ 'Region' ],
  measures: [ 'Revenue', 'Profit', 'Employees' ]
}]
```

## 4. Value Help (Advanced)

### Text Arrangement
```cds
@UI.textArrangement: #TEXT_FIRST  // "Code Name (CODE)"
@UI.textArrangement: #TEXT_LAST   // "Code (CODE) Name"
@UI.textArrangement: #TEXT_ONLY   // "Code Name"
@UI.textArrangement: #TEXT_SEPARATE  // Separate columns
@ObjectModel.text.element: ['CodeName']
CodeValue;
```

### Value Help with Additional Binding
```cds
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZI_CUSTOMER_VH',
      element: 'CustomerId'
    },
    additionalBinding: [
      {
        localElement: 'CustomerName',
        element: 'Name',
        usage: #RESULT
      },
      {
        localElement: 'Country',
        element: 'Country',
        usage: #FILTER_AND_RESULT
      }
    ],
    label: '고객 선택'
  }
]
CustomerId;
```

### Dependent Value Helps
```cds
// Parent field
@Consumption.valueHelpDefinition: [{
  entity: { name: 'ZI_COUNTRY_VH', element: 'Country' }
}]
Country;

// Child field (depends on Country)
@Consumption.valueHelpDefinition: [
  {
    entity: { name: 'ZI_CITY_VH', element: 'City' },
    additionalBinding: [
      {
        localElement: 'Country',
        element: 'Country',
        usage: #FILTER
      }
    ]
  }
]
City;
```

## 5. Object Page Structure

### Facets with Collections
```cds
@UI.facet: [
  // Header facet (above content)
  {
    id: 'HeaderInfo',
    purpose: #HEADER,
    type: #DATAPOINT_REFERENCE,
    targetQualifier: 'Priority',
    position: 10
  },

  // Collection facet (grouping)
  {
    id: 'BasicInfoCollection',
    purpose: #STANDARD,
    type: #COLLECTION,
    label: '기본 정보',
    position: 10
  },

  // Identification inside collection
  {
    id: 'BasicInfo',
    parentId: 'BasicInfoCollection',
    purpose: #STANDARD,
    type: #IDENTIFICATION_REFERENCE,
    position: 10
  },

  // Field group inside collection
  {
    id: 'AdditionalInfo',
    parentId: 'BasicInfoCollection',
    purpose: #STANDARD,
    type: #FIELDGROUP_REFERENCE,
    targetQualifier: 'Additional',
    label: '추가 정보',
    position: 20
  },

  // Child items (composition/association)
  {
    id: 'Items',
    purpose: #STANDARD,
    type: #LINEITEM_REFERENCE,
    label: '항목',
    targetElement: '_Items',
    position: 20
  },

  // Contact facet
  {
    id: 'Contact',
    purpose: #STANDARD,
    type: #CONTACT_REFERENCE,
    targetElement: '_Contact',
    position: 30
  }
]
```

### Header Facets (KPIs)
```cds
// Header data point
@UI.facet: [{
  id: 'HeaderAmount',
  purpose: #HEADER,
  type: #DATAPOINT_REFERENCE,
  targetQualifier: 'Amount',
  position: 10
}]

// Data point definition
@UI.dataPoint: {
  qualifier: 'Amount',
  title: '총액',
  criticality: 'AmountCriticality',
  criticalityRepresentation: #WITH_ICON,
  visualization: #NUMBER
}
TotalAmount;
```

### Micro Chart in Header
```cds
@UI.facet: [{
  id: 'HeaderChart',
  purpose: #HEADER,
  type: #CHART_REFERENCE,
  targetQualifier: 'TrendChart',
  position: 20
}]

@UI.chart: [{
  qualifier: 'TrendChart',
  title: '추세',
  chartType: #LINE,
  dimensions: [ 'Month' ],
  measures: [ 'Amount' ]
}]
```

## 6. Navigation

### External Navigation
```cds
@UI.lineItem: [
  {
    position: 90,
    type: #FOR_INTENT_BASED_NAVIGATION,
    semanticObjectAction: 'manage',
    label: '상세보기'
  }
]
@Consumption.semanticObject: 'Customer'
CustomerId;
```

### Internal Navigation
```cds
// Association-based navigation
association [1..1] to ZC_CUSTOMER as _Customer
  on $projection.CustomerId = _Customer.CustomerId;

@UI.lineItem: [{
  position: 15,
  type: #WITH_INTENT_BASED_NAVIGATION,
  label: '고객'
}]
@Consumption.semanticObject: 'Customer'
CustomerId;
```

## 7. Field Properties

### Hidden Fields
```cds
@UI.hidden: true
TechnicalField;
```

### Read-Only Fields
```cds
@UI.readonly: true
CalculatedField;
```

### Multi-Line Text
```cds
@UI.multiLineText: true
Description;
```

### Field Grouping
```cds
@UI.fieldGroup: [
  {
    qualifier: 'Pricing',
    position: 10,
    label: '단가'
  }
]
Price;

@UI.fieldGroup: [
  {
    qualifier: 'Pricing',
    position: 20,
    label: '수량'
  }
]
Quantity;

@UI.fieldGroup: [
  {
    qualifier: 'Pricing',
    position: 30,
    label: '합계'
  }
]
Total;
```

## 8. Contact Information
```cds
@UI.facet: [{
  id: 'ContactInfo',
  purpose: #STANDARD,
  type: #CONTACT_REFERENCE,
  targetElement: '_Contact',
  label: '연락처'
}]

// Contact annotation in associated entity
@Communication.contact: {
  fn: 'Name',
  tel: [
    {
      type: #WORK,
      uri: 'PhoneNumber'
    }
  ],
  email: [
    {
      type: #WORK,
      address: 'Email'
    }
  ],
  adr: [
    {
      type: #WORK,
      street: 'Street',
      locality: 'City',
      code: 'PostalCode',
      country: 'Country'
    }
  ]
}
annotate entity ZC_CONTACT with { }
```

## 9. Semantic Object Mapping

```cds
@Consumption.semanticObject: 'SalesOrder'
annotate entity ZC_ORDER with {
  @ObjectModel.semanticKey: [ 'OrderId' ]
  OrderId;

  @Consumption.semanticObjectMapping: [
    {
      localElement: 'CustomerId',
      element: 'BusinessPartner'
    }
  ]
  CustomerId;
}
```

## 10. Quick View

```cds
@UI.lineItem: [{
  position: 20,
  type: #AS_FIELDGROUP,
  qualifier: 'QuickView'
}]
CustomerId;

@UI.fieldGroup: [
  {
    qualifier: 'QuickView',
    label: '고객 정보',
    type: #AS_CONTACT,
    value: '_Customer'
  }
]
annotate view ZC_ORDER with { }
```

## 11. Rating & Progress

### Rating Indicator
```cds
@UI.dataPoint: {
  title: '평점',
  visualization: #RATING,
  targetValue: 5
}
Rating;
```

### Progress Indicator
```cds
@UI.dataPoint: {
  title: '진행률',
  visualization: #PROGRESS,
  targetValue: 100
}
CompletionPercentage;
```

## 12. Placeholder Text

```cds
@UI.placeholder: '값을 입력하세요'
InputField;
```

## 13. Importance Levels

```cds
importance: #HIGH    " Always visible
importance: #MEDIUM  " Visible in standard view
importance: #LOW     " Hidden by default, user can show
```

## 14. Complete Metadata Extension Example

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '주문',
    typeNamePlural: '주문 목록',
    title: {
      type: #STANDARD,
      value: 'OrderId'
    },
    description: {
      type: #STANDARD,
      value: 'CustomerName'
    }
  },
  presentationVariant: [{
    sortOrder: [{
      by: 'OrderDate',
      direction: #DESC
    }],
    visualizations: [{
      type: #AS_LINEITEM
    }]
  }]
}
annotate view ZC_ORDER with
{
  // Selection fields
  @UI.selectionField: [{ position: 10 }]
  @Consumption.valueHelpDefinition: [{ entity: { name: 'ZI_CUSTOMER_VH', element: 'CustomerId' } }]
  CustomerId;

  @UI.selectionField: [{ position: 20 }]
  OrderDate;

  @UI.selectionField: [{ position: 30 }]
  Status;

  // Line items
  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  @UI.identification: [{ position: 10 }]
  OrderId;

  @UI.lineItem: [{
    position: 20,
    importance: #HIGH,
    criticality: 'StatusCriticality',
    criticalityRepresentation: #WITH_ICON
  }]
  @UI.identification: [{ position: 20 }]
  Status;

  @UI.lineItem: [{ position: 30, importance: #MEDIUM }]
  @UI.dataField: [{ position: 30 }]
  TotalAmount;

  // Facets
  @UI.facet: [
    {
      id: 'BasicInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    },
    {
      id: 'Items',
      purpose: #STANDARD,
      type: #LINEITEM_REFERENCE,
      label: '주문 항목',
      targetElement: '_Items',
      position: 20
    }
  ]
}
```

## Important Notes

- Test annotations in Fiori Elements App Preview
- Use criticality for visual feedback
- Provide value helps for better UX
- Group related fields with facets
- Use charts for analytical insights
- Follow consistent naming patterns
- Always provide Korean labels

## Reference

Based on: `abap-platform-fiori-feature-showcase` project

---

# SAP Korean Labels Skill

This skill helps add Korean labels and UI annotations to SAP RAP objects.

## When to Use

- User asks to add Korean labels to CDS views
- User wants to create or update Metadata Extensions
- User needs to improve UI annotations
- User asks to make the Fiori app more user-friendly

## Metadata Extension Structure

### Basic Structure
```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '[엔티티 한글명]',
    typeNamePlural: '[엔티티 한글명 복수형]',
    title: {
      type: #STANDARD,
      value: 'FieldName'
    }
  }
}
annotate view ZC_[ENTITY] with
{
  // Field annotations here
}
```

## UI Annotation Patterns

### 1. Header Info
```cds
@UI.headerInfo: {
  typeName: '공통코드',
  typeNamePlural: '공통코드 목록',
  title: {
    type: #STANDARD,
    value: 'CodeNameKo'
  },
  description: {
    type: #STANDARD,
    value: 'CodeValue'
  }
}
```

### 2. Facets (Sections)
```cds
@UI.facet: [
  {
    id: 'BasicInfo',
    purpose: #STANDARD,
    type: #IDENTIFICATION_REFERENCE,
    label: '기본 정보',
    position: 10
  },
  {
    id: 'AdminInfo',
    purpose: #STANDARD,
    type: #FIELDGROUP_REFERENCE,
    label: '관리 정보',
    targetQualifier: 'AdminInfo',
    position: 20
  }
]
```

### 3. Line Items (List View)
```cds
@UI.lineItem: [
  {
    position: 10,
    importance: #HIGH,
    label: '코드 그룹'
  }
]
@UI.selectionField: [
  {
    position: 10
  }
]
CodeGroup;
```

### 4. Field Groups
```cds
@UI.fieldGroup: [
  {
    qualifier: 'AdminInfo',
    position: 10,
    label: '생성자'
  }
]
CreatedBy;
```

### 5. Identification (Object Page Header)
```cds
@UI.identification: [
  {
    position: 10,
    label: '코드 그룹'
  }
]
CodeGroup;
```

## Field-Level Annotations

### 1. Labels
```cds
@EndUserText.label: '코드 그룹'
@EndUserText.quickInfo: '공통 코드 그룹 식별자'
CodeGroup;
```

### 2. Hidden Fields
```cds
@UI.hidden: true
TechnicalField;
```

### 3. Read-Only Fields
```cds
@UI.readonly: true
CreatedAt;
```

### 4. Mandatory Fields
```cds
@UI.mandatory: true
CodeGroup;
```

### 5. Multi-Line Text
```cds
@UI.multiLineText: true
Description;
```

## Common Korean Labels by Field Type

### Administrative Fields
```
created_by: '생성자'
created_at: '생성일시'
last_changed_by: '최종 변경자'
last_changed_at: '최종 변경일시'
local_last_changed_at: '로컬 최종 변경일시'
```

### Common Business Fields
```
id: 'ID'
uuid: 'UUID'
name: '명칭'
name_ko: '한글명'
name_en: '영문명'
code: '코드'
value: '값'
description: '설명'
is_active: '활성화 여부'
is_system: '시스템 코드'
sort_order: '정렬 순서'
parent_id: '상위 ID'
```

### Accounting Fields
```
fiscal_year: '회계년도'
start_date: '시작일'
end_date: '종료일'
amount: '금액'
currency: '통화'
quantity: '수량'
unit: '단위'
```

### Organization Fields
```
company_code: '회사 코드'
department: '부서'
employee: '직원'
position: '직급'
```

## Complete Metadata Extension Example

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '공통코드',
    typeNamePlural: '공통코드 목록',
    title: {
      type: #STANDARD,
      value: 'CodeNameKo'
    },
    description: {
      type: #STANDARD,
      value: 'CodeValue'
    }
  },
  presentationVariant: [{
    sortOrder: [{
      by: 'CodeGroup',
      direction: #ASC
    }, {
      by: 'SortOrder',
      direction: #ASC
    }],
    visualizations: [{
      type: #AS_LINEITEM
    }]
  }]
}
annotate view ZC_EACODE with
{
  // Selection Fields (Filters)
  @UI.selectionField: [{ position: 10 }]
  @EndUserText.label: '코드 그룹'
  CodeGroup;

  @UI.selectionField: [{ position: 20 }]
  @EndUserText.label: '코드 값'
  CodeValue;

  @UI.selectionField: [{ position: 30 }]
  @EndUserText.label: '활성화'
  IsActive;

  // Line Items (List View)
  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  @UI.identification: [{ position: 10 }]
  @EndUserText.label: '코드 그룹'
  CodeGroup;

  @UI.lineItem: [{ position: 20, importance: #HIGH }]
  @UI.identification: [{ position: 20 }]
  @EndUserText.label: '코드 값'
  CodeValue;

  @UI.lineItem: [{ position: 30, importance: #HIGH }]
  @UI.identification: [{ position: 30 }]
  @EndUserText.label: '코드명(한글)'
  CodeNameKo;

  @UI.lineItem: [{ position: 40, importance: #MEDIUM }]
  @UI.identification: [{ position: 40 }]
  @EndUserText.label: '코드명(영문)'
  CodeNameEn;

  @UI.lineItem: [{ position: 50, importance: #MEDIUM }]
  @UI.identification: [{ position: 50 }]
  @EndUserText.label: '정렬 순서'
  SortOrder;

  @UI.lineItem: [{ position: 60, importance: #MEDIUM }]
  @UI.identification: [{ position: 60 }]
  @EndUserText.label: '활성화'
  IsActive;

  // Field Groups (Object Page Sections)
  @UI.fieldGroup: [{ qualifier: 'AdminInfo', position: 10 }]
  @EndUserText.label: '생성자'
  CreatedBy;

  @UI.fieldGroup: [{ qualifier: 'AdminInfo', position: 20 }]
  @EndUserText.label: '생성일시'
  CreatedAt;

  @UI.fieldGroup: [{ qualifier: 'AdminInfo', position: 30 }]
  @EndUserText.label: '최종 변경자'
  LastChangedBy;

  @UI.fieldGroup: [{ qualifier: 'AdminInfo', position: 40 }]
  @EndUserText.label: '최종 변경일시'
  LastChangedAt;

  // Hidden fields
  @UI.hidden: true
  LocalLastChangedAt;
}
```

## UI Facet Patterns

### Standard Facets
```cds
@UI.facet: [
  // Identification section (default first section)
  {
    id: 'Identification',
    purpose: #STANDARD,
    type: #IDENTIFICATION_REFERENCE,
    label: '기본 정보',
    position: 10
  },

  // Field group section
  {
    id: 'AdditionalInfo',
    purpose: #STANDARD,
    type: #FIELDGROUP_REFERENCE,
    label: '추가 정보',
    targetQualifier: 'AdditionalInfo',
    position: 20
  },

  // Association section (child entities)
  {
    id: 'ChildItems',
    purpose: #STANDARD,
    type: #LINEITEM_REFERENCE,
    label: '하위 항목',
    targetElement: '_ChildItems',
    position: 30
  },

  // Administrative section
  {
    id: 'AdminInfo',
    purpose: #STANDARD,
    type: #FIELDGROUP_REFERENCE,
    label: '관리 정보',
    targetQualifier: 'AdminInfo',
    position: 90
  }
]
```

## Importance Levels

```cds
importance: #HIGH    // Always visible
importance: #MEDIUM  // Visible in standard layout
importance: #LOW     // Hidden by default, user can show
```

## Quick Info (Tooltips)

```cds
@EndUserText.quickInfo: '공통 코드를 그룹화하는 식별자입니다.'
CodeGroup;

@EndUserText.quickInfo: '공통 코드의 고유 값입니다.'
CodeValue;

@EndUserText.quickInfo: '사용자 인터페이스에 표시되는 한글 명칭입니다.'
CodeNameKo;
```

## Output Format

When adding Korean labels:
1. Create `.ddlx` file for Metadata Extension
2. Add @UI.headerInfo for entity display
3. Add @UI.facet for page structure
4. Add field-level annotations (@UI.lineItem, @UI.identification, @UI.fieldGroup)
5. Add @EndUserText.label for all fields
6. Add @EndUserText.quickInfo for important fields
7. Use Korean throughout

## Example Usage

User: "Add Korean labels to ZC_EACODE"

Assistant should:
1. Create zc_eacode.ddlx.asddlxs file
2. Add header info with Korean labels
3. Define facets for sections
4. Add line items for list view
5. Add field groups for object page
6. Label all fields in Korean

## Important Notes

- Use @Metadata.layer: #CORE (or #CUSTOMER for customer extensions)
- Always add Korean labels to user-facing fields
- Hide technical fields with @UI.hidden: true
- Group related fields using field groups
- Set appropriate importance levels
- Add quick info for complex fields
- Follow consistent Korean terminology
- Use @UI.selectionField for filter fields
- Administrative fields should be in separate section

---

# SAP Fiori Metadata Extension Skill

This skill helps create CDS Metadata Extensions for SAP Fiori Elements UI configuration based on official RAP100 workshop patterns.

## When to Use

- User asks to create Metadata Extension
- User wants to define UI annotations
- User needs to configure list report or object page layouts
- User requests to add field labels, header info, or facets
- User wants to enable search or define selection fields

## Metadata Extension Structure

### Basic Template
```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '엔티티명',
    typeNamePlural: '엔티티명 목록',
    title: {
      type: #STANDARD,
      value: 'KeyFieldName'
    }
  },
  presentationVariant: [{
    sortOrder: [{ by: 'FieldName', direction: #DESC }],
    visualizations: [{type: #AS_LINEITEM}]
  }]
}

annotate view ZC_ENTITY with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '일반정보',
      position: 10
    }
  ]

  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }],
    selectionField: [{ position: 10 }]
  }
  @EndUserText.label: '필드명'
  FieldName;
}
```

## UI Annotation Types (Based on RAP100)

### 1. Header Info
Defines the object page header layout

```cds
@UI.headerInfo: {
  typeName: '여행',
  typeNamePlural: '여행 목록',
  title: {
    type: #STANDARD,
    value: 'TravelID'
  },
  description: {
    type: #STANDARD,
    value: 'Description'
  },
  // Image URL for header
  imageUrl: 'Attachment'
}
```

### 2. Line Item (List Report Table)
Defines columns in the list report table

```cds
@UI.lineItem: [
  {
    position: 10,
    importance: #HIGH,      // #HIGH, #MEDIUM, #LOW
    label: 'Travel ID'
  },
  {
    position: 20,
    criticality: 'OverallStatusCriticality'  // Dynamic color
  },
  {
    position: 30,
    type: #FOR_ACTION,
    dataAction: 'copyTravel',
    label: 'Copy Travel'
  }
]
```

**Action Types in Line Item:**
```cds
// Non-factory action
{ type: #FOR_ACTION, dataAction: 'deductDiscount', label: 'Deduct Discount' }

// Factory action (copy)
{ type: #FOR_ACTION, dataAction: 'copyTravel', label: 'Copy Travel' }

// Status change actions
{ type: #FOR_ACTION, dataAction: 'acceptTravel', label: 'Accept Travel' }
{ type: #FOR_ACTION, dataAction: 'rejectTravel', label: 'Reject Travel' }
```

### 3. Identification (Object Page Actions)
Defines fields and actions on the object page header area

```cds
@UI.identification: [
  {
    position: 10,
    label: 'Travel ID'
  },
  {
    position: 20,
    type: #FOR_ACTION,
    dataAction: 'deductDiscount',
    label: 'Deduct Discount'
  }
]
```

### 4. Selection Fields (Filter Bar)
Defines fields in the filter bar on list report

```cds
@UI.selectionField: [{ position: 10 }]
```

### 5. Facets (Object Page Layout)
Defines the layout sections on object page

**Identification Reference (Field Group):**
```cds
@UI.facet: [
  {
    id: 'Travel',
    purpose: #STANDARD,
    type: #IDENTIFICATION_REFERENCE,
    label: '여행 정보',
    position: 10
  }
]
```

**Collection (Grouping Multiple Facets):**
```cds
@UI.facet: [
  {
    id: 'TravelData',
    purpose: #STANDARD,
    type: #COLLECTION,
    label: '여행 정보',
    position: 10
  },
  {
    id: 'GeneralInfo',
    purpose: #STANDARD,
    type: #FIELDGROUP_REFERENCE,
    parentId: 'TravelData',
    label: '일반 정보',
    targetQualifier: 'GeneralInfo',
    position: 10
  }
]

// Field group definition
@UI.fieldGroup: [
  {
    qualifier: 'GeneralInfo',
    position: 10
  }
]
Field1;
```

**Line Item (Child Entity Table):**
```cds
@UI.facet: [
  {
    id: 'Bookings',
    purpose: #STANDARD,
    type: #LINEITEM_REFERENCE,
    label: '예약 정보',
    position: 20,
    targetElement: '_Booking'
  }
]
```

## Complete Example (Based on RAP100 Exercise 2)

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '여행',
    typeNamePlural: '여행 목록',
    title: {
      type: #STANDARD,
      value: 'TravelID'
    },
    description: {
      type: #STANDARD,
      value: 'Description'
    },
    imageUrl: 'Attachment'
  },
  presentationVariant: [{
    sortOrder: [{
      by: 'TravelID',
      direction: #DESC
    }],
    visualizations: [{type: #AS_LINEITEM}]
  }]
}

annotate view ZC_TRAVELTP_### with
{
  // Facet definition (Object Page Layout)
  @UI.facet: [
    {
      id: 'Travel',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: 'Travel',
      position: 10
    }
  ]

  // Travel ID
  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }],
    selectionField: [{ position: 10 }]
  }
  @EndUserText.label: 'Travel ID'
  TravelID;

  // Agency ID with text arrangement
  @UI: {
    lineItem: [{ position: 20, importance: #HIGH }],
    identification: [{ position: 20 }],
    selectionField: [{ position: 20 }],
    textArrangement: #TEXT_ONLY
  }
  @EndUserText.label: 'Agency'
  AgencyID;

  // Customer ID with text arrangement
  @UI: {
    lineItem: [{ position: 30, importance: #HIGH }],
    identification: [{ position: 30 }],
    selectionField: [{ position: 30 }],
    textArrangement: #TEXT_ONLY
  }
  @EndUserText.label: 'Customer'
  CustomerID;

  // Begin Date
  @UI: {
    lineItem: [{ position: 40, importance: #HIGH }],
    identification: [{ position: 40 }]
  }
  @EndUserText.label: 'Begin Date'
  BeginDate;

  // End Date
  @UI: {
    lineItem: [{ position: 50, importance: #HIGH }],
    identification: [{ position: 50 }]
  }
  @EndUserText.label: 'End Date'
  EndDate;

  // Booking Fee (Object page only)
  @UI.identification: [{ position: 60 }]
  @EndUserText.label: 'Booking Fee'
  BookingFee;

  // Total Price (Object page only)
  @UI.identification: [{ position: 70 }]
  @EndUserText.label: 'Total Price'
  TotalPrice;

  // Description (Object page only)
  @UI.identification: [{ position: 80 }]
  @EndUserText.label: 'Description'
  Description;

  // Overall Status with criticality
  @UI: {
    lineItem: [
      { position: 100, importance: #HIGH },
      { type: #FOR_ACTION, dataAction: 'copyTravel', label: 'Copy Travel' },
      { type: #FOR_ACTION, dataAction: 'acceptTravel', label: 'Accept Travel' },
      { type: #FOR_ACTION, dataAction: 'rejectTravel', label: 'Reject Travel' }
    ],
    identification: [
      { position: 100 },
      { type: #FOR_ACTION, dataAction: 'deductDiscount', label: 'Deduct Discount' },
      { type: #FOR_ACTION, dataAction: 'acceptTravel', label: 'Accept Travel' },
      { type: #FOR_ACTION, dataAction: 'rejectTravel', label: 'Reject Travel' }
    ],
    textArrangement: #TEXT_ONLY
  }
  @EndUserText.label: 'Status'
  OverallStatus;

  // Attachment (Object page only)
  @UI.identification: [{ position: 110 }]
  @EndUserText.label: 'Attachment'
  Attachment;

  // Hide MimeType and FileName
  @UI.hidden: true
  MimeType;

  @UI.hidden: true
  FileName;
}
```

## Field Display Control

### Importance Levels
```cds
importance: #HIGH    // Always visible
importance: #MEDIUM  // Visible on medium screens
importance: #LOW     // Visible only on large screens
```

### Text Arrangement
```cds
textArrangement: #TEXT_ONLY          // Show only text (hide code)
textArrangement: #TEXT_FIRST         // Text (Code)
textArrangement: #TEXT_LAST          // Code (Text)
textArrangement: #TEXT_SEPARATE      // Text in separate column
```

### Hide Fields
```cds
@UI.hidden: true
FieldName;
```

## Criticality (Dynamic Colors)

### In CDS View
```cds
case OverallStatus
  when 'A' then 3  // Green (Positive)
  when 'O' then 2  // Yellow (Critical)
  when 'X' then 1  // Red (Negative)
  else 0           // Gray (Neutral)
end as OverallStatusCriticality
```

### In Metadata Extension
```cds
@UI.lineItem: [{
  position: 10,
  criticality: 'OverallStatusCriticality'
}]
OverallStatus;
```

## Search Annotations

Enable search in Consumption View (not Metadata Extension):
```cds
@Search.searchable: true
define view entity ZC_ENTITY
{
  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: 0.90
  key FieldName;
}
```

## Common Patterns from RAP100

### Pattern 1: ID Field (High Priority, Filter, Search)
```cds
@UI: {
  lineItem: [{ position: 10, importance: #HIGH }],
  identification: [{ position: 10 }],
  selectionField: [{ position: 10 }]
}
@Search.defaultSearchElement: true
@Search.fuzzinessThreshold: 0.90
TravelID;
```

### Pattern 2: Text-Associated Field (Value Help)
```cds
@UI: {
  lineItem: [{ position: 20, importance: #HIGH }],
  identification: [{ position: 20 }],
  selectionField: [{ position: 20 }],
  textArrangement: #TEXT_ONLY
}
@ObjectModel.text.element: ['AgencyName']
@Consumption.valueHelpDefinition: [{
  entity: { name: '/DMO/I_Agency_StdVH', element: 'AgencyID' },
  useForValidation: true
}]
AgencyID;
```

### Pattern 3: Amount Field (Object Page Only)
```cds
@UI.identification: [{ position: 60 }]
@Semantics.amount.currencyCode: 'CurrencyCode'
BookingFee;
```

### Pattern 4: Status with Actions
```cds
@UI: {
  lineItem: [
    { position: 100, importance: #HIGH },
    { type: #FOR_ACTION, dataAction: 'approve', label: 'Approve' },
    { type: #FOR_ACTION, dataAction: 'reject', label: 'Reject' }
  ],
  identification: [
    { position: 100 },
    { type: #FOR_ACTION, dataAction: 'approve', label: 'Approve' }
  ],
  textArrangement: #TEXT_ONLY
}
@ObjectModel.text.element: ['StatusText']
Status;
```

## Best Practices

1. **Position Numbering**: Use increments of 10 (10, 20, 30...) for easy insertion
2. **Korean Labels**: Always use Korean in @EndUserText.label
3. **Text Arrangement**: Use #TEXT_ONLY for cleaner UI when text is available
4. **Importance**: Mark key fields as #HIGH for responsive design
5. **Actions Placement**:
   - List actions → @UI.lineItem
   - Object page actions → @UI.identification
6. **Hide Technical Fields**: Use @UI.hidden: true for MimeType, FileName, etc.
7. **Selection Fields**: Limit to 3-5 most important filter fields

## Output Format

When generating Metadata Extension:
1. Create `.ddlx` file
2. Use @Metadata.layer: #CORE
3. Start with headerInfo and presentationVariant
4. Define facets for object page layout
5. Annotate each field with UI semantics
6. Use Korean labels consistently
7. Follow position numbering (10, 20, 30...)

## Important Notes

- Metadata Extension requires @Metadata.allowExtensions: true in Consumption View
- Use `annotate view` statement, not `extend view`
- Actions must be exposed in Behavior Projection first
- Text arrangement requires @ObjectModel.text.element in CDS view
- Criticality field must be defined in CDS view

## Reference

Based on:
- `abap-platform-rap-workshops/rap1xx/rap100/exercises/ex02` (Enhance UI semantics)
- `abap-platform-rap-workshops/rap1xx/rap100/exercises/ex06` (Actions on UI)

---

# SAP OData Streams (Large Objects) Skill

This skill helps implement OData stream handling for file attachments based on official RAP100 workshop Exercise 2.

## When to Use

- User asks to add file upload/download functionality
- User wants to enable image attachments
- User mentions "OData streams" or "large objects"
- User requests attachment or document management features

## Overview

**OData Streams** allow handling of large binary objects (LOBs) such as:
- Images (PNG, JPEG, GIF)
- PDFs
- Office documents
- Any binary file

## Implementation Steps (Based on RAP100)

### Step 1: Database Table Fields

Add three fields to your table:

```abap
define table ztable {
  key id : abap.char(10);

  // Stream fields
  attachment : /dmo/attachment;    // Binary data (rawstring)
  mime_type  : /dmo/mime_type;     // Content type
  file_name  : /dmo/filename;      // File name

  // other fields...
}
```

**Field Types:**
- **Attachment**: Binary data storage (e.g., `abap.rawstring` or `/dmo/attachment`)
- **MimeType**: Content type indicator (e.g., `abap.char(128)` or `/dmo/mime_type`)
- **FileName**: File name storage (e.g., `abap.char(256)` or `/dmo/filename`)

### Step 2: CDS View Annotations (Interface View)

Annotate the fields with semantic annotations in your Interface View (ZI_*):

```cds
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Travel Interface View'
@VDM.viewType:#BASIC

define view entity ZI_TRAVEL
  as select from ztravel
{
  key travel_id as TravelID,

      description as Description,

      // Stream field annotations
      @Semantics.mimeType: true
      mime_type as MimeType,

      @Semantics.largeObject: {
        mimeType: 'MimeType',          // Field name (case-sensitive!)
        fileName: 'FileName',          // Field name (case-sensitive!)
        acceptableMimeTypes: ['image/png', 'image/jpeg'],
        contentDispositionPreference: #ATTACHMENT
      }
      attachment as Attachment,

      file_name as FileName
}
```

**Important Annotations:**

#### @Semantics.mimeType
```cds
@Semantics.mimeType: true
mime_type as MimeType;
```
Marks the field as a MIME type indicator.

#### @Semantics.largeObject
```cds
@Semantics.largeObject: {
  mimeType: 'MimeType',                               // MUST match field name exactly (case-sensitive!)
  fileName: 'FileName',                               // MUST match field name exactly (case-sensitive!)
  acceptableMimeTypes: ['image/png', 'image/jpeg'],  // Allowed file types
  contentDispositionPreference: #ATTACHMENT          // or #INLINE
}
attachment as Attachment;
```

**Parameters:**
- **mimeType**: Name of the field containing MIME type (⚠️ case-sensitive!)
- **fileName**: Name of the field containing file name (⚠️ case-sensitive!)
- **acceptableMimeTypes**: Array of allowed MIME types
  - `['image/png', 'image/jpeg']` - Images only
  - `['application/pdf']` - PDFs only
  - `['*']` - All types (use with caution!)
- **contentDispositionPreference**:
  - `#ATTACHMENT` - Download and save locally
  - `#INLINE` - Display in browser (for images, PDFs)

### Step 3: Root View (ZR_*)

Simply expose the fields from Interface View:

```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Travel Root View'

define root view entity ZR_TRAVEL
  as select from ZI_TRAVEL
{
  key TravelID,

      Description,

      // Stream fields
      Attachment,
      MimeType,
      FileName
}
```

### Step 4: Consumption View (ZC_*)

Project the fields as-is:

```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Travel Consumption View'
@Metadata.allowExtensions: true

define view entity ZC_TRAVEL
  as projection on ZR_TRAVEL
{
  key TravelID,

      Description,

      // Stream fields
      Attachment,
      MimeType,
      FileName
}
```

### Step 5: Metadata Extension (UI Annotations)

Configure UI display in Metadata Extension:

```cds
@Metadata.layer: #CORE
annotate view ZC_TRAVEL with
{
  // Attachment - Show on object page only
  @UI.identification: [{ position: 110 }]
  @EndUserText.label: '첨부파일'
  Attachment;

  // Hide technical fields
  @UI.hidden: true
  MimeType;

  @UI.hidden: true
  FileName;
}
```

**UI Best Practices:**
- Show **Attachment** field on object page (not list report)
- **Hide** MimeType and FileName (technical fields)
- Use Korean label (e.g., '첨부파일', '이미지')

### Step 6: Header Info (Optional - for Images)

Display uploaded image in object page header:

```cds
@UI.headerInfo: {
  typeName: '여행',
  typeNamePlural: '여행 목록',
  title: {
    type: #STANDARD,
    value: 'TravelID'
  },
  description: {
    type: #STANDARD,
    value: 'Description'
  },
  imageUrl: 'Attachment'  // Show attachment as header image
}
annotate view ZC_TRAVEL with { }
```

## Complete Example (from RAP100)

### Database Table
```abap
@EndUserText.label : 'Travel data'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED

define table zrap100_atrav### {
  key client            : abap.clnt not null;
  key travel_id         : /dmo/travel_id not null;

      agency_id         : /dmo/agency_id;
      customer_id       : /dmo/customer_id;
      description       : /dmo/description;

      // Stream fields
      attachment        : /dmo/attachment;
      mime_type         : /dmo/mime_type;
      file_name         : /dmo/filename;

      // other fields...
}
```

### Interface View
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Travel Interface View'

define view entity ZI_TRAVELTP_###
  as select from zrap100_atrav###
  association [0..1] to /DMO/I_Agency as _Agency
    on $projection.AgencyID = _Agency.AgencyID
{
  key travel_id as TravelID,

      agency_id as AgencyID,
      customer_id as CustomerID,
      description as Description,

      @Semantics.mimeType: true
      mime_type as MimeType,

      @Semantics.largeObject: {
        mimeType: 'MimeType',
        fileName: 'FileName',
        acceptableMimeTypes: ['image/png', 'image/jpeg'],
        contentDispositionPreference: #ATTACHMENT
      }
      attachment as Attachment,

      file_name as FileName,

      // Associations
      _Agency
}
```

### Metadata Extension
```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '여행',
    typeNamePlural: '여행 목록',
    title: {
      type: #STANDARD,
      value: 'TravelID'
    },
    description: {
      type: #STANDARD,
      value: 'Description'
    },
    imageUrl: 'Attachment'
  }
}

annotate view ZC_TRAVELTP_### with
{
  @UI.facet: [
    {
      id: 'Travel',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: 'Travel',
      position: 10
    }
  ]

  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }]
  }
  TravelID;

  @UI.identification: [{ position: 80 }]
  Description;

  @UI.identification: [{ position: 110 }]
  @EndUserText.label: '첨부파일'
  Attachment;

  @UI.hidden: true
  MimeType;

  @UI.hidden: true
  FileName;
}
```

## Supported MIME Types

### Images
```cds
acceptableMimeTypes: ['image/png', 'image/jpeg', 'image/gif', 'image/bmp']
```

### Documents
```cds
acceptableMimeTypes: [
  'application/pdf',
  'application/msword',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  'application/vnd.ms-excel',
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
]
```

### All Types (⚠️ Use with caution)
```cds
acceptableMimeTypes: ['*']
```

## Content Disposition

### #ATTACHMENT (Download)
```cds
contentDispositionPreference: #ATTACHMENT
```
- Browser prompts to download and save file
- Best for: Documents, PDFs, Office files

### #INLINE (Display in Browser)
```cds
contentDispositionPreference: #INLINE
```
- Browser displays file inline (if supported)
- Best for: Images, PDFs, Text files

## Common Issues and Solutions

### Issue 1: Field Name Case Sensitivity
**Problem:** Attachment not working
```cds
@Semantics.largeObject: {
  mimeType: 'mimetype',  // ❌ Wrong case
  fileName: 'filename'   // ❌ Wrong case
}
attachment as Attachment;
```

**Solution:** Match exact field name
```cds
@Semantics.largeObject: {
  mimeType: 'MimeType',  // ✅ Exact match
  fileName: 'FileName'   // ✅ Exact match
}
attachment as Attachment;
```

### Issue 2: Missing MimeType Annotation
**Problem:** Upload not working

**Solution:** Always annotate MimeType field
```cds
@Semantics.mimeType: true
mime_type as MimeType;
```

### Issue 3: File Size Limits
**Problem:** Large files fail to upload

**Solution:** Check database field size
```abap
attachment : /dmo/attachment;  // rawstring with sufficient size
```

## Testing in Fiori Elements

### Upload Test:
1. Navigate to object page
2. Click on Attachment field
3. Select file (PNG, JPEG within acceptableMimeTypes)
4. Upload completes
5. File icon or image preview appears

### Download Test:
1. Click uploaded attachment
2. File downloads or displays (based on contentDispositionPreference)

### Header Image Test (if configured):
1. Upload image
2. Image appears in object page header

## Best Practices

1. **Always hide technical fields** (MimeType, FileName)
2. **Use specific MIME types** instead of '*' for security
3. **Set appropriate contentDispositionPreference**:
   - Images → #INLINE (for preview)
   - Documents → #ATTACHMENT (for download)
4. **Field names are case-sensitive** in @Semantics.largeObject
5. **Show attachment on object page**, not list report
6. **Use Korean labels** for UI fields
7. **Consider database field size** for large files

## No Additional Behavior Code Required

Unlike other RAP features, OData streams **do not require**:
- ❌ Behavior pool implementation
- ❌ Special actions or determinations
- ❌ EML statements

The RAP framework handles upload/download automatically based on CDS annotations.

## Important Notes

- ⚠️ **Field name matching is case-sensitive!**
- ✅ Annotations go in **Interface View** (ZI_*), not Root or Consumption
- ✅ UI configuration goes in **Metadata Extension**
- ✅ Framework handles all upload/download logic automatically
- ✅ No behavior implementation needed
- ⚠️ Database field must be large enough for files
- ⚠️ Consider security: validate MIME types, file sizes

## Reference

Based on:
- `abap-platform-rap-workshops/rap1xx/rap100/exercises/ex02` (Enable OData Streams)
- SAP Help: [Working with Large Objects](https://help.sap.com/docs/BTP/923180ddb98240829d935862025004d6/10a3eb645b83413cbbebe4fc1d879a62.html)

---

# SAP RAP Advanced Features Skill

This skill covers advanced RAP implementation patterns for complex business scenarios.

## When to Use

- User asks about Late or Early Numbering
- User wants to implement Side Effects
- User mentions Business Events
- Need Dynamic Feature Control
- Working with Virtual Elements
- Implementing Additional Save

## 1. Late Numbering

**When to use:** Primary keys assigned during SAVE sequence (after point of no return)

### BDEF Definition
```abap
define behavior for ZR_ENTITY
persistent table ztable
with late numbering
{
  // other definitions
}
```

### Implementation (adjust_numbers in Saver Class)
```abap
CLASS lsc_entity DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS adjust_numbers REDEFINITION.
ENDCLASS.

CLASS lsc_entity IMPLEMENTATION.
  METHOD adjust_numbers.
    DATA travel_id_max TYPE /dmo/travel_id.

    " Generate numbers for root entity
    IF mapped-entity IS NOT INITIAL.
      TRY.
          " Get numbers from number range
          cl_numberrange_runtime=>number_get(
            EXPORTING
              nr_range_nr       = '01'
              object            = 'ZOBJECT'
              quantity          = CONV #( lines( mapped-entity ) )
            IMPORTING
              number            = DATA(number_range_key)
              returncode        = DATA(number_range_return_code)
              returned_quantity = DATA(number_range_returned_quantity)
          ).
        CATCH cx_number_ranges INTO DATA(lx_number_ranges).
          RAISE SHORTDUMP TYPE cx_number_ranges
            EXPORTING previous = lx_number_ranges.
      ENDTRY.

      " Assign keys
      ASSERT number_range_returned_quantity = lines( mapped-entity ).
      travel_id_max = number_range_key - number_range_returned_quantity.

      LOOP AT mapped-entity ASSIGNING FIELD-SYMBOL(<entity>).
        travel_id_max += 1.
        <entity>-EntityId = travel_id_max.
      ENDLOOP.
    ENDIF.

    " Generate numbers for child entities (created by association)
    IF mapped-child IS NOT INITIAL.
      " Read parent keys
      READ ENTITIES OF zr_entity IN LOCAL MODE
        ENTITY child BY \_parent
          FROM VALUE #( FOR child IN mapped-child WHERE ( %tmp-ParentId IS INITIAL )
                                                       ( %pid = child-%pid
                                                         %key = child-%tmp ) )
        LINK DATA(child_to_parent_links).

      " Assign parent keys
      LOOP AT mapped-child ASSIGNING FIELD-SYMBOL(<child>).
        <child>-ParentId =
          COND #( WHEN <child>-%tmp-ParentId IS INITIAL
                  THEN mapped-entity[ %pid = child_to_parent_links[ source-%pid = <child>-%pid ]-target-%pid ]-EntityId
                  ELSE <child>-%tmp-ParentId ).
      ENDLOOP.

      " Assign child keys
      LOOP AT mapped-child INTO DATA(mapped_child) GROUP BY mapped_child-ParentId.
        SELECT MAX( child_id ) FROM ztable_child
          WHERE parent_id = @mapped_child-ParentId
          INTO @DATA(max_child_id).

        LOOP AT GROUP mapped_child ASSIGNING <child>.
          max_child_id += 10.
          <child>-ChildId = max_child_id.
        ENDLOOP.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
ENDCLASS.
```

## 2. Early Numbering

**When to use:** Primary keys assigned immediately after CREATE request

### BDEF Definition
```abap
define behavior for ZR_TRAVEL
persistent table ztravel
draft table ztravel_d
early numbering
lock master total etag last_changed_at
{
  create;
  update;
  delete;

  field ( readonly ) TravelID;

  // other definitions
}
```

### Implementation (FOR NUMBERING method in Handler Class)

**Key Implementation Steps from RAP100:**
1. Ensure Travel ID is not set yet (idempotent - must be checked when BO is draft-enabled)
2. Remove entries with existing Travel ID
3. Use Number Range API or manual max selection
4. Handle draft table max values

```abap
CLASS lhc_travel DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS earlynumbering_create FOR NUMBERING
      IMPORTING entities FOR CREATE travel.
ENDCLASS.

CLASS lhc_travel IMPLEMENTATION.
  METHOD earlynumbering_create.
    DATA:
      entity           TYPE STRUCTURE FOR CREATE zr_travel,
      travel_id_max    TYPE /dmo/travel_id,
      " Change to abap_false if you get ABAP Runtime error 'BEHAVIOR_ILLEGAL_STATEMENT'
      use_number_range TYPE abap_bool VALUE abap_true.

    " Ensure Travel ID is not set yet (idempotent) - must be checked when BO is draft-enabled
    LOOP AT entities INTO entity WHERE TravelID IS NOT INITIAL.
      APPEND CORRESPONDING #( entity ) TO mapped-travel.
    ENDLOOP.

    DATA(entities_wo_travelid) = entities.
    " Remove the entries with an existing Travel ID
    DELETE entities_wo_travelid WHERE TravelID IS NOT INITIAL.

    IF use_number_range = abap_true.
      " Get numbers from number range
      TRY.
          cl_numberrange_runtime=>number_get(
            EXPORTING
              nr_range_nr       = '01'
              object            = '/DMO/TRV_M'
              quantity          = CONV #( lines( entities_wo_travelid ) )
            IMPORTING
              number            = DATA(number_range_key)
              returncode        = DATA(number_range_return_code)
              returned_quantity = DATA(number_range_returned_quantity)
          ).
        CATCH cx_number_ranges INTO DATA(lx_number_ranges).
          LOOP AT entities_wo_travelid INTO entity.
            APPEND VALUE #(
              %cid      = entity-%cid
              %key      = entity-%key
              %is_draft = entity-%is_draft
              %msg      = lx_number_ranges
            ) TO reported-travel.
            APPEND VALUE #(
              %cid      = entity-%cid
              %key      = entity-%key
              %is_draft = entity-%is_draft
            ) TO failed-travel.
          ENDLOOP.
          EXIT.
      ENDTRY.

      " Determine the first free travel ID from the number range
      travel_id_max = number_range_key - number_range_returned_quantity.
    ELSE.
      " Determine the first free travel ID without number range
      " Get max travel ID from active table
      SELECT SINGLE FROM ztravel
        FIELDS MAX( travel_id ) AS travelID
        INTO @travel_id_max.

      " Get max travel ID from draft table
      SELECT SINGLE FROM ztravel_d
        FIELDS MAX( travelid )
        INTO @DATA(max_travelid_draft).

      IF max_travelid_draft > travel_id_max.
        travel_id_max = max_travelid_draft.
      ENDIF.
    ENDIF.

    " Set Travel ID for new instances w/o ID
    LOOP AT entities_wo_travelid INTO entity.
      travel_id_max += 1.
      entity-TravelID = travel_id_max.

      APPEND VALUE #(
        %cid      = entity-%cid
        %key      = entity-%key
        %is_draft = entity-%is_draft
      ) TO mapped-travel.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

### Field Control for Early Numbering

```abap
" Make ID readonly - it will be set by early numbering
field ( readonly ) TravelID;

" Or make it readonly only on update (allow external ID on create)
field ( readonly : update ) TravelID;
```

## 3. Side Effects

**Purpose:** Automatically refresh UI fields when data changes in draft-enabled BOs

**Key Concepts (from RAP110 Ex9):**
- Triggers recalculation of data, permissions, or messages
- Works with draft-enabled BOs
- Can be defined in base BO or projection layer
- Projection layer required for virtual elements

### Base BO Layer: Side Effects for Database Fields

#### Pattern 1: Field → Field (Same Entity)
```abap
define behavior for ZR_TRAVEL
{
  side effects
  {
    field BookingFee affects field TotalPrice;
    field CurrencyCode affects field TotalPrice;
  }
}
```

#### Pattern 2: Field → Target Entity Field
```abap
define behavior for ZR_BOOKING
{
  // Child entity affecting parent entity field
  side effects
  {
    field FlightPrice affects field _Travel.TotalPrice;
    field CurrencyCode affects field _Travel.TotalPrice;
  }
}
```

#### Pattern 3: Determine Action → Messages
```abap
define behavior for ZR_TRAVEL
{
  side effects
  {
    // Execute validation when dates change, reload messages
    determine action checkDates executed on field BeginDate, field EndDate affects messages;
  }
}
```

**Explanation:**
- `determine action checkDates`: Defined action that performs validation
- `executed on field BeginDate, field EndDate`: Trigger fields
- `affects messages`: Reload messages after execution

### Projection Layer: Side Effects for Virtual Elements

**Important:** Side effects for virtual elements MUST be defined in projection layer!

#### Step 1: Expose Base Side Effects in Projection
```abap
projection;
strict ( 2 );

define behavior for ZC_TRAVEL
{
  use create;
  use update;
  use delete;

  use draft;
  use side effects;  // <-- Expose base side effects
}
```

#### Step 2: Define Side Effects for Virtual Elements
```abap
define behavior for ZC_BOOKING
{
  use create;
  use update;
  use delete;

  // Side effects for virtual elements (projection layer only)
  side effects
  {
    field BookingDate affects field DaysToFlightIndicator,
                                field InitialDaysToFlight,
                                field RemainingDaysToFlight;

    field FlightDate affects field DaysToFlightIndicator,
                               field InitialDaysToFlight,
                               field RemainingDaysToFlight;

    field ConnectionID affects field DaysToFlightIndicator,
                                 field InitialDaysToFlight,
                                 field RemainingDaysToFlight;

    field CarrierID affects field DaysToFlightIndicator,
                              field InitialDaysToFlight,
                              field RemainingDaysToFlight;
  }
}
```

### Complete Example (RAP110 Pattern)

#### Base Behavior Definition (ZR_TRAVEL)
```abap
managed implementation in class zbp_r_travel unique;
strict ( 2 );
with draft;

define behavior for ZR_TRAVEL alias Travel
{
  create;
  update;
  delete;

  association _Booking { create; with draft; }

  // Side effects in base layer
  side effects
  {
    // Recalculate total price when fee or currency changes
    field BookingFee affects field TotalPrice;
    field CurrencyCode affects field TotalPrice;

    // Validate dates and reload messages
    determine action checkDates executed on field BeginDate, field EndDate affects messages;
  }
}

define behavior for ZR_BOOKING alias Booking
{
  update;
  delete;

  association _Travel;

  // Child affecting parent
  side effects
  {
    field FlightPrice affects field _Travel.TotalPrice;
    field CurrencyCode affects field _Travel.TotalPrice;
  }
}
```

#### Behavior Projection (ZC_TRAVEL)
```abap
projection;
strict ( 2 );

define behavior for ZC_TRAVEL alias Travel
{
  use create;
  use update;
  use delete;

  use association _Booking { create; with draft; }

  use draft;
  use side effects;  // Expose base side effects
}

define behavior for ZC_BOOKING alias Booking
{
  use update;
  use delete;

  use association _Travel;

  // Side effects for virtual elements (projection layer only!)
  side effects
  {
    field BookingDate affects field DaysToFlightIndicator,
                                field InitialDaysToFlight,
                                field RemainingDaysToFlight;

    field FlightDate affects field DaysToFlightIndicator,
                               field InitialDaysToFlight,
                               field RemainingDaysToFlight;

    field ConnectionID affects field DaysToFlightIndicator,
                                 field InitialDaysToFlight,
                                 field RemainingDaysToFlight;

    field CarrierID affects field DaysToFlightIndicator,
                              field InitialDaysToFlight,
                              field RemainingDaysToFlight;
  }
}
```

### All Side Effects Patterns

```abap
side effects
{
  // 1. Field → Field (same entity)
  field Discount affects field FinalPrice;

  // 2. Field → Multiple Fields
  field Currency affects field ( Amount, TaxAmount, TotalPrice );

  // 3. Field → Self (calculated field)
  field Amount affects field $self.AmountWithTax;

  // 4. Field → Association (all fields)
  field PartnerId affects entity _Partner;

  // 5. Field → Target Entity Field (child → parent)
  field LineAmount affects field _Order.TotalAmount;

  // 6. Multiple Fields → Field
  field ( StartDate, EndDate ) affects field Duration;

  // 7. Determine Action → Fields
  determine action setDefaults executed on field Type affects field ( Status, Priority );

  // 8. Determine Action → Messages
  determine action validateData executed on field Field1, field Field2 affects messages;

  // 9. Action → All fields
  action approve affects entity _self;

  // 10. Action → Specific fields
  action calculate affects field Amount, field Total;
}
```

### Best Practices

✅ **Do:**
- Define side effects for calculated fields
- Use determine actions for validations
- Define virtual element side effects in projection
- Use `use side effects;` in projection to expose base

⚠️ **Don't:**
- Over-use side effects (performance impact)
- Define virtual element side effects in base layer
- Forget `use side effects;` in projection
- Create circular dependencies

### Performance Considerations

- Each side effect triggers a backend round-trip
- Minimize number of side effects
- Group related field changes
- Use determine actions for complex logic

## 4. Business Events

**Purpose:** Publish events when business state changes for event-driven architecture

**Key Concepts (from RAP110 Ex11):**
- RAP BO can act as **event provider** or **event consumer**
- Events can be consumed **locally** (same system) or **remotely** (via SAP Event Mesh)
- Events are raised in **save sequence** (additional save required)
- Events enable **loose coupling** between systems

### Step 1: Define Event Parameter (Abstract Entity)

**With Parameter:**
```cds
@EndUserText.label: 'Travel Accepted Event Parameters'
define abstract entity ZD_TravelAcceptedParams
{
  travel_id      : /dmo/travel_id;
  agency_id      : /dmo/agency_id;
  customer_id    : /dmo/customer_id;
  overall_status : /dmo/overall_status;
  description    : /dmo/description;
  total_price    : /dmo/total_price;
  currency_code  : /dmo/currency_code;
  begin_date     : /dmo/begin_date;
  end_date       : /dmo/end_date;
  email_address  : /dmo/email_address;
}
```

**Without Parameter:** No abstract entity needed

### Step 2: Define Events in BDEF

```abap
managed implementation in class zbp_r_travel unique;
strict ( 2 );
with draft;
late numbering;
with additional save with full data  // Required for events!

define behavior for ZR_TRAVEL alias Travel
persistent table ztravel
draft table ztravel_d
lock master total etag last_changed_at
{
  create;
  update;
  delete;

  // Business events
  event travel_accepted parameter ZD_TravelAcceptedParams;  // With parameter
  event travel_rejected;                                     // Without parameter
}
```

**Important:**
- Use `with additional save` to enable event raising in save sequence
- Use `with full data` to access all entity data without reading

### Step 3: Raise Events in save_modified (Saver Class)

```abap
CLASS lsc_travel DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    CONSTANTS:
      BEGIN OF travel_status,
        open     TYPE c LENGTH 1 VALUE 'O',
        accepted TYPE c LENGTH 1 VALUE 'A',
        rejected TYPE c LENGTH 1 VALUE 'X',
      END OF travel_status.

    METHODS save_modified REDEFINITION.
ENDCLASS.

CLASS lsc_travel IMPLEMENTATION.
  METHOD save_modified.
    " Raise events only for accepted/rejected travels
    IF update IS NOT INITIAL.

      " Event WITH parameter
      RAISE ENTITY EVENT zr_travel~travel_accepted
        FROM VALUE #(
          FOR travel IN update-travel
          WHERE ( %control-OverallStatus EQ if_abap_behv=>mk-on AND
                  OverallStatus          EQ travel_status-accepted )
            " Transfer information via parameter
            ( %key           = travel-%key
              travel_id      = travel-TravelID
              agency_id      = travel-AgencyID
              customer_id    = travel-CustomerID
              overall_status = travel-OverallStatus
              description    = travel-Description
              total_price    = travel-TotalPrice
              currency_code  = travel-CurrencyCode
              begin_date     = travel-BeginDate
              end_date       = travel-EndDate
            )
        ).

      " Event WITHOUT parameter
      RAISE ENTITY EVENT zr_travel~travel_rejected
        FROM VALUE #(
          FOR travel IN update-travel
          WHERE ( %control-OverallStatus EQ if_abap_behv=>mk-on AND
                  OverallStatus          EQ travel_status-rejected )
            " Only key information
            ( %key = travel-%key )
        ).

    ENDIF.
  ENDMETHOD.
ENDCLASS.
```

### Step 4: Local Event Consumption (Same System)

#### 4.1 Create Database Table for Event Data
```abap
@EndUserText.label : 'Travel Event Data'
@AbapCatalog.tableCategory : #TRANSPARENT
define table zrap110_etrav### {
  key client     : abap.clnt not null;
  key uuid       : sysuuid_x16 not null;
  travel_id      : /dmo/travel_id not null;
  agency_id      : /dmo/agency_id;
  customer_id    : /dmo/customer_id;
  event_name     : /dmo/description;
  overall_status : /dmo/overall_status;
  created_at     : abap.utclong;
}
```

#### 4.2 Create Event Handler Class
```abap
CLASS zcl_travel_event_handler DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC
  FOR EVENTS OF zr_travel.  " <-- Event handler designation

  PUBLIC SECTION.
  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.

CLASS zcl_travel_event_handler IMPLEMENTATION.
ENDCLASS.
```

#### 4.3 Implement Local Event Handler (Local Types)
```abap
CLASS lhe_travel DEFINITION INHERITING FROM cl_abap_behavior_event_handler.
  PRIVATE SECTION.
    CONSTANTS: event_travel_accepted TYPE string VALUE 'TRAVEL_ACCEPTED',
               event_travel_rejected TYPE string VALUE 'TRAVEL_REJECTED'.

    " Event handler methods
    METHODS on_travel_accepted FOR ENTITY EVENT
      IMPORTING travel FOR zr_travel~travel_accepted.

    METHODS on_travel_rejected FOR ENTITY EVENT
      IMPORTING travel FOR zr_travel~travel_rejected.

    " Helper method
    METHODS get_uuid RETURNING VALUE(uuid) TYPE sysuuid_x16.
ENDCLASS.

CLASS lhe_travel IMPLEMENTATION.
  METHOD on_travel_accepted.
    " Close active modify phase before database insert
    cl_abap_tx=>save( ).

    " Process each event instance
    LOOP AT travel ASSIGNING FIELD-SYMBOL(<travel>).
      " Insert event data to database
      INSERT zrap110_etrav###
        FROM @( VALUE #(
          uuid           = get_uuid( )
          travel_id      = <travel>-%param-travel_id
          agency_id      = <travel>-%param-agency_id
          customer_id    = <travel>-%param-customer_id
          event_name     = event_travel_accepted
          overall_status = <travel>-%param-overall_status
          created_at     = cl_abap_context_info=>get_system_time( )
        ) ).
    ENDLOOP.
  ENDMETHOD.

  METHOD on_travel_rejected.
    cl_abap_tx=>save( ).

    " Without parameter - only key information available
    LOOP AT travel ASSIGNING FIELD-SYMBOL(<travel>).
      INSERT zrap110_etrav###
        FROM @( VALUE #(
          uuid       = get_uuid( )
          travel_id  = <travel>-%key-TravelID
          event_name = event_travel_rejected
          created_at = cl_abap_context_info=>get_system_time( )
        ) ).
    ENDLOOP.
  ENDMETHOD.

  METHOD get_uuid.
    TRY.
        uuid = cl_system_uuid=>create_uuid_x16_static( ).
      CATCH cx_uuid_error.
        " Handle error
    ENDTRY.
  ENDMETHOD.
ENDCLASS.
```

### Event Handler Key Points

1. **Inherit from `cl_abap_behavior_event_handler`**
2. **Method signature:** `FOR ENTITY EVENT`
3. **One event per handler method** (but multiple handler classes allowed)
4. **Close modify phase:** Call `cl_abap_tx=>save()` before database operations
5. **Access parameter:** `<travel>-%param-field_name` (with parameter)
6. **Access key only:** `<travel>-%key-KeyField` (without parameter)

### When to Use Business Events

✅ **Use Events for:**
- Cross-system notifications
- Loose coupling between modules
- Asynchronous processing
- Audit trail requirements
- Workflow triggers
- Email notifications

❌ **Don't Use Events for:**
- Synchronous validations
- Direct response needed
- Tight coupling scenarios
- Real-time data exchange

### Local vs Remote Consumption

| Aspect | Local Consumption | Remote Consumption |
|--------|-------------------|-------------------|
| System | Same system | Different system |
| Communication | Direct | SAP Event Mesh |
| Latency | Low | Higher |
| Setup | Simple | Complex (Event Mesh) |
| Use Case | Internal events | Cross-system integration |

## 5. Dynamic Feature Control

**Purpose:** Control field properties and operation availability at runtime

### BDEF Definition
```abap
define behavior for ZR_ENTITY
{
  field ( readonly : update ) EntityId, CreatedAt, CreatedBy;
  field ( mandatory : create ) Name, Type;

  // Dynamic control
  field ( features : instance ) Amount, Currency;

  update ( features : instance );
  delete ( features : instance );

  action accept ( features : instance );
}
```

### Implementation (FOR FEATURES method)
```abap
CLASS lhc_entity DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_features FOR INSTANCE FEATURES
      IMPORTING keys REQUEST requested_features FOR entity RESULT result.
ENDCLASS.

CLASS lhc_entity IMPLEMENTATION.
  METHOD get_instance_features.
    " Read entities
    READ ENTITIES OF zr_entity IN LOCAL MODE
      ENTITY entity
        FIELDS ( Status IsSystemRecord )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_entities).

    result = VALUE #(
      FOR ls_entity IN lt_entities (
        %tky = ls_entity-%tky

        " Control UPDATE operation
        %update = COND #(
          WHEN ls_entity-Status = 'X' " Cancelled
            THEN if_abap_behv=>fc-o-disabled
          WHEN ls_entity-IsSystemRecord = abap_true
            THEN if_abap_behv=>fc-o-disabled
          ELSE if_abap_behv=>fc-o-enabled
        )

        " Control DELETE operation
        %delete = COND #(
          WHEN ls_entity-IsSystemRecord = abap_true
            THEN if_abap_behv=>fc-o-disabled
          ELSE if_abap_behv=>fc-o-enabled
        )

        " Control fields
        %field-Amount = COND #(
          WHEN ls_entity-Status = 'A' " Approved
            THEN if_abap_behv=>fc-f-read_only
          ELSE if_abap_behv=>fc-f-unrestricted
        )

        " Control actions
        %action-accept = COND #(
          WHEN ls_entity-Status = 'A' " Already approved
            THEN if_abap_behv=>fc-o-disabled
          WHEN ls_entity-Status = 'X' " Cancelled
            THEN if_abap_behv=>fc-o-disabled
          ELSE if_abap_behv=>fc-o-enabled
        )
      )
    ).
  ENDMETHOD.
ENDCLASS.
```

### Feature Control Constants
```abap
" Operations
if_abap_behv=>fc-o-enabled    " Operation enabled
if_abap_behv=>fc-o-disabled   " Operation disabled (hidden)

" Fields
if_abap_behv=>fc-f-unrestricted  " Field editable
if_abap_behv=>fc-f-read_only     " Field read-only
if_abap_behv=>fc-f-mandatory     " Field mandatory
```

## 6. Virtual Elements

**Purpose:** Display calculated fields without database persistence

### CDS View with Virtual Element
```cds
define view entity ZR_ENTITY
  as select from ztable
{
  key entity_id as EntityId,
      amount as Amount,
      currency as Currency,

      // Virtual element (not in database)
      @ObjectModel.virtualElement: true
      @ObjectModel.virtualElementCalculatedBy: 'ABAP:ZCL_VIRTUAL_CALC'
      cast( 0 as abap.dec(15,2) ) as AmountInEur,

      @ObjectModel.virtualElement: true
      @ObjectModel.virtualElementCalculatedBy: 'ABAP:ZCL_VIRTUAL_CALC'
      cast( '' as abap.char(10) ) as ExchangeRate
}
```

### Virtual Element Calculator Class
```abap
CLASS zcl_virtual_calc DEFINITION PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_sadl_exit_calc_element_read.
ENDCLASS.

CLASS zcl_virtual_calc IMPLEMENTATION.
  METHOD if_sadl_exit_calc_element_read~calculate.
    DATA lt_original_data TYPE STANDARD TABLE OF zr_entity WITH DEFAULT KEY.

    " Get original data
    lt_original_data = CORRESPONDING #( it_original_data ).

    LOOP AT lt_original_data ASSIGNING FIELD-SYMBOL(<data>).
      " Calculate virtual elements
      IF <data>-Currency <> 'EUR'.
        " Get exchange rate
        DATA(lv_rate) = get_exchange_rate(
          from_currency = <data>-Currency
          to_currency = 'EUR'
        ).

        <data>-AmountInEur = <data>-Amount * lv_rate.
        <data>-ExchangeRate = lv_rate.
      ELSE.
        <data>-AmountInEur = <data>-Amount.
        <data>-ExchangeRate = 1.
      ENDIF.
    ENDLOOP.

    " Return calculated data
    ct_calculated_data = CORRESPONDING #( lt_original_data ).
  ENDMETHOD.
ENDCLASS.
```

## 7. Additional Save

**Purpose:** Add custom logic during SAVE sequence

### BDEF Definition
```abap
managed with additional save implementation in class zbp_entity unique;

define behavior for ZR_ENTITY
{
  // behavior definition
}
```

### Implementation (Saver Methods)
```abap
CLASS lsc_entity DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.
ENDCLASS.

CLASS lsc_entity IMPLEMENTATION.
  METHOD save_modified.
    " Additional save logic
    IF create-entity IS NOT INITIAL.
      " Handle created entities
      " e.g., send notification, update external system
    ENDIF.

    IF update-entity IS NOT INITIAL.
      " Handle updated entities
    ENDIF.

    IF delete-entity IS NOT INITIAL.
      " Handle deleted entities
    ENDIF.

    " Call custom save logic
    DATA(lv_result) = call_external_system( ).

    IF lv_result-is_success = abap_false.
      " Report error
      reported-entity = VALUE #(
        FOR key IN create-entity (
          %tky = key-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = '외부 시스템 저장 실패'
          )
        )
      ).
    ENDIF.
  ENDMETHOD.

  METHOD cleanup_finalize.
    " Cleanup after save (success or failure)
    " e.g., close connections, clear buffers
  ENDMETHOD.
ENDCLASS.
```

## 8. Determinations with Timing

### On Modify (Before Save)
```abap
determination setDefaultValues on modify
{
  create;
}
```

### On Save (During Save Sequence)
```abap
determination checkDuplicates on save
{
  create;
  update;
}
```

## 9. Validations with Timing

### On Save (Before Commit)
```abap
validation validateRequired on save
{
  field Field1;
  create;
  update;
}
```

## 10. Functions (Read-Only Operations)

**Purpose:** Functions are read-only operations that calculate and return values without modifying data.

**Difference from Actions:**
- ✅ Functions: Read-only, no data modification, no commit
- ✅ Actions: Can modify data, participates in transactional context

### BDEF Definition
```abap
define behavior for ZR_BOOKING
{
  // Function - read-only operation
  function calculateFlightPrice result [1] $self;

  // With parameter
  function calculateDiscount result [1] $self parameter ZD_DiscountParams;
}
```

### Function Handler Method Signature
```abap
CLASS lhc_booking DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS calculateFlightPrice FOR READ
      IMPORTING keys FOR FUNCTION booking~calculateFlightPrice RESULT result.
ENDCLASS.
```

### Implementation Example 1: Simple Calculation (RAP110 Ex10)
```abap
METHOD calculateFlightPrice.
  DATA: connection_details TYPE /dmo/connection,
        carrier_attributes TYPE /dmo/carrier.

  " Read booking instances
  READ ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY booking
      FIELDS ( BookingID CarrierID ConnectionID FlightDate )
      WITH CORRESPONDING #( keys )
    RESULT DATA(bookings).

  LOOP AT bookings INTO DATA(booking).
    " Read flight connection details
    SELECT SINGLE FROM /dmo/connection
      FIELDS *
      WHERE carrier_id    = @booking-CarrierID
        AND connection_id = @booking-ConnectionID
      INTO @connection_details.

    " Read carrier attributes
    SELECT SINGLE FROM /dmo/carrier
      FIELDS *
      WHERE carrier_id = @booking-CarrierID
      INTO @carrier_attributes.

    " Calculate flight price (simplified)
    DATA(flight_price) = connection_details-distance * carrier_attributes-currency_code.

    " Return result
    APPEND VALUE #(
      %tky = booking-%tky
      %param = CORRESPONDING #( booking EXCEPT FlightPrice )
    ) TO result.
    result[ lines( result ) ]-%param-FlightPrice = flight_price.
  ENDLOOP.
ENDMETHOD.
```

### Implementation Example 2: With Parameter
```abap
" Abstract entity for parameter
@EndUserText.label: 'Discount Parameters'
define abstract entity ZD_DiscountParams
{
  discount_rate : abap.int1;
}
```

```abap
METHOD calculateDiscount.
  " Read entities
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( Amount CurrencyCode )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Calculate and return (no data modification!)
  result = VALUE #(
    FOR ls_entity IN lt_entities (
      %tky = ls_entity-%tky
      %param = VALUE #(
        Amount = ls_entity-Amount
        CurrencyCode = ls_entity-CurrencyCode
        DiscountRate = keys[ %tky = ls_entity-%tky ]-%param-discount_rate
        Discount = ls_entity-Amount * keys[ %tky = ls_entity-%tky ]-%param-discount_rate / 100
        FinalAmount = ls_entity-Amount * ( 1 - keys[ %tky = ls_entity-%tky ]-%param-discount_rate / 100 )
      )
    )
  ).
ENDMETHOD.
```

### Key Differences: Function vs Action

| Aspect | Function | Action |
|--------|----------|--------|
| Data Modification | ❌ No | ✅ Yes |
| Handler Type | `FOR READ` | `FOR MODIFY` |
| Transaction | Read-only | Transactional |
| Use Case | Calculations, Queries | Updates, State Changes |
| Commit | ❌ No commit | ✅ Commits with SAVE |

### When to Use Functions

✅ **Use Functions for:**
- Price calculations
- Availability checks
- Data preview/simulation
- Read-only queries
- Report generation

❌ **Don't Use Functions for:**
- Updating data
- State changes
- Status updates
- Data creation/deletion

## Important Notes

- **Late Numbering**: Use for most greenfield scenarios, keys assigned at save
- **Early Numbering**: Use when consumer needs key immediately
- **Side Effects**: Minimize to avoid performance issues
- **Business Events**: Use for loose coupling between systems
- **Dynamic Feature Control**: Control access based on instance state
- **Virtual Elements**: For calculated fields, avoid database persistence
- **Additional Save**: Use sparingly, can impact performance

## Reference

Based on:
- `abap-platform-rap110/exercises/ex04` (Late Numbering)
- `abap-platform-rap110/exercises/ex09` (Side Effects)
- `abap-platform-rap110/exercises/ex11` (Business Events)
- `abap-platform-rap110/exercises/ex12` (Dynamic Feature Control)

---

# SAP Test Generator Skill

This skill helps generate ABAP unit tests for SAP RAP behavior implementations.

## When to Use

- User asks to write unit tests for RAP entities
- User needs to test Validations, Determinations, or Actions
- User wants to verify behavior logic
- User asks for test coverage

## Test Class Structure

### Basic Structure
```abap
CLASS ltc_entity DEFINITION FINAL FOR TESTING
  DURATION SHORT
  RISK LEVEL HARMLESS.

  PRIVATE SECTION.
    CLASS-DATA:
      environment TYPE REF TO if_cds_test_environment.

    CLASS-METHODS:
      class_setup RAISING cx_static_check,
      class_teardown.

    METHODS:
      setup RAISING cx_static_check,
      teardown,

      " Test methods
      test_create_success FOR TESTING RAISING cx_static_check,
      test_validate_required FOR TESTING RAISING cx_static_check,
      test_determine_defaults FOR TESTING RAISING cx_static_check,
      test_action_execute FOR TESTING RAISING cx_static_check.
ENDCLASS.

CLASS ltc_entity IMPLEMENTATION.

  METHOD class_setup.
    " Create test environment
    environment = cl_cds_test_environment=>create(
      i_for_entity = 'ZR_ENTITY'
    ).
  ENDMETHOD.

  METHOD class_teardown.
    " Destroy test environment
    environment->destroy( ).
  ENDMETHOD.

  METHOD setup.
    " Clear test data before each test
    environment->clear_doubles( ).
  ENDMETHOD.

  METHOD teardown.
    " Rollback after each test
    ROLLBACK ENTITIES.
  ENDMETHOD.

  " Test method implementations
  METHOD test_create_success.
    " Test logic here
  ENDMETHOD.

ENDCLASS.
```

## Test Patterns

### 1. Test Create Operation

```abap
METHOD test_create_success.
  " Given: Test data
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1'
      field2 = 'VALUE2' )
  ).

  " When: Create entity
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  " Then: Verify success
  cl_abap_unit_assert=>assert_initial(
    act = ls_failed
    msg = 'Create should succeed'
  ).

  cl_abap_unit_assert=>assert_not_initial(
    act = ls_mapped-entity
    msg = 'Entity should be created'
  ).

  " Commit and verify persistence
  COMMIT ENTITIES.

  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH VALUE #( ( %cid = 'CID1' ) )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_equals(
    act = lt_result[ 1 ]-field1
    exp = 'VALUE1'
    msg = 'Field1 should be saved'
  ).
ENDMETHOD.
```

### 2. Test Required Field Validation

```abap
METHOD test_validate_required.
  " Given: Entity with empty required field
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = ''  " Empty required field
      field2 = 'VALUE2' )
  ).

  " When: Create entity
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  " Then: Verify validation error
  cl_abap_unit_assert=>assert_not_initial(
    act = ls_failed-entity
    msg = 'Validation should fail for empty required field'
  ).

  cl_abap_unit_assert=>assert_not_initial(
    act = ls_reported-entity
    msg = 'Error message should be reported'
  ).

  " Verify specific error message
  READ TABLE ls_reported-entity INTO DATA(ls_error)
    INDEX 1.

  cl_abap_unit_assert=>assert_bound(
    act = ls_error-%msg
    msg = 'Error message should exist'
  ).
ENDMETHOD.
```

### 3. Test Duplicate Validation

```abap
METHOD test_validate_duplicate.
  " Given: Existing entity
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1'
      field2 = 'VALUE2' )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed_1)
    REPORTED DATA(ls_reported_1).

  COMMIT ENTITIES.

  " When: Create duplicate entity
  lt_create = VALUE #(
    ( %cid = 'CID2'
      field1 = 'VALUE1'  " Duplicate
      field2 = 'VALUE2' )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped_2)
    FAILED DATA(ls_failed_2)
    REPORTED DATA(ls_reported_2).

  " Then: Verify duplicate error
  cl_abap_unit_assert=>assert_not_initial(
    act = ls_failed_2-entity
    msg = 'Duplicate validation should fail'
  ).
ENDMETHOD.
```

### 4. Test Determination (Default Values)

```abap
METHOD test_determine_defaults.
  " Given: Entity without optional fields
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1' )
    " field2 not provided
  ).

  " When: Create entity
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.

  " Then: Verify default value set
  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( ls_mapped-entity )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_equals(
    act = lt_result[ 1 ]-field2
    exp = 'DEFAULT_VALUE'
    msg = 'Default value should be set by determination'
  ).
ENDMETHOD.
```

### 5. Test Action Execution

```abap
METHOD test_action_execute.
  " Given: Existing entity
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1'
      is_active = abap_false )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 is_active )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.

  " When: Execute action
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      EXECUTE setActive
      FROM CORRESPONDING #( ls_mapped-entity )
    MAPPED DATA(ls_mapped_action)
    FAILED DATA(ls_failed_action)
    REPORTED DATA(ls_reported_action)
    RESULT DATA(lt_action_result).

  COMMIT ENTITIES.

  " Then: Verify action result
  cl_abap_unit_assert=>assert_initial(
    act = ls_failed_action
    msg = 'Action should succeed'
  ).

  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( ls_mapped-entity )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_equals(
    act = lt_result[ 1 ]-is_active
    exp = abap_true
    msg = 'Action should set is_active to true'
  ).
ENDMETHOD.
```

### 6. Test Update Operation

```abap
METHOD test_update_success.
  " Given: Existing entity
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1'
      field2 = 'VALUE2' )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.

  " When: Update entity
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      UPDATE FIELDS ( field2 )
      WITH VALUE #(
        ( %tky = ls_mapped-entity[ 1 ]-%tky
          field2 = 'UPDATED_VALUE' )
      )
    MAPPED DATA(ls_mapped_update)
    FAILED DATA(ls_failed_update)
    REPORTED DATA(ls_reported_update).

  COMMIT ENTITIES.

  " Then: Verify update
  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( ls_mapped-entity )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_equals(
    act = lt_result[ 1 ]-field2
    exp = 'UPDATED_VALUE'
    msg = 'Field should be updated'
  ).
ENDMETHOD.
```

### 7. Test Delete Operation

```abap
METHOD test_delete_success.
  " Given: Existing entity
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1' )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.

  " When: Delete entity
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      DELETE FROM CORRESPONDING #( ls_mapped-entity )
    MAPPED DATA(ls_mapped_delete)
    FAILED DATA(ls_failed_delete)
    REPORTED DATA(ls_reported_delete).

  COMMIT ENTITIES.

  " Then: Verify deletion
  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( ls_mapped-entity )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_initial(
    act = lt_result
    msg = 'Entity should be deleted'
  ).
ENDMETHOD.
```

### 8. Test System Code Protection

```abap
METHOD test_delete_system_code.
  " Given: System code
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'SYSTEM_CODE'
      is_system = abap_true )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 is_system )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.

  " When: Attempt to delete system code
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      DELETE FROM CORRESPONDING #( ls_mapped-entity )
    MAPPED DATA(ls_mapped_delete)
    FAILED DATA(ls_failed_delete)
    REPORTED DATA(ls_reported_delete).

  " Then: Verify deletion prevented
  cl_abap_unit_assert=>assert_not_initial(
    act = ls_failed_delete-entity
    msg = 'System code deletion should be prevented'
  ).

  cl_abap_unit_assert=>assert_not_initial(
    act = ls_reported_delete-entity
    msg = 'Error message should be reported'
  ).
ENDMETHOD.
```

## Test Data Helpers

### Create Test Data
```abap
METHOD create_test_data.
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.

  lt_create = VALUE #(
    ( %cid = 'CID1' field1 = 'TEST1' field2 = 'VALUE1' )
    ( %cid = 'CID2' field1 = 'TEST2' field2 = 'VALUE2' )
    ( %cid = 'CID3' field1 = 'TEST3' field2 = 'VALUE3' )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.
ENDMETHOD.
```

## Assertion Methods

### Common Assertions
```abap
" Assert initial (empty)
cl_abap_unit_assert=>assert_initial(
  act = ls_failed
  msg = 'Should be initial'
).

" Assert not initial (not empty)
cl_abap_unit_assert=>assert_not_initial(
  act = ls_mapped-entity
  msg = 'Should not be initial'
).

" Assert equals
cl_abap_unit_assert=>assert_equals(
  act = lv_actual
  exp = lv_expected
  msg = 'Values should be equal'
).

" Assert bound (reference exists)
cl_abap_unit_assert=>assert_bound(
  act = lr_object
  msg = 'Object should be bound'
).

" Assert not bound (reference doesn't exist)
cl_abap_unit_assert=>assert_not_bound(
  act = lr_object
  msg = 'Object should not be bound'
).

" Assert true
cl_abap_unit_assert=>assert_true(
  act = lv_condition
  msg = 'Condition should be true'
).

" Assert false
cl_abap_unit_assert=>assert_false(
  act = lv_condition
  msg = 'Condition should be false'
).
```

## Test Organization

### Group Tests by Feature
```
test_create_success
test_create_validation_required
test_create_validation_duplicate

test_update_success
test_update_readonly_field

test_delete_success
test_delete_system_code
test_delete_with_children

test_action_setActive
test_action_setInactive

test_determination_defaults
test_determination_calculate
```

## Output Format

When generating tests:
1. Create test class in `.clas.testclasses.abap` file
2. Organize tests by operation (create, update, delete, action)
3. Use descriptive method names
4. Include setup/teardown methods
5. Use clear Given-When-Then structure
6. Add Korean comments for clarity
7. Include both positive and negative test cases

## Example Usage

User: "Write unit tests for ZBP_R_EACODE validation methods"

Assistant should:
1. Create test class ltc_eacode
2. Add test methods for each validation
3. Test required field validation
4. Test duplicate validation
5. Test system code protection
6. Include test data setup
7. Use proper assertions

## Test Doubles and Mocking

### Inject Test Data with Test Double
```abap
METHOD class_setup.
  " Create test environment
  environment = cl_cds_test_environment=>create(
    i_for_entity = 'ZR_ENTITY'
  ).

  " Insert test double data
  environment->insert_test_data(
    i_data = VALUE ztable_type(
      ( entity_id = '001' field1 = 'TEST1' field2 = 'VALUE1' )
      ( entity_id = '002' field1 = 'TEST2' field2 = 'VALUE2' )
    )
  ).
ENDMETHOD.
```

### Mock Associated Entities
```abap
" Create test environment for parent
environment = cl_cds_test_environment=>create_for_multiple_cds(
  i_for_entities = VALUE #(
    ( i_for_entity = 'ZR_PARENT' )
    ( i_for_entity = 'ZR_CHILD' )
  )
).

" Insert parent test data
environment->insert_test_data(
  i_data = VALUE zparent_table(
    ( parent_id = 'P001' name = 'Parent 1' )
  )
).

" Insert child test data
environment->insert_test_data(
  i_data = VALUE zchild_table(
    ( parent_id = 'P001' child_id = 'C001' name = 'Child 1' )
  )
).
```

## RAP Transaction Behavior Testing

### Test Draft Behavior
```abap
METHOD test_draft_save.
  " Create draft
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH VALUE #( ( %cid = 'CID1' field1 = 'DRAFT' field2 = 'VALUE' ) ).

  COMMIT ENTITIES.

  " Activate draft
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      EXECUTE Edit
      FROM VALUE #( ( %key-entity_id = 'generated_id' ) ).

  COMMIT ENTITIES.

  " Verify activation
  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH VALUE #( ( %key-entity_id = 'generated_id' ) )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_not_initial( lt_result ).
ENDMETHOD.
```

## Important Notes

- Use `cl_cds_test_environment` for isolated testing
- Always `ROLLBACK ENTITIES` in teardown
- Test both success and failure scenarios
- Use descriptive test method names
- Add clear assertion messages
- Test one thing per test method
- Use `%cid` for create operations
- Use `%tky` for update/delete operations
- Commit before reading back data
- Clear test doubles between tests
- Use `cl_cds_test_environment=>create_for_multiple_cds` for testing associations
- Test draft behavior separately if draft-enabled
- Mock external dependencies with test doubles

## Reference

Based on: `abap-cheat-sheets/14_ABAP_Unit_Tests.md`

---

