---
name: GS RAP Instance Features
description: Implement dynamic field control using instance features to make key fields readonly after save, enable/disable actions conditionally, and control field editability based on data state.
---

# GS RAP Instance Features Skill

이 스킬은 회사의 Instance Features 패턴을 구현합니다. 데이터 상태에 따라 필드와 액션을 동적으로 제어하여 사용자 실수를 방지합니다.

## When to Use

- Key 필드를 저장 후 readonly로 만들어야 할 때
- 데이터 상태에 따라 필드 편집 가능 여부를 제어할 때
- 특정 조건에서만 액션을 활성화해야 할 때
- 비즈니스 로직에 따른 동적 UI 제어가 필요할 때
- 회사 표준 패턴으로 key 필드 보호 시

## Pattern Components

### 1. BDEF Pattern

**Field with Instance Features:**
```abap
managed implementation in class zbp_i_glmtvaluationclass_maste unique;
strict ( 2 );
with draft;

define behavior for ZI_GLMtValuationClass_Master alias GLVCMaster
with unmanaged save
draft table ztgsco0010d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LastChangedAt
{
  create;
  update;
  delete;

  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;

  // Instance Features 필드
  field ( features : instance ) Matvaluationclass;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare { validation beforesave; }

  validation beforesave on save { create; }
}
```

### 2. Handler Implementation Pattern

**get_instance_features Method:**
```abap
CLASS lhc_glmaster DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR glvcmaster RESULT result.

    METHODS beforesave FOR VALIDATE ON SAVE
      IMPORTING keys FOR glvcmaster~beforesave.

    " Instance Features 메서드
    METHODS get_instance_features FOR INSTANCE FEATURES
      IMPORTING keys REQUEST requested_authorizations FOR glvcmaster RESULT result.
ENDCLASS.

CLASS lhc_glmaster IMPLEMENTATION.

  METHOD get_instance_features.
    " 결과 행
    DATA result_line LIKE LINE OF result.

    " 활성 인스턴스를 조회할 키 테이블 (활성 인스턴스 = 저장된 데이터)
    DATA keys_of_active_instances TYPE TABLE FOR INSTANCE FEATURES KEY zi_glmtvaluationclass_master.

    " 입력 파라미터 처리
    LOOP AT keys INTO DATA(key).
      CLEAR keys_of_active_instances.
      APPEND INITIAL LINE TO keys_of_active_instances.

      " %tky(technical key) 복사
      keys_of_active_instances[ 1 ]-%tky = key-%tky.

      " 드래프트가 아닌 (저장된 값)으로 설정
      keys_of_active_instances[ 1 ]-%is_draft = if_abap_behv=>mk-off.
      result_line-%tky = key-%tky.

      " 저장된 값을 조회
      READ ENTITIES OF zi_glmtvaluationclass_master IN LOCAL MODE
            ENTITY glvcmaster
              FIELDS ( matvaluationclass )
              WITH CORRESPONDING #( keys_of_active_instances )
            RESULT DATA(active_entity).

      " 활성 인스턴스가 존재하면 readonly로 바꿈
      IF active_entity IS NOT INITIAL.
        result_line-%features-%field-matvaluationclass = if_abap_behv=>fc-f-read_only.
      ELSE.
        result_line-%features-%field-matvaluationclass = if_abap_behv=>fc-f-unrestricted.
      ENDIF.

      APPEND result_line TO result.
    ENDLOOP.
  ENDMETHOD.

ENDCLASS.
```

### 3. Feature Control Constants

**if_abap_behv 상수:**
```abap
" Field Control
if_abap_behv=>fc-f-read_only        " 읽기 전용
if_abap_behv=>fc-f-unrestricted     " 제한 없음
if_abap_behv=>fc-f-mandatory        " 필수

" Action Control
if_abap_behv=>fc-o-enabled          " 활성화
if_abap_behv=>fc-o-disabled         " 비활성화

" Draft Control
if_abap_behv=>mk-on                 " Draft
if_abap_behv=>mk-off                " Active
```

### 4. Multiple Fields Control

