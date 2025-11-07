---
name: GS RAP Advanced Validation
description: Implement advanced validation patterns including regex validation, duplicate checks, state area management, and message class integration for comprehensive data integrity.
---

# GS RAP Advanced Validation Skill

이 스킬은 회사의 고급 Validation 패턴을 구현합니다. Regex 검증, 중복 체크, State Area 관리, Message Class 활용을 통해 데이터 무결성을 보장합니다.

## When to Use

- 숫자, 이메일, 패턴 등 형식 검증이 필요할 때
- 중복 데이터 방지가 필요할 때
- 복잡한 비즈니스 규칙 검증
- 사용자 친화적 에러 메시지 제공
- State Area로 여러 검증 결과 분리

## Pattern Components

### 1. Validation Definition (BDEF)

**Basic Pattern:**
```abap
managed implementation in class zbp_i_entity unique;
strict ( 2 );
with draft;

define behavior for ZI_Entity alias Entity
with unmanaged save
draft table ztable_d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LastChangedAt
{
  create;
  update;
  delete;

  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;

  // Validation on save
  validation beforesave on save {
    create;
  }

  // Draft Prepare
  draft determine action Prepare {
    validation beforesave;
  }

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
}
```

### 2. Validation Handler Pattern

**Complete Implementation:**
```abap
CLASS lhc_entity DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR entity RESULT result.

    METHODS beforesave FOR VALIDATE ON SAVE
      IMPORTING keys FOR entity~beforesave.

    METHODS get_instance_features FOR INSTANCE FEATURES
      IMPORTING keys REQUEST requested_authorizations FOR entity RESULT result.
ENDCLASS.

CLASS lhc_entity IMPLEMENTATION.

  METHOD get_instance_authorizations.
    " Authorization logic
  ENDMETHOD.

  METHOD get_instance_features.
    " Instance features logic
  ENDMETHOD.

  METHOD beforesave.
    " 메시지 초기화
    APPEND VALUE #(
      %create = if_abap_behv=>mk-on
      %element-field1 = if_abap_behv=>mk-on
      %is_draft = if_abap_behv=>mk-on
      id = keys[ 1 ]-id
      %state_area = if_abap_behv=>state_area_all
    ) TO reported-entity.

    DATA: lv_error TYPE abap_boolean.

    " 엔티티 데이터 읽기
    READ ENTITIES OF zi_entity IN LOCAL MODE
      ENTITY entity
        ALL FIELDS WITH CORRESPONDING #( keys )
      RESULT DATA(lt_entity)
      FAILED DATA(lt_failed)
      REPORTED DATA(lt_reported).

    "==========================================
    " 1. Regex Validation (숫자만 허용)
    "==========================================
    SELECT field1
      FROM @lt_entity AS lt_check
      INTO TABLE @DATA(lt_checktype).

    DATA: lr_matcher TYPE REF TO cl_abap_matcher,
          lv_success TYPE abap_boolean.

    DATA(lv_pattern) = '[0-9]+'.

    LOOP AT lt_checktype INTO DATA(ls_checktype).
      lr_matcher = cl_abap_matcher=>create_pcre(
        pattern = lv_pattern
        text    = ls_checktype-field1
      ).
      lv_success = lr_matcher->match( ).

      IF lv_success NE 'X'.
        lv_error = abap_true.
        APPEND VALUE #(
          %is_draft = if_abap_behv=>mk-on
          %create = if_abap_behv=>mk-on
          id = keys[ 1 ]-id
          %element-field1 = if_abap_behv=>mk-on
          %state_area = '01'
          %msg = new_message(
            id       = 'ZMCGSCO0010'
            number   = '005'
            severity = if_abap_behv_message=>severity-error
          )
        ) TO reported-entity.
      ENDIF.
    ENDLOOP.

    "==========================================
    " 2. Duplicate Check (중복값 체크)
    "==========================================
    SELECT field1
      FROM ztable
      WHERE field1 IN ( SELECT field1
                        FROM @lt_entity AS lt_checkdata )
        AND delete_flag = ''
      INTO TABLE @DATA(lt_check).

    IF sy-subrc = 0.
      lv_error = abap_true.
      LOOP AT lt_check INTO DATA(ls_check).
        APPEND VALUE #(
          %create = if_abap_behv=>mk-on
          %element-field1 = if_abap_behv=>mk-on
          %is_draft = if_abap_behv=>mk-on
          id = keys[ 1 ]-id
          %state_area = '01'
          %msg = new_message(
            id       = 'ZMCGSCO0010'
            number   = '001'
            v1       = ls_check-field1
            severity = if_abap_behv_message=>severity-error
          )
        ) TO reported-entity.
      ENDLOOP.
    ENDIF.

    "==========================================
    " 3. Failed 처리
    "==========================================
    IF lv_error = abap_true.
      LOOP AT keys INTO DATA(ls_key).
        APPEND VALUE #(
          %create = if_abap_behv=>mk-on
          %fail-cause = if_abap_behv=>cause-conflict
          id = ls_key-id
        ) TO failed-entity.
      ENDLOOP.
    ENDIF.

  ENDMETHOD.

ENDCLASS.
```

