---
inclusion: always
---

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

#[[file:.claude/skills/sap-table-generator/SKILL.md]] #[[file:.claude/skills/sap-domain-dtel-generator/SKILL.md]] #[[file:.claude/skills/sap-cds-generator/SKILL.md]] #[[file:.claude/skills/sap-behavior-impl/SKILL.md]] #[[file:.claude/skills/sap-eml-operations/SKILL.md]] #[[file:.claude/skills/sap-korean-labels/SKILL.md]] #[[file:.claude/skills/sap-metadata-extension/SKILL.md]] #[[file:.claude/skills/sap-fiori-annotations/SKILL.md]] #[[file:.claude/skills/sap-odata-streams/SKILL.md]] #[[file:.claude/skills/sap-rap-advanced/SKILL.md]] #[[file:.claude/skills/sap-rap-file-generator/SKILL.md]] #[[file:.claude/skills/sap-test-generator/SKILL.md]]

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