**여러 필드 동시 제어:**
```abap
METHOD get_instance_features.
  DATA result_line LIKE LINE OF result.
  DATA keys_of_active_instances TYPE TABLE FOR INSTANCE FEATURES KEY zi_entity.

  LOOP AT keys INTO DATA(key).
    CLEAR keys_of_active_instances.
    APPEND INITIAL LINE TO keys_of_active_instances.
    keys_of_active_instances[ 1 ]-%tky = key-%tky.
    keys_of_active_instances[ 1 ]-%is_draft = if_abap_behv=>mk-off.
    result_line-%tky = key-%tky.

    " 저장된 데이터 조회
    READ ENTITIES OF zi_entity IN LOCAL MODE
          ENTITY entity
            FIELDS ( field1 field2 is_system )
            WITH CORRESPONDING #( keys_of_active_instances )
          RESULT DATA(active_entity).

    IF active_entity IS NOT INITIAL.
      " Field1: 항상 readonly (저장 후)
      result_line-%features-%field-field1 = if_abap_behv=>fc-f-read_only.

      " Field2: 시스템 코드이면 readonly, 아니면 편집 가능
      IF active_entity[ 1 ]-is_system = abap_true.
        result_line-%features-%field-field2 = if_abap_behv=>fc-f-read_only.
      ELSE.
        result_line-%features-%field-field2 = if_abap_behv=>fc-f-unrestricted.
      ENDIF.
    ELSE.
      " 신규 생성: 모두 편집 가능
      result_line-%features-%field-field1 = if_abap_behv=>fc-f-unrestricted.
      result_line-%features-%field-field2 = if_abap_behv=>fc-f-unrestricted.
    ENDIF.

    APPEND result_line TO result.
  ENDLOOP.
ENDMETHOD.
```

### 5. Action Control Pattern

**액션 동적 제어:**
```abap
define behavior for ZI_Entity alias Entity
{
  create;
  update;
  delete;

  // Feature-controlled actions
  action ( features : instance ) approve result [1] $self;
  action ( features : instance ) reject result [1] $self;
}
```

**Implementation:**
```abap
METHOD get_instance_features.
  DATA result_line LIKE LINE OF result.

  LOOP AT keys INTO DATA(key).
    result_line-%tky = key-%tky.

    " 데이터 조회
    READ ENTITIES OF zi_entity IN LOCAL MODE
          ENTITY entity
            FIELDS ( status )
            WITH VALUE #( ( %tky = key-%tky ) )
          RESULT DATA(entities).

    IF entities[ 1 ]-status = 'PENDING'.
      " Pending 상태: Approve/Reject 가능
      result_line-%features-%action-approve = if_abap_behv=>fc-o-enabled.
      result_line-%features-%action-reject = if_abap_behv=>fc-o-enabled.
    ELSE.
      " 다른 상태: Approve/Reject 불가
      result_line-%features-%action-approve = if_abap_behv=>fc-o-disabled.
      result_line-%features-%action-reject = if_abap_behv=>fc-o-disabled.
    ENDIF.

    APPEND result_line TO result.
  ENDLOOP.
ENDMETHOD.
```

### 6. Key Field Protection Pattern

회사 표준: **생성 시에는 입력 가능, 저장 후에는 readonly**

**3가지 구현 방법:**

#### A. Instance Features (권장)
```abap
field ( features : instance ) Goodsmovementtype;
```

**장점:**
- 동적 제어 가능
- 비즈니스 로직 적용 가능
- 조건부 readonly

#### B. Readonly Update (간단한 경우)
```abap
field ( readonly : update ) Goodsmovementtype;
```

**장점:**
- 구현 간단
- get_instance_features 불필요

**단점:**
- Create는 가능, Update만 readonly
- 조건부 제어 불가

#### C. Static Readonly (완전 잠금)
```abap
field ( readonly ) Goodsmovementtype;
```

**사용 시나리오:**
- ID 필드
- Stamp 필드
- 시스템 생성 필드

## Complete Example

**타계정출고 이동유형 Master:**

**1. BDEF:**
```abap
managed implementation in class zbp_i_externalaccounttransfero unique;
strict ( 2 );
with draft;

define behavior for ZI_ExternalAccountTransferOut alias ExtAcctMaster
with unmanaged save
draft table ztgsco0040d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LastChangedAt
{
  create;
  update;
  delete;

  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;

  // Instance Features: 저장 후 readonly
  field ( features : instance ) Goodsmovementtype;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare { validation beforesave; }

  validation beforesave on save {create;}
}
```