## Validation Patterns

### 1. Regex Validation (형식 검증)

**숫자만 허용:**
```abap
DATA: lr_matcher TYPE REF TO cl_abap_matcher,
      lv_success TYPE abap_boolean.

DATA(lv_pattern) = '[0-9]+'.

lr_matcher = cl_abap_matcher=>create_pcre(
  pattern = lv_pattern
  text    = ls_entity-field1
).
lv_success = lr_matcher->match( ).

IF lv_success NE 'X'.
  " Error handling
ENDIF.
```

**이메일 형식:**
```abap
DATA(lv_email_pattern) = '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'.
```

**전화번호 (한국):**
```abap
DATA(lv_phone_pattern) = '^01[0-9]-\d{4}-\d{4}$'.
```

**영문+숫자만:**
```abap
DATA(lv_alphanumeric_pattern) = '^[a-zA-Z0-9]+$'.
```

**날짜 형식 (YYYYMMDD):**
```abap
DATA(lv_date_pattern) = '^\d{8}$'.
```

### 2. Duplicate Check (중복 검증)

**단일 필드 중복:**
```abap
SELECT field1
  FROM ztable
  WHERE field1 IN ( SELECT field1
                    FROM @lt_entity AS lt_checkdata )
    AND delete_flag = ''
  INTO TABLE @DATA(lt_check).

IF sy-subrc = 0.
  lv_error = abap_true.
  " Error reporting
ENDIF.
```

**복합 키 중복:**
```abap
SELECT field1, field2
  FROM ztable
  WHERE EXISTS ( SELECT field1, field2
                 FROM @lt_entity AS lt_checkdata
                 WHERE lt_checkdata~field1 = ztable~field1
                   AND lt_checkdata~field2 = ztable~field2 )
    AND delete_flag = ''
  INTO TABLE @DATA(lt_check).
```

**자기 자신 제외 중복 체크 (Update 시):**
```abap
SELECT field1
  FROM ztable
  WHERE field1 = @ls_entity-field1
    AND id <> @ls_entity-id
    AND delete_flag = ''
  INTO @DATA(ls_duplicate).

IF sy-subrc = 0.
  " Duplicate found
ENDIF.
```

### 3. Mandatory Field Check

```abap
LOOP AT lt_entity INTO DATA(ls_entity).
  IF ls_entity-field1 IS INITIAL.
    lv_error = abap_true.
    APPEND VALUE #(
      %tky = ls_entity-%tky
      %element-field1 = if_abap_behv=>mk-on
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text     = 'Field1은 필수입니다.'
      )
    ) TO reported-entity.

    APPEND VALUE #(
      %tky = ls_entity-%tky
    ) TO failed-entity.
  ENDIF.
ENDLOOP.
```

### 4. Range Validation

```abap
IF ls_entity-amount < 0 OR ls_entity-amount > 999999.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %element-amount = if_abap_behv=>mk-on
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text     = '금액은 0 ~ 999,999 사이여야 합니다.'
    )
  ) TO reported-entity.
ENDIF.
```

### 5. Date Validation

```abap
IF ls_entity-valid_from > ls_entity-valid_to.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %element-valid_from = if_abap_behv=>mk-on
    %element-valid_to = if_abap_behv=>mk-on
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text     = '시작일은 종료일보다 이전이어야 합니다.'
    )
  ) TO reported-entity.
ENDIF.
```

### 6. Foreign Key Validation

```abap
SELECT SINGLE id
  FROM zi_parent
  WHERE id = @ls_entity-parent_id
  INTO @DATA(lv_parent_id).

IF sy-subrc <> 0.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %element-parent_id = if_abap_behv=>mk-on
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text     = '존재하지 않는 상위 코드입니다.'
    )
  ) TO reported-entity.
ENDIF.
```

## State Area Pattern

