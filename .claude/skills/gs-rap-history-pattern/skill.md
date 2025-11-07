---
name: GS RAP History Pattern
description: Generate History table and Behavior Saver implementation following company RAP pattern. Use when creating managed behavior with history tracking for all CUD operations.
---

# GS RAP History Pattern Skill

이 스킬은 회사의 RAP History 패턴을 구현합니다. 모든 Create, Update, Delete 작업을 자동으로 History 테이블에 기록합니다.

## When to Use

- 사용자가 History 추적이 필요한 RAP 엔티티를 생성할 때
- 모든 변경 이력을 감사(Audit)해야 할 때
- Managed Behavior with Save 구현이 필요할 때
- 회사 표준 패턴을 따라야 할 때

## Pattern Components

### 1. History Table Pattern

History 테이블은 원본 테이블명 + `h` 접미사를 사용합니다.

**원본 테이블 (예: ztgsmm0110):**
```cds
@EndUserText.label : '만료일 관리 databse table'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm0110 {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  include zsgscm0100;  // Stamp structure
  include zsgsmm0110;  // Business fields
}
```

**History 테이블 (예: ztgsmm0110h):**
```cds
@EndUserText.label : '만료일 관리 히스토리 테이블'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm0110h {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  refhead    : sysuuid_x16;         // 원본 레코드 ID
  action     : zgsdecm0110;         // C/U/D 액션 코드
  include zsgsmm0110;  // Business fields (동일)
  include zsgscm0100;  // Stamp structure (동일)
}
```

### 2. History View Pattern

**Interface View:**
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '히스토리 View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_ENTITY_H01
  as select from ztgsmm0110h as History
  association [0..*] to ZI_ENTITY01 as _Main on $projection.Refhead = _Main.Id
{
  key History.id              as Id,
      History.refhead         as Refhead,
      History.action          as Action,
      History.field1          as Field1,
      History.field2          as Field2,

      @Semantics.user.createdBy: true
      History.created_by      as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      History.created_at      as CreatedAt,
      @Semantics.user.lastChangedBy: true
      History.last_changed_by as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      History.last_changed_at as LastChangedAt,

      // Association
      _Main
}
```

**Main Interface View (Association to History):**
```cds
define root view entity ZI_ENTITY01
  as select from ztgsmm0110 as Main
  association [0..*] to ZI_ENTITY_H01 as _History on $projection.Id = _History.Refhead
{
  key Main.id              as Id,
      Main.field1          as Field1,
      Main.field2          as Field2,

      @Semantics.user.createdBy: true
      Main.created_by      as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      Main.created_at      as CreatedAt,
      @Semantics.user.lastChangedBy: true
      Main.last_changed_by as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      Main.last_changed_at as LastChangedAt,

      // Association
      _History
}
```

### 3. Behavior Definition Pattern

**Managed with Unmanaged Save:**
```abap
managed implementation in class zbp_i_entity unique;
strict ( 2 );

define behavior for ZI_ENTITY01 alias entity
with unmanaged save
lock master
authorization master ( instance )
{
  create;
  update;
  delete;

  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;

  mapping for ztgsmm0110
  {
    Id            = id;
    Field1        = field1;
    Field2        = field2;
    CreatedBy     = created_by;
    CreatedAt     = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
  }
}
```

**Managed with Additional Save:**
```abap
managed implementation in class zbp_i_entity unique;
strict ( 2 );

define behavior for ZI_ENTITY01 alias entity
with additional save
persistent table ztgsmm0110
lock master
authorization master ( instance )
{
  create;
  update;
  delete;

  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;

  mapping for ztgsmm0110
  {
    Id            = id;
    Field1        = field1;
    Field2        = field2;
    CreatedBy     = created_by;
    CreatedAt     = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
  }
}
```

### 4. Behavior Saver Implementation

**Saver Class Structure:**
```abap
CLASS lsc_zi_entity01 DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.

  PRIVATE SECTION.
    METHODS save_history
      IMPORTING
        is_entity  TYPE ztgsmm0110
        iv_action  TYPE zgsdecm0110
      EXPORTING
        ev_message TYPE string
        ev_status  TYPE text10.
ENDCLASS.