**2. Handler Implementation:**
```abap
CLASS lhc_extacctmaster DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR extacctmaster RESULT result.

    METHODS beforesave FOR VALIDATE ON SAVE
      IMPORTING keys FOR extacctmaster~beforesave.

    " Instance Features
    METHODS get_instance_features FOR INSTANCE FEATURES
      IMPORTING keys REQUEST requested_authorizations FOR extacctmaster RESULT result.
ENDCLASS.

CLASS lhc_extacctmaster IMPLEMENTATION.

  METHOD get_instance_authorizations.
    " Authorization logic
  ENDMETHOD.

  METHOD get_instance_features.
    " 결과 행
    DATA result_line LIKE LINE OF result.

    " 활성 인스턴스를 조회할 키 테이블
    DATA keys_of_active_instances TYPE TABLE FOR INSTANCE FEATURES KEY zi_externalaccounttransferout.

    " 입력 파라미터 처리
    LOOP AT keys INTO DATA(key).
      CLEAR keys_of_active_instances.
      APPEND INITIAL LINE TO keys_of_active_instances.

      " %tky(technical key) 복사
      keys_of_active_instances[ 1 ]-%tky = key-%tky.

      " 드래프트가 아닌 (저장된 값)으로 설정
      keys_of_active_instances[ 1 ]-%is_draft = if_abap_behv=>mk-off.
      result_line-%tky = key-%tky.

      " 저장된 값을 조회
      READ ENTITIES OF zi_externalaccounttransferout IN LOCAL MODE
            ENTITY extacctmaster
              FIELDS ( goodsmovementtype )
              WITH CORRESPONDING #( keys_of_active_instances )
            RESULT DATA(active_entity).

      " 활성 인스턴스가 존재하면 readonly로 바꿈
      IF active_entity IS NOT INITIAL.
        result_line-%features-%field-goodsmovementtype = if_abap_behv=>fc-f-read_only.
      ELSE.
        result_line-%features-%field-goodsmovementtype = if_abap_behv=>fc-f-unrestricted.
      ENDIF.

      APPEND result_line TO result.
    ENDLOOP.
  ENDMETHOD.

  METHOD beforesave.
    " Validation logic
  ENDMETHOD.

ENDCLASS.
```

## Advanced Patterns

### 1. 상태 기반 제어

```abap
METHOD get_instance_features.
  LOOP AT keys INTO DATA(key).
    result_line-%tky = key-%tky.

    READ ENTITIES OF zi_document IN LOCAL MODE
          ENTITY document
            FIELDS ( status approval_level )
            WITH VALUE #( ( %tky = key-%tky ) )
          RESULT DATA(documents).

    CASE documents[ 1 ]-status.
      WHEN 'DRAFT'.
        " Draft: 모든 필드 편집 가능
        result_line-%features-%field-field1 = if_abap_behv=>fc-f-unrestricted.
        result_line-%features-%field-field2 = if_abap_behv=>fc-f-unrestricted.

      WHEN 'PENDING'.
        " Pending: 일부 필드만 편집 가능
        result_line-%features-%field-field1 = if_abap_behv=>fc-f-read_only.
        result_line-%features-%field-field2 = if_abap_behv=>fc-f-unrestricted.

      WHEN 'APPROVED'.
        " Approved: 모두 readonly
        result_line-%features-%field-field1 = if_abap_behv=>fc-f-read_only.
        result_line-%features-%field-field2 = if_abap_behv=>fc-f-read_only.
    ENDCASE.

    APPEND result_line TO result.
  ENDLOOP.
ENDMETHOD.
```

### 2. 권한 기반 제어

```abap
METHOD get_instance_features.
  LOOP AT keys INTO DATA(key).
    result_line-%tky = key-%tky.

    " 현재 사용자 조회
    DATA(current_user) = cl_abap_context_info=>get_user_technical_name( ).

    READ ENTITIES OF zi_entity IN LOCAL MODE
          ENTITY entity
            FIELDS ( created_by )
            WITH VALUE #( ( %tky = key-%tky ) )
          RESULT DATA(entities).

    " 본인이 생성한 데이터만 편집 가능
    IF entities[ 1 ]-created_by = current_user.
      result_line-%features-%field-field1 = if_abap_behv=>fc-f-unrestricted.
    ELSE.
      result_line-%features-%field-field1 = if_abap_behv=>fc-f-read_only.
    ENDIF.

    APPEND result_line TO result.
  ENDLOOP.
ENDMETHOD.
```