**State Area로 검증 그룹 분리:**
```abap
" State Area '01': 형식 검증
APPEND VALUE #(
  %tky = ls_entity-%tky
  %state_area = '01'
  %msg = new_message(
    id       = 'ZMCGSCO0010'
    number   = '005'
    severity = if_abap_behv_message=>severity-error
  )
) TO reported-entity.

" State Area '02': 중복 검증
APPEND VALUE #(
  %tky = ls_entity-%tky
  %state_area = '02'
  %msg = new_message(
    id       = 'ZMCGSCO0010'
    number   = '001'
    v1       = ls_check-field1
    severity = if_abap_behv_message=>severity-error
  )
) TO reported-entity.

" State Area 'ALL': 전체 초기화
APPEND VALUE #(
  %tky = ls_entity-%tky
  %state_area = if_abap_behv=>state_area_all
) TO reported-entity.
```

## Message Class Pattern

**회사 표준 Message Class: ZMCGSCO0010**

**메시지 번호:**
- 001: 중복 에러 ("{0}는 이미 존재합니다")
- 002: 중복 에러 ("{0}는 이미 존재합니다")
- 003: 중복 에러 ("{0}는 이미 존재합니다")
- 004: 중복 에러 ("{0}는 이미 존재합니다")
- 005: 형식 에러 ("숫자만 입력 가능합니다")

**사용 예:**
```abap
%msg = new_message(
  id       = 'ZMCGSCO0010'
  number   = '001'
  v1       = ls_check-matvaluationclass  " 변수 전달
  severity = if_abap_behv_message=>severity-error
)
```

**동적 텍스트:**
```abap
%msg = new_message_with_text(
  severity = if_abap_behv_message=>severity-error
  text     = |{ ls_entity-field1 }는 이미 존재합니다.|
)
```

## Reported Structure Pattern

**완전한 Reported 구조:**
```abap
APPEND VALUE #(
  %tky                = ls_entity-%tky           " Technical Key
  %create             = if_abap_behv=>mk-on      " Create operation
  %is_draft           = if_abap_behv=>mk-on      " Draft mode
  id                  = ls_entity-id             " Entity ID
  %element-field1     = if_abap_behv=>mk-on      " Mark field
  %state_area         = '01'                     " State area
  %msg                = lv_message               " Message object
) TO reported-entity.
```

**Failed 구조:**
```abap
APPEND VALUE #(
  %tky                = ls_entity-%tky
  %create             = if_abap_behv=>mk-on
  %fail-cause         = if_abap_behv=>cause-conflict
  id                  = ls_entity-id
) TO failed-entity.
```

## Complete Example

**G/L Account Master Validation:**
```abap
METHOD beforesave.
  " 메시지 초기화
  APPEND VALUE #(
    %create = if_abap_behv=>mk-on
    %element-matvaluationclass = if_abap_behv=>mk-on
    %is_draft = if_abap_behv=>mk-on
    id = keys[ 1 ]-id
    %state_area = if_abap_behv=>state_area_all
  ) TO reported-glvcmaster.

  DATA: lv_error TYPE abap_boolean.

  " 데이터 읽기
  READ ENTITIES OF zi_glmtvaluationclass_master IN LOCAL MODE
    ENTITY glvcmaster
      ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_glvcmaster)
    FAILED DATA(lt_failed)
    REPORTED DATA(lt_reported).

  "==========================================
  " 1. GL계정 형식 검증 (숫자만)
  "==========================================
  SELECT glaccount, matvaluationclass
    FROM @lt_glvcmaster AS lt_check
    INTO TABLE @DATA(lt_checktype).

  DATA: lr_matcher TYPE REF TO cl_abap_matcher,
        lv_success TYPE abap_boolean.

  DATA(lv_pattern) = '[0-9]+'.

  LOOP AT lt_checktype INTO DATA(ls_checktype).
    lr_matcher = cl_abap_matcher=>create_pcre(
      pattern = lv_pattern
      text    = ls_checktype-glaccount
    ).
    lv_success = lr_matcher->match( ).

    IF lv_success NE 'X'.
      lv_error = abap_true.
      APPEND VALUE #(
        %is_draft = if_abap_behv=>mk-on
        %create = if_abap_behv=>mk-on
        id = keys[ 1 ]-id
        %element-glaccount = if_abap_behv=>mk-on
        %state_area = '01'
        %msg = new_message(
          id       = 'ZMCGSCO0010'
          number   = '005'
          severity = if_abap_behv_message=>severity-error
        )
      ) TO reported-glvcmaster.
    ENDIF.
  ENDLOOP.

  "==========================================
  " 2. 평가클래스 중복값 체크
  "==========================================
  SELECT glaccount, matvaluationclass
    FROM ztgsco0010 AS main
    WHERE EXISTS ( SELECT glaccount, matvaluationclass
                   FROM @lt_glvcmaster AS lt_checkdata
                   WHERE lt_checkdata~matvaluationclass = main~matvaluationclass )
      AND delete_flag = ''
    INTO TABLE @DATA(lt_check).

  IF sy-subrc = 0.
    lv_error = abap_true.
    LOOP AT lt_check INTO DATA(ls_check).
      APPEND VALUE #(
        %create = if_abap_behv=>mk-on
        %element-matvaluationclass = if_abap_behv=>mk-on
        %is_draft = if_abap_behv=>mk-on
        id = keys[ 1 ]-id
        %state_area = '01'
        %msg = new_message(
          id       = 'ZMCGSCO0010'
          number   = '001'
          v1       = ls_check-matvaluationclass
          severity = if_abap_behv_message=>severity-error
        )
      ) TO reported-glvcmaster.
    ENDLOOP.
  ENDIF.

  "==========================================
  " 3. Failed 처리
  "==========================================
  IF lv_error = abap_true.
    LOOP AT keys INTO DATA(ls_key).
      APPEND VALUE #(
        %create = if_abap_behv=>mk-on
        %fail-cause = if_abap_behv=>cause-conflict
        id = ls_key-id
      ) TO failed-glvcmaster.
    ENDLOOP.
  ENDIF.

ENDMETHOD.
```