CLASS lsc_zi_entity01 IMPLEMENTATION.

  METHOD save_history.
    DATA: ls_history TYPE ztgsmm0110h.
    CLEAR: ls_history, ev_status, ev_message.

    TRY.
        " History 레코드 생성
        MOVE-CORRESPONDING is_entity TO ls_history.
        ls_history-id = cl_system_uuid=>create_uuid_x16_static( ).
        ls_history-refhead = is_entity-id.
        ls_history-action = iv_action.

      CATCH cx_uuid_error INTO DATA(lo_error).
        ev_message = 'GUID Create Error'.
        ev_status = 'F'.
    ENDTRY.

    CHECK ev_status IS INITIAL.

    " History 테이블에 저장
    INSERT ztgsmm0110h FROM @ls_history.
    IF sy-subrc = 0.
      ev_message = '히스토리 데이터 저장 성공'.
      ev_status = 'S'.
    ELSE.
      ev_message = '히스토리 데이터 저장 실패'.
      ev_status = 'F'.
    ENDIF.
  ENDMETHOD.

  METHOD save_modified.
    " ==========================================
    " CREATE 처리
    " ==========================================
    IF create-entity IS NOT INITIAL.
      DATA lt_entity TYPE TABLE OF ztgsmm0110.
      CLEAR: lt_entity, lt_entity[].

      " CDS 필드명 -> 테이블 필드명 매핑
      LOOP AT create-entity INTO DATA(ls_create).
        APPEND INITIAL LINE TO lt_entity ASSIGNING FIELD-SYMBOL(<fs_entity>).
        MOVE-CORRESPONDING ls_create TO <fs_entity>.
        <fs_entity>-id = ls_create-Id.
        <fs_entity>-field1 = ls_create-Field1.
        <fs_entity>-field2 = ls_create-Field2.
        <fs_entity>-created_at = ls_create-CreatedAt.
        <fs_entity>-created_by = ls_create-CreatedBy.
        <fs_entity>-last_changed_at = ls_create-LastChangedAt.
        <fs_entity>-last_changed_by = ls_create-LastChangedBy.
      ENDLOOP.

      " 원본 테이블에 INSERT
      INSERT ztgsmm0110 FROM TABLE @lt_entity.

      " History에 CREATE 기록
      LOOP AT lt_entity INTO DATA(ls_entity_c).
        save_history(
          EXPORTING
            is_entity = ls_entity_c
            iv_action = 'C'
          IMPORTING
            ev_message = DATA(lv_message_c)
            ev_status = DATA(lv_status_c)
        ).
      ENDLOOP.
    ENDIF.

    " ==========================================
    " UPDATE 처리
    " ==========================================
    IF update-entity IS NOT INITIAL.
      LOOP AT update-entity INTO DATA(ls_update).
        " 원본 데이터 조회
        SELECT SINGLE * FROM ztgsmm0110
          WHERE id = @ls_update-Id
          INTO @DATA(ls_entity_u).

        " %control 체크하여 변경된 필드만 업데이트
        IF ls_update-%control-Field1 = if_abap_behv=>mk-on.
          ls_entity_u-field1 = ls_update-Field1.
        ENDIF.
        IF ls_update-%control-Field2 = if_abap_behv=>mk-on.
          ls_entity_u-field2 = ls_update-Field2.
        ENDIF.

        " 원본 테이블 UPDATE
        MODIFY ztgsmm0110 FROM @ls_entity_u.

        " History에 UPDATE 기록
        save_history(
          EXPORTING
            is_entity = ls_entity_u
            iv_action = 'U'
          IMPORTING
            ev_message = DATA(lv_message_u)
            ev_status = DATA(lv_status_u)
        ).
      ENDLOOP.
    ENDIF.

    " ==========================================
    " DELETE 처리
    " ==========================================
    IF delete-entity IS NOT INITIAL.
      LOOP AT delete-entity INTO DATA(ls_delete).
        " 원본 데이터 조회
        SELECT SINGLE * FROM ztgsmm0110
          WHERE id = @ls_delete-Id
          INTO @DATA(ls_entity_d).

        " Soft Delete (delete_flag 사용하는 경우)
        ls_entity_d-delete_flag = abap_true.
        MODIFY ztgsmm0110 FROM @ls_entity_d.

        " Hard Delete (실제 삭제하는 경우)
        " DELETE FROM ztgsmm0110 WHERE id = @ls_delete-Id.

        " History에 DELETE 기록
        save_history(
          EXPORTING
            is_entity = ls_entity_d
            iv_action = 'D'
          IMPORTING
            ev_message = DATA(lv_message_d)
            ev_status = DATA(lv_status_d)
        ).
      ENDLOOP.
    ENDIF.
  ENDMETHOD.

  METHOD cleanup_finalize.
    " Cleanup logic if needed
  ENDMETHOD.

