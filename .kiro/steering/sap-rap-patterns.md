---
inclusion: fileMatch
fileMatchPattern: "*.bdef|*.clas.locals_imp.abap|*.ddls|*.ddlx"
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