## Best Practices

### 1. Message 초기화
항상 메서드 시작 시 메시지 초기화:
```abap
APPEND VALUE #(
  %state_area = if_abap_behv=>state_area_all
) TO reported-entity.
```

### 2. Error Flag 사용
```abap
DATA: lv_error TYPE abap_boolean.
```

### 3. 검증 순서
1. 형식 검증 (Regex)
2. 필수 필드 검증
3. 중복 검증
4. 비즈니스 규칙 검증
5. Foreign Key 검증

### 4. Failed 처리
에러 발생 시 반드시 failed 테이블에 추가:
```abap
IF lv_error = abap_true.
  APPEND VALUE #( %tky = ... ) TO failed-entity.
ENDIF.
```

### 5. 필드 마킹
에러 필드를 명확히 표시:
```abap
%element-field1 = if_abap_behv=>mk-on
```

## Common Regex Patterns

| 검증 대상 | Pattern |
|-----------|---------|
| 숫자만 | `[0-9]+` |
| 영문만 | `[a-zA-Z]+` |
| 영문+숫자 | `^[a-zA-Z0-9]+$` |
| 이메일 | `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$` |
| 전화번호 (한국) | `^01[0-9]-\d{4}-\d{4}$` |
| 날짜 (YYYYMMDD) | `^\d{8}$` |
| URL | `^https?://[^\s]+$` |

## Implementation Checklist

Advanced Validation 구현 체크리스트:

- [ ] BDEF에 `validation beforesave on save` 추가
- [ ] `draft determine action Prepare` 설정
- [ ] Handler class에 `beforesave` 메서드 추가
- [ ] 메시지 초기화 (state_area_all)
- [ ] lv_error 플래그 선언
- [ ] READ ENTITIES로 데이터 조회
- [ ] Regex 검증 구현 (필요 시)
- [ ] 중복 체크 구현
- [ ] 비즈니스 규칙 검증
- [ ] reported 테이블에 에러 추가
  - [ ] %element 마킹
  - [ ] %state_area 설정
  - [ ] %msg 메시지 추가
- [ ] failed 테이블에 키 추가
- [ ] Message Class 활용 (ZMCGSCO0010)

## Testing

### F9 Preview 테스트:
1. 잘못된 형식 입력 → 에러 확인
2. 중복 데이터 입력 → 에러 확인
3. 올바른 데이터 입력 → 성공 확인

### Debug 포인트:
- `beforesave` 메서드 시작
- Regex match 결과
- 중복 체크 결과
- `IF lv_error = abap_true` 분기

## Important Notes

- **beforesave는 create에서만** 실행 (회사 패턴)
- Update validation은 별도 구현 필요 시 추가
- Regex 성능 주의 (대량 데이터 시)
- State Area로 검증 그룹 분리
- Message Class 재사용 (ZMCGSCO0010)
- 사용자 친화적 에러 메시지 작성
- %element로 에러 필드 명확히 표시
- Failed 테이블 반드시 채우기