ENDCLASS.
```

## Key Patterns

### 1. History Table 명명 규칙
- **원본 테이블**: `ztgs[모듈][일련번호]` (예: ztgsmm0110)
- **History 테이블**: `ztgs[모듈][일련번호]h` (예: ztgsmm0110h)

### 2. 필수 History 필드
- `refhead`: 원본 레코드 ID (sysuuid_x16)
- `action`: 작업 유형 (C=Create, U=Update, D=Delete)

### 3. Action 도메인 타입
```cds
// zgsdecm0110 도메인 정의
@EndUserText.label: 'Action Type'
define type zgsdecm0110 : abap.char(1);
// 허용값: C, U, D
```

### 4. Soft Delete vs Hard Delete
- **Soft Delete**: `delete_flag` 필드를 'X'로 설정
- **Hard Delete**: 실제로 레코드 삭제
- 회사 패턴은 주로 Soft Delete 사용

### 5. %control 체크 패턴
```abap
IF ls_update-%control-FieldName = if_abap_behv=>mk-on.
  ls_entity-fieldname = ls_update-FieldName.
ENDIF.
```

## Implementation Checklist

새로운 History 패턴 구현 시:

- [ ] 원본 테이블에 `delete_flag` 필드 추가 (Soft Delete 사용 시)
- [ ] History 테이블 생성 (원본명 + h)
- [ ] History 테이블에 `refhead`, `action` 필드 추가
- [ ] Interface View에 History Association 추가
- [ ] History Interface View 생성
- [ ] Behavior Definition에 `with unmanaged save` 또는 `with additional save` 설정
- [ ] Behavior Saver 클래스 구현
- [ ] `save_history` private method 구현
- [ ] `save_modified`에서 CREATE/UPDATE/DELETE 처리
- [ ] 모든 CUD 작업 후 History 저장 호출

## Error Handling

### History 저장 실패 처리
```abap
IF ev_status = 'F'.
  " 로그 기록 또는 Exception 발생
  " 회사 패턴에서는 주로 조용히 실패 (Silent Fail)
  " 원본 데이터는 이미 저장되었으므로
ENDIF.
```

## Best Practices

1. **History는 읽기 전용**: History 테이블은 직접 수정하지 않음
2. **모든 CUD 작업 추적**: 누락 없이 모든 변경 이력 저장
3. **Timestamp 기록**: History 레코드에도 생성/수정 타임스탬프 저장
4. **Action 코드 일관성**: C/U/D 코드를 일관되게 사용
5. **Error Handling**: History 저장 실패 시에도 원본 작업은 계속 진행

## Example Usage

사용자: "ZI_BUDGET_001 엔티티에 History 추적 기능을 추가해주세요"

Assistant should:
1. ztbudg001h History 테이블 생성
2. ZI_BUDGET_001_H01 History View 생성
3. ZI_BUDGET_001에 _History Association 추가
4. Behavior Definition에 `with unmanaged save` 추가
5. lsc_zi_budget_001 Saver 클래스 구현
6. save_modified에서 CUD 처리 및 History 저장

## Important Notes

- History 테이블은 원본 테이블과 동일한 비즈니스 필드를 포함해야 함
- `refhead`는 원본 레코드의 ID를 참조
- History 레코드의 `id`는 독립적인 UUID (원본 id와 다름)
- Saver 클래스는 managed behavior에서만 동작
- `with unmanaged save`는 전체 저장 로직을 직접 구현
- `with additional save`는 표준 저장 + 추가 로직 실행