### 3. 날짜 기반 제어

```abap
METHOD get_instance_features.
  DATA(today) = cl_abap_context_info=>get_system_date( ).

  LOOP AT keys INTO DATA(key).
    result_line-%tky = key-%tky.

    READ ENTITIES OF zi_entity IN LOCAL MODE
          ENTITY entity
            FIELDS ( valid_from valid_to )
            WITH VALUE #( ( %tky = key-%tky ) )
          RESULT DATA(entities).

    " 유효 기간 내에만 편집 가능
    IF today BETWEEN entities[ 1 ]-valid_from AND entities[ 1 ]-valid_to.
      result_line-%features-%field-field1 = if_abap_behv=>fc-f-unrestricted.
    ELSE.
      result_line-%features-%field-field1 = if_abap_behv=>fc-f-read_only.
    ENDIF.

    APPEND result_line TO result.
  ENDLOOP.
ENDMETHOD.
```

## Best Practices

### 1. Draft vs Active 구분
항상 `%is_draft = if_abap_behv=>mk-off`로 Active 데이터 조회:
```abap
keys_of_active_instances[ 1 ]-%is_draft = if_abap_behv=>mk-off.
```

### 2. Performance
필요한 필드만 조회:
```abap
READ ENTITIES ... FIELDS ( field1 field2 ) ...
```

### 3. Error Handling
Active entity 존재 여부 체크:
```abap
IF active_entity IS NOT INITIAL.
  " 저장된 데이터
ELSE.
  " 신규 데이터
ENDIF.
```

### 4. Default Values
명시적으로 기본값 설정:
```abap
ELSE.
  result_line-%features-%field-field1 = if_abap_behv=>fc-f-unrestricted.
ENDIF.
```

### 5. Key Field 표준
회사 표준: **저장 후 readonly**
```abap
field ( features : instance ) KeyField;
```

## Common Use Cases

### 1. Key Field Protection
생성 시 입력, 저장 후 readonly:
```abap
field ( features : instance ) Matvaluationclass;
```

### 2. System Code Protection
시스템 코드는 항상 readonly:
```abap
IF active_entity[ 1 ]-is_system = abap_true.
  result_line-%features-%field-field1 = if_abap_behv=>fc-f-read_only.
ENDIF.
```

### 3. Status-based Control
상태에 따라 필드 제어:
```abap
CASE status.
  WHEN 'OPEN'.    " 편집 가능
  WHEN 'CLOSED'.  " readonly
ENDCASE.
```

### 4. Conditional Actions
조건에 따라 액션 활성화:
```abap
result_line-%features-%action-approve = if_abap_behv=>fc-o-enabled.
```

## Implementation Checklist

Instance Features 구현 체크리스트:

- [ ] BDEF에 `field ( features : instance )` 추가
- [ ] Handler class에 `get_instance_features` 메서드 추가
- [ ] `keys_of_active_instances` 테이블 선언
- [ ] `%is_draft = mk-off` 설정
- [ ] Active entity READ
- [ ] 조건 체크 (IS INITIAL, 상태, 권한 등)
- [ ] Feature 설정 (read_only / unrestricted)
- [ ] result에 APPEND
- [ ] 필요 시 action feature도 제어

## Testing

### F9 Preview 테스트:
1. Fiori Elements Preview 실행
2. Create: 필드 편집 가능 확인
3. Save
4. Edit: 필드 readonly 확인

### Debug 포인트:
- `get_instance_features` 메서드
- `IF active_entity IS NOT INITIAL` 분기

## Important Notes

- `get_instance_features`는 **UI 렌더링 시마다 호출**됨
- 성능 최적화: 필요한 필드만 조회
- Draft와 Active 구분: `%is_draft` 사용
- Key 필드는 **회사 표준으로 Instance Features 사용**
- Action도 동일한 방식으로 제어 가능
- 복잡한 로직은 Determination으로 분리 고려
