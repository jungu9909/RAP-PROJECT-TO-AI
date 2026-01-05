# SAP RAP Behavior Definition 상세 설명
## ZBP_R_EACODE - 공통 코드 관리 시스템

---

## 📋 목차
1. [개요](#개요)
2. [헤더 정의](#헤더-정의)
3. [Entity 정의](#entity-정의)
4. [동시성 제어](#동시성-제어)
5. [필드 속성](#필드-속성)
6. [CRUD 작업](#crud-작업)
7. [Validations (유효성 검증)](#validations-유효성-검증)
8. [Determinations (자동 값 설정)](#determinations-자동-값-설정)
9. [Actions (사용자 정의 작업)](#actions-사용자-정의-작업)
10. [Side Effects (UI 자동 갱신)](#side-effects-ui-자동-갱신)
11. [Draft Actions](#draft-actions)
12. [Field Mapping](#field-mapping)
13. [실제 동작 시나리오](#실제-동작-시나리오)

---

## 개요

이 Behavior Definition은 **공통 코드 관리(Code Management)** 시스템의 비즈니스 로직을 정의합니다.
테이블을 제너레이션 하고, CRUD 작업, 유효성 검증, 자동 값 설정, 사용자 정의 액션 등을 포함합니다.

**주요 기능:**
- 코드 그룹별 코드 관리 (예: 국가 코드, 통화 코드 등)
- 계층 구조 지원 (Parent-Child 관계)
- Draft(임시저장) 기능
- 활성화/비활성화 토글
- 코드 복사 기능
- 시스템 코드 보호

---

## 헤더 정의

```abap
managed implementation in class ZBP_R_EACODE unique;
strict ( 2 );
with draft;
extensible;
```

### 설명

| 키워드 | 설명 |
|--------|------|
| `managed` | RAP이 자동으로 CRUD 작업과 트랜잭션을 처리 (vs. `unmanaged`: 개발자가 직접 구현) |
| `implementation in class ZBP_R_EACODE` | Behavior Implementation 클래스 이름 지정 |
| `unique` | 클래스가 이 Behavior Definition 전용으로 사용됨을 명시 |
| `strict (2)` | 엄격한 문법 체크 레벨 2 적용 |
| `with draft` | Draft(임시저장) 기능 활성화 |
| `extensible` | 향후 확장 가능하도록 설정 |

---

## Entity 정의

```abap
define behavior for ZR_EACODE alias ZrEacode
with additional save
persistent table ZEA_CODE
extensible
draft table ZEACODE_D
```

### 구성 요소

| 요소 | 설명 |
|------|------|
| `ZR_EACODE` | Interface View (CDS View) 이름 |
| `alias ZrEacode` | EML(Entity Manipulation Language)에서 사용할 짧은 별칭 |
| `with additional save` | 저장 시 추가 로직 실행 가능 (`save_modified`, `cleanup_finalize` 메서드) |
| `persistent table ZEA_CODE` | 실제 데이터가 저장되는 데이터베이스 테이블 |
| `draft table ZEACODE_D` | Draft 데이터 저장용 테이블 |

---

## 동시성 제어

```abap
etag master LocalLastChangedAt
lock master total etag LastChangedAt
authorization master( global )
```

### Concurrency Control 메커니즘

#### 1. ETag (낙관적 잠금)
```abap
etag master LocalLastChangedAt
```
- **목적**: 동시 수정 충돌 감지
- **동작**: UI에서 데이터 읽을 때 타임스탬프 저장 → 저장 시 비교 → 변경되었으면 에러
- **사용 시나리오**: 
  - 사용자 A가 코드 수정 중
  - 사용자 B가 같은 코드를 먼저 저장
  - 사용자 A가 저장하려고 할 때 "데이터가 변경되었습니다" 에러 발생

#### 2. Lock (비관적 잠금)
```abap
lock master total etag LastChangedAt
```
- **목적**: 편집 중인 레코드 잠금
- **동작**: 편집 모드 진입 시 다른 사용자의 수정 차단
- **total**: 전체 레코드 잠금

#### 3. Authorization
```abap
authorization master( global )
```
- 전역 권한 체크 활성화
- CDS Access Control에서 정의한 권한 적용

---

## 필드 속성

### 1. 읽기 전용 필드 (Read-Only)

```abap
field ( readonly )
 CodeID,              // UUID 형식의 고유 키
 CreatedBy,           // 생성자 ID
 CreatedAt,           // 생성 일시
 LastChangedBy,       // 최종 변경자 ID
 LastChangedAt,       // 최종 변경 일시
 LocalLastChangedAt;  // ETag용 로컬 변경 일시
```

**특징:**
- UI에서 입력/수정 불가
- 시스템이 자동으로 관리
- Audit Trail(감사 추적) 정보

### 2. 자동 채번 필드 (Numbering)

```abap
field ( numbering : managed )
 CodeID;
```

**특징:**
- RAP이 자동으로 UUID 생성
- 개발자가 값을 할당할 필요 없음
- Early Numbering 방식 (생성 시점에 즉시 할당)

### 3. 필수 입력 필드 (Mandatory)

```abap
field ( mandatory )
 CodeGroup,   // 코드 그룹 (예: "COUNTRY", "CURRENCY", "STATUS")
 CodeValue,   // 코드 값 (예: "KR", "USD", "01")
 CodeNameKo,  // 한글 코드명
 IsActive;    // 활성화 여부 ('X' or ' ')
```

**특징:**
- UI에서 필수 입력 표시 (빨간 별표)
- 빈 값으로 저장 시 에러 발생

---

## CRUD 작업

```abap
create;   // 생성 가능
update;   // 수정 가능
delete;   // 삭제 가능
```

**기본 동작:**
- `create`: 새 코드 생성
- `update`: 기존 코드 수정
- `delete`: 코드 삭제 (단, `__validateSystemCode__` 검증 통과 시)

---

## Validations (유효성 검증)

저장 시(`on save`) 자동 실행되는 검증 로직들입니다.

### 1. 코드 그룹 검증
```abap
validation __validateCodeGroup__ on save { 
  field CodeGroup; 
  create; 
  update; 
}
```

**구현 예시:**
```abap
  METHOD validatecodegroup.
    " 코드 그룹 필수 검증
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        FIELDS ( codegroup )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    LOOP AT lt_codes INTO DATA(ls_code)
      WHERE codegroup IS INITIAL.

      APPEND VALUE #( %tky = ls_code-%tky ) TO failed-zreacode.
      APPEND VALUE #(
        %tky = ls_code-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '코드 그룹은 필수입니다.'
        )
        %element-codegroup = if_abap_behv=>mk-on
      ) TO reported-zreacode.
    ENDLOOP.
  ENDMETHOD.
```

### 2. 코드 값 검증
```abap
validation __validateCodeValue__ on save { 
  field CodeValue; 
  create; 
  update; 
}
```

**검증 항목:**
- 형식 체크 (예: 알파벳 대문자만 허용)
- 길이 체크
- 특수문자 제한

### 3. 상위 코드 검증
```abap
validation __validateParentCode__ on save { 
  field ParentCodeID; 
  create; 
  update; 
}
```

**검증 로직:**
- ParentCodeID가 입력되었으면 실제 존재하는 코드인지 체크
- 자기 자신을 상위 코드로 설정 불가
- 순환 참조 방지

**구현 예시:**
```abap
METHOD validateparentcode.
    " 상위 코드 존재 여부 검증
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        FIELDS ( parentcodeid )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    " 상위 코드가 지정된 경우만 검증
    DATA(lt_codes_with_parent) = lt_codes.
    DELETE lt_codes_with_parent WHERE parentcodeid IS INITIAL.

    IF lt_codes_with_parent IS NOT INITIAL.
      SELECT FROM zea_code
        FIELDS code_id
        FOR ALL ENTRIES IN @lt_codes_with_parent
        WHERE code_id = @lt_codes_with_parent-parentcodeid
        INTO TABLE @DATA(lt_existing_parents).

      LOOP AT lt_codes_with_parent INTO DATA(ls_code).
        IF NOT line_exists( lt_existing_parents[ code_id = ls_code-parentcodeid ] ).
          APPEND VALUE #( %tky = ls_code-%tky ) TO failed-zreacode.
          APPEND VALUE #(
            %tky = ls_code-%tky
            %msg = new_message_with_text(
              severity = if_abap_behv_message=>severity-error
              text = '존재하지 않는 상위 코드입니다.'
            )
            %element-parentcodeid = if_abap_behv=>mk-on
          ) TO reported-zreacode.
        ENDIF.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
```

### 4. 시스템 코드 보호
```abap
  METHOD validatesystemcode.
    " 시스템 코드 수정/삭제 방지
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        FIELDS ( issystem )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    LOOP AT lt_codes INTO DATA(ls_code)
      WHERE issystem = abap_true.

      APPEND VALUE #( %tky = ls_code-%tky ) TO failed-zreacode.
      APPEND VALUE #(
        %tky = ls_code-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '시스템 코드는 수정하거나 삭제할 수 없습니다.'
        )
      ) TO reported-zreacode.
    ENDLOOP.
  ENDMETHOD.
```

**목적:**
- 시스템에서 사용 중인 필수 코드 삭제 방지
- `IsSystem = 'X'`인 코드는 삭제 불가

### 5. 중복 코드 체크
```abap
validation __checkDuplicateCode__ on save { 
  field CodeGroup, CodeValue; 
  create; 
  update; 
}
```

**검증 로직:**
- 같은 CodeGroup + CodeValue 조합이 이미 존재하는지 체크
- 유니크 제약 조건 강제

**구현 예시:**
```abap
  METHOD checkduplicatecode.
    " 중복 코드 검증 (코드 그룹 + 코드 값)
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        FIELDS ( codeid codegroup codevalue )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    LOOP AT lt_codes INTO DATA(ls_code).
      SELECT SINGLE FROM zea_code
        FIELDS code_id
        WHERE code_group = @ls_code-codegroup
          AND code_value = @ls_code-codevalue
          AND code_id <> @ls_code-codeid
        INTO @DATA(lv_existing_id).

      IF sy-subrc = 0.
        APPEND VALUE #( %tky = ls_code-%tky ) TO failed-zreacode.
        APPEND VALUE #(
          %tky = ls_code-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = |코드 그룹 '{ ls_code-codegroup }'에 코드 값 '{ ls_code-codevalue }'이(가) 이미 존재합니다.|
          )
          %element-codegroup = if_abap_behv=>mk-on
          %element-codevalue = if_abap_behv=>mk-on
        ) TO reported-zreacode.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.
```

---

## Determinations (자동 값 설정)

```abap
determination setDefaultValues on modify { create; }
```

### 목적
생성 시 기본값을 자동으로 설정합니다.

### 구현 예시

```abap
  METHOD setdefaultvalues.
    " 기본값 설정
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        FIELDS ( sortorder isactive )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        UPDATE FIELDS ( sortorder isactive )
        WITH VALUE #(
          FOR ls_code IN lt_codes (
            %tky = ls_code-%tky
            sortorder = COND #( WHEN ls_code-sortorder IS INITIAL
                               THEN '0'
                               ELSE ls_code-sortorder )
            isactive = COND #( WHEN ls_code-isactive IS INITIAL
                              THEN 'Y'
                              ELSE ls_code-isactive )
          )
        ).
  ENDMETHOD.
```

### 설정 가능한 기본값

| 필드 | 기본값 | 설명 |
|------|--------|------|
| `IsActive` | 'X' | 신규 코드는 기본적으로 활성화 |
| `SortOrder` | 10 | 기본 정렬 순서 |
| `IsSystem` | ' ' | 사용자가 생성한 코드 (시스템 코드 아님) |

---

## Actions (사용자 정의 작업)

```abap
action ( features : instance ) setActive result [1] $self;
action ( features : instance ) setInactive result [1] $self;
action ( features : instance ) copyCode result [1] $self;
```

### 액션 속성

| 속성 | 설명 |
|------|------|
| `features: instance` | 인스턴스별로 액션 활성화 여부를 동적으로 제어 가능 |
| `result [1] $self` | 액션 실행 후 현재 인스턴스 1개를 반환 |

### 1. setActive (활성화)

**구현 예시:**
```abap

  METHOD setactive.
    " 활성화 액션
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        UPDATE FIELDS ( isactive )
        WITH VALUE #(
          FOR ls_code IN lt_codes (
            %tky = ls_code-%tky
            isactive = 'Y'
          )
        ).

    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_result).

    result = VALUE #(
      FOR ls_result IN lt_result (
        %tky = ls_result-%tky
        %param = ls_result
      )
    ).

    " 액션 이력 기록
    log_action_history(
      it_codes       = lt_result
      iv_action_type = 'SETACTIVE'
    ).
  ENDMETHOD.
```

### 2. setInactive (비활성화)

동작은 `setActive`와 유사하지만 `IsActive = ' '`로 설정합니다.
```abap
  METHOD setinactive.
    " 비활성화 액션
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        UPDATE FIELDS ( isactive )
        WITH VALUE #(
          FOR ls_code IN lt_codes (
            %tky = ls_code-%tky
            isactive = 'N'
          )
        ).

    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_result).

    result = VALUE #(
      FOR ls_result IN lt_result (
        %tky = ls_result-%tky
        %param = ls_result
      )
    ).

    " 액션 이력 기록
    log_action_history(
      it_codes       = lt_result
      iv_action_type = 'SETINACTIVE'
    ).
  ENDMETHOD.
```
### 3. copyCode (코드 복사)

**구현 예시:**
```abap
METHOD copycode.
    " 코드 복사 Factory Action (RAP110 패턴)
    " 원본 코드를 읽어서 새로운 코드 생성
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_source_codes).

    " 복사본 생성을 위한 데이터 준비
    DATA lt_create TYPE TABLE FOR CREATE zr_eacode.

    LOOP AT lt_source_codes INTO DATA(ls_source).
      " 복사본 데이터 생성
      APPEND VALUE #(
        %cid = |CID_{ sy-tabix }|
        codegroup = ls_source-codegroup
        codevalue = |{ ls_source-codevalue }_COPY|  " CodeValue에 '_COPY' 추가
        codenameko = |{ ls_source-codenameko } (복사본)|
        codenameen = |{ ls_source-codenameen } (Copy)|
        codedesc = ls_source-codedesc
        parentcodeid = ls_source-parentcodeid
        sortorder = ls_source-sortorder
        issystem = abap_false  " 시스템 코드 아님으로 설정
        isactive = ls_source-isactive
      ) TO lt_create.
    ENDLOOP.

    " 새로운 코드 생성
    MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        CREATE FIELDS (
          codegroup
          codevalue
          codenameko
          codenameen
          codedesc
          parentcodeid
          sortorder
          issystem
          isactive
        )
        WITH lt_create
      MAPPED mapped
      FAILED failed
      REPORTED reported.

    " 성공 메시지 추가 및 액션 이력 기록
    IF mapped-zreacode IS NOT INITIAL.
      READ ENTITIES OF zr_eacode IN LOCAL MODE
        ENTITY zreacode
          ALL FIELDS
          WITH VALUE #( FOR <mapped> IN mapped-zreacode (
            %tky = <mapped>-%tky
          ) )
        RESULT DATA(lt_created_codes).

      LOOP AT lt_created_codes INTO DATA(ls_created).
        APPEND VALUE #(
          %tky = ls_created-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-success
            text = |코드가 성공적으로 복사되었습니다: { ls_created-codevalue }|
          )
        ) TO reported-zreacode.
      ENDLOOP.

      " 액션 이력 기록
      log_action_history(
        it_codes       = lt_created_codes
        iv_action_type = 'COPYCODE'
      ).
    ENDIF.
  ENDMETHOD.
```


" Helper Methods
log_action_history
```abap
METHOD log_action_history.
    " 액션 이력 기록 공통 메서드
    DATA: lt_action_history TYPE STANDARD TABLE OF zea_code_hist WITH EMPTY KEY.
    FIELD-SYMBOLS: <ls_code> TYPE any.

    DATA(lv_timestamp) = cl_abap_tstmp=>utclong2tstmp( utclong_current( ) ).
    DATA(lv_user) = sy-uname.

    LOOP AT it_codes ASSIGNING <ls_code>.
      APPEND VALUE #(
        history_uuid    = cl_system_uuid=>create_uuid_x16_static( )
        code_id         = <ls_code>-('CODEID')
        change_type     = 'A'  " Action
        code_group      = <ls_code>-('CODEGROUP')
        code_value      = <ls_code>-('CODEVALUE')
        code_name_ko    = <ls_code>-('CODENAMEKO')
        code_name_en    = <ls_code>-('CODENAMEEN')
        code_desc       = iv_action_type  " 액션 유형
        parent_code_id  = <ls_code>-('PARENTCODEID')
        sort_order      = <ls_code>-('SORTORDER')
        is_system       = <ls_code>-('ISSYSTEM')
        is_active       = <ls_code>-('ISACTIVE')
        created_at      = lv_timestamp
        created_by      = lv_user
      ) TO lt_action_history.
    ENDLOOP.

    IF lt_action_history IS NOT INITIAL.
      INSERT zea_code_hist FROM TABLE @lt_action_history.
    ENDIF.
  ENDMETHOD.
```

### 4. Features (동적 액션 제어)

**구현 예시:**
```abap
  METHOD get_instance_features.
    " 인스턴스별 기능 제어
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        FIELDS ( issystem isactive )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    result = VALUE #(
      FOR ls_code IN lt_codes
        ( %tky = ls_code-%tky
          %action-setactive = COND #( WHEN ls_code-isactive = 'Y'
                                       THEN if_abap_behv=>fc-o-disabled
                                       ELSE if_abap_behv=>fc-o-enabled )
          %action-setinactive = COND #( WHEN ls_code-isactive = 'N'
                                        THEN if_abap_behv=>fc-o-disabled
                                        ELSE if_abap_behv=>fc-o-enabled )
          %action-copycode = COND #( WHEN ls_code-issystem = abap_true
                                     THEN if_abap_behv=>fc-o-disabled
                                     ELSE if_abap_behv=>fc-o-enabled )
        )
    ).
  ENDMETHOD.
```

**Feature Control 값:**

| 값 | 설명 |
|-----|------|
| `fc-o-enabled` | 액션 활성화 (버튼 표시) |
| `fc-o-disabled` | 액션 비활성화 (버튼 숨김 또는 비활성화) |
| `fc-f-read_only` | 읽기 전용 |
| `fc-f-mandatory` | 필수 입력 |

---

## Side Effects (UI 자동 갱신)

```abap
side effects
{
  field CodeGroup affects field CodeValue;
  field ParentCodeID affects field CodeNameKo;
  action setActive affects field IsActive;
  action setInactive affects field IsActive;
}
```

### 동작 원리

Side Effects는 UI에서 특정 필드나 액션이 변경되었을 때 **다른 필드를 자동으로 갱신**하도록 지시합니다.

### 1. 필드 간 영향

#### CodeGroup → CodeValue
```abap
field CodeGroup affects field CodeValue;
```

**시나리오:**
1. 사용자가 CodeGroup을 "COUNTRY"에서 "CURRENCY"로 변경
2. UI가 자동으로 백엔드에 요청을 보내 CodeValue 목록을 갱신
3. CodeValue의 Value Help(F4)가 새로운 코드 그룹에 맞게 업데이트

**UI 구현 예시 (CDS Annotations):**
```cds
@Consumption.valueHelpDefinition: [{
  entity: {
    name: 'ZI_CodeValueHelp',
    element: 'CodeValue'
  },
  additionalBinding: [{
    localElement: 'CodeGroup',
    element: 'CodeGroup'
  }]
}]
CodeValue;
```

#### ParentCodeID → CodeNameKo
```abap
field ParentCodeID affects field CodeNameKo;
```

**시나리오:**
1. 사용자가 ParentCodeID를 선택
2. 시스템이 부모 코드의 정보를 읽어옴
3. CodeNameKo가 자동으로 업데이트 (예: 부모 코드 이름을 접두사로 추가)

### 2. 액션 후 필드 갱신

```abap
action setActive affects field IsActive;
action setInactive affects field IsActive;
```

**시나리오:**
1. 사용자가 "Activate" 버튼 클릭
2. 백엔드에서 `setActive` 액션 실행
3. UI가 자동으로 IsActive 필드 값을 갱신 (체크박스 표시 변경)
4. 페이지 새로고침 없이 즉시 반영

### Side Effects 없이 구현하면?

```
❌ 사용자가 액션 실행
❌ UI에 변경사항이 즉시 반영되지 않음
❌ 사용자가 수동으로 페이지 새로고침 필요
❌ 사용자 경험 저하
```

### Side Effects 사용 시

```
✅ 사용자가 액션 실행
✅ UI가 자동으로 영향받는 필드 갱신
✅ 실시간 반응형 인터페이스
✅ 최상의 사용자 경험
```

---

## Draft Actions

```abap
draft action Activate optimized;
draft action Discard;
draft action Edit;
draft action Resume;
draft determine action Prepare;
```

### Draft 개념

**Draft(임시저장)**는 사용자가 작업 중인 데이터를 즉시 DB에 반영하지 않고 **임시 테이블**에 저장하는 기능입니다.

### Draft 생명주기

```
1. Active Data (활성 데이터)
   ↓
2. Edit (편집 모드) → Draft 생성
   ↓
3. 수정 작업 → Draft 테이블에 저장
   ↓
4. Activate (활성화) → Active 테이블로 이동
   또는
   Discard (취소) → Draft 삭제
```

### 각 액션 설명

#### 1. Edit (편집 시작)
```abap
draft action Edit;
```

**동작:**
- Active 데이터를 Draft 테이블(ZEACODE_D)로 복사
- 편집 모드 진입
- Lock 설정 (다른 사용자 편집 차단)

**EML 호출 예시:**
```abap
MODIFY ENTITIES OF ZR_EACODE
  ENTITY ZrEacode
  EXECUTE Edit
  FROM VALUE #( ( %key-CodeID = '...' ) ).
```

#### 2. Activate (저장/활성화)
```abap
draft action Activate optimized;
```

**동작:**
- Draft 데이터의 유효성 검증 (모든 Validations 실행)
- 검증 통과 시 Active 테이블(ZEA_CODE)로 이동
- Draft 레코드 삭제
- Lock 해제

**optimized 키워드:**
- 변경된 필드만 업데이트 (성능 최적화)

#### 3. Discard (취소)
```abap
draft action Discard;
```

**동작:**
- Draft 데이터 삭제
- 편집 취소
- Lock 해제
- 원본 데이터는 그대로 유지

#### 4. Resume (재개)
```abap
draft action Resume;
```

**동작:**
- 이전에 저장한 Draft로 편집 재개
- 다른 사용자가 편집 중이면 에러

#### 5. Prepare (저장 전 준비)
```abap
draft determine action Prepare;
```

**동작:**
- Activate 전에 모든 Determinations 실행
- UI에서 "저장" 버튼 클릭 시 자동 호출
- 기본값 설정, 계산 필드 업데이트 등

### Draft 테이블 구조

**Active 테이블 (ZEA_CODE):**
```sql
CODE_ID (Key)
CODE_GROUP
CODE_VALUE
...
```

**Draft 테이블 (ZEACODE_D):**
```sql
CODE_ID (Key)
DRAFT_UUID (Key)        -- Draft 세션 식별자
IS_ACTIVE_ENTITY        -- 'X': Active, ' ': Draft
HAS_ACTIVE_ENTITY       -- Active 데이터 존재 여부
CODE_GROUP
CODE_VALUE
...
```

### UI에서 Draft 동작

```
┌─────────────────────────────────────┐
│  List Report (읽기 모드)             │
│  ┌───────────────────────────────┐  │
│  │ Code   │ Name   │ Status  │ 🔒 │  │
│  │ KR     │ Korea  │ Active  │    │  │ ← Active 데이터
│  │ US     │ USA    │ Active  │    │  │
│  └───────────────────────────────┘  │
│          [Create] [Edit]             │
└─────────────────────────────────────┘
                ↓ Edit 클릭
┌─────────────────────────────────────┐
│  Object Page (편집 모드)             │
│  ┌───────────────────────────────┐  │
│  │ Code Group: COUNTRY           │  │
│  │ Code Value: KR                │  │ ← Draft 데이터
│  │ Name (Ko):  대한민국 수정중    │  │   (ZEACODE_D)
│  │ Status:     [✓] Active        │  │
│  └───────────────────────────────┘  │
│    [Save] [Cancel]                   │
└─────────────────────────────────────┘
                ↓ Save 클릭
┌─────────────────────────────────────┐
│  Object Page (읽기 모드)             │
│  ┌───────────────────────────────┐  │
│  │ Code Group: COUNTRY           │  │
│  │ Code Value: KR                │  │ ← Active 데이터
│  │ Name (Ko):  대한민국 수정중    │  │   (ZEA_CODE)
│  │ Status:     [✓] Active        │  │
│  └───────────────────────────────┘  │
│    [Edit] [Delete]                   │
└─────────────────────────────────────┘
```

---

## Field Mapping

```abap
mapping for ZEA_CODE corresponding extensible
{
  CodeID = code_id;
  CodeGroup = code_group;
  CodeValue = code_value;
  CodeNameKo = code_name_ko;
  CodeNameEn = code_name_en;
  CodeDesc = code_desc;
  ParentCodeID = parent_code_id;
  SortOrder = sort_order;
  IsSystem = is_system;
  IsActive = is_active;
  CreatedBy = created_by;
  CreatedAt = created_at;
  LastChangedBy = last_changed_by;
  LastChangedAt = last_changed_at;
  LocalLastChangedAt = local_last_changed_at;
}
```

### 매핑 규칙

| CDS View 필드<br/>(좌측, CamelCase) | DB 테이블 컬럼<br/>(우측, snake_case) |
|-------------------------------------|---------------------------------------|
| `CodeID` | `code_id` |
| `CodeGroup` | `code_group` |
| `CodeValue` | `code_value` |
| `CodeNameKo` | `code_name_ko` |

### 키워드 설명

#### 1. corresponding
```abap
mapping for ZEA_CODE corresponding extensible
```

**의미:**
- 이름이 **동일한** 필드는 자동 매핑
- 명시적으로 지정한 필드만 매핑 규칙 적용

**예시:**
```abap
" CDS View 필드: CreatedBy
" DB 컬럼: created_by
" → 자동으로 매핑 (corresponding 덕분)
```

#### 2. extensible
```abap
mapping for ZEA_CODE corresponding extensible
```

**의미:**
- 향후 필드 추가 시 매핑 확장 가능
- 기존 매핑을 깨지 않고 새 필드 추가 가능

### 매핑이 필요한 이유

#### ❌ 매핑 없이 사용 시

```abap
" CDS View
@AccessControl.authorizationCheck: #NOT_REQUIRED
define view entity ZR_EACODE as select from zea_code {
  key code_id as CodeID,  // ← snake_case와 CamelCase 불일치
  code_group as CodeGroup,
  ...
}

" Behavior Definition (매핑 없음)
define behavior for ZR_EACODE
persistent table ZEA_CODE  // ← 필드명 불일치로 에러 발생!
```

#### ✅ 매핑 사용 시

```abap
" CDS View (깔끔한 CamelCase)
@AccessControl.authorizationCheck: #NOT_REQUIRED
define view entity ZR_EACODE as select from zea_code {
  key code_id as CodeID,
  code_group as CodeGroup,
  ...
}

" Behavior Definition (명시적 매핑)
define behavior for ZR_EACODE
persistent table ZEA_CODE
mapping for ZEA_CODE {
  CodeID = code_id;        // ← 명확한 매핑
  CodeGroup = code_group;
  ...
}
```

### SAP 표준 네이밍 컨벤션

| 레이어 | 네이밍 규칙 | 예시 |
|--------|------------|------|
| **Database Table** | snake_case (소문자 + 언더스코어) | `zea_code`, `code_name_ko` |
| **CDS View** | CamelCase (대문자 시작) | `CodeID`, `CodeNameKo` |
| **ABAP 변수** | snake_case 또는 camelCase | `lv_code_id`, `ls_code` |
| **Class/Interface** | UpperCamelCase | `ZCL_RAP_CODE_HANDLER` |

---

## 실제 동작 시나리오

### 시나리오 1: 신규 코드 생성

```
┌─────────────────────────────────────────────────┐
│ 1. 사용자가 "Create" 버튼 클릭                   │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 2. Draft 레코드 생성 (ZEACODE_D)                │
│    - IS_ACTIVE_ENTITY = ' ' (Draft 상태)        │
│    - CodeID = (Empty, 아직 생성 안됨)           │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 3. 사용자가 필드 입력                            │
│    - CodeGroup: "COUNTRY"                       │
│    - CodeValue: "KR"                            │
│    - CodeNameKo: "대한민국"                     │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 4. 사용자가 "Save" 버튼 클릭                     │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 5. Determination 실행                            │
│    → setDefaultValues                           │
│      - IsActive = 'X' (기본 활성화)             │
│      - SortOrder = 10                           │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 6. Early Numbering 실행                         │
│    → RAP이 CodeID에 UUID 자동 생성              │
│      - CodeID = '8CD2A3F4-...'                  │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 7. Validations 실행 (순서대로)                   │
│    ✓ __validateCodeGroup__                      │
│    ✓ __validateCodeValue__                      │
│    ✓ __validateParentCode__ (NULL이면 스킵)     │
│    ✓ __checkDuplicateCode__                     │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 8. 모든 검증 통과 → Draft Activate              │
│    - Draft 데이터를 ZEA_CODE로 이동             │
│    - ZEACODE_D에서 Draft 레코드 삭제            │
│    - CreatedBy, CreatedAt 자동 설정             │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 9. 완료 메시지 표시                              │
│    "Code KR created successfully"               │
└─────────────────────────────────────────────────┘
```

### 시나리오 2: 코드 활성화 토글

```
┌─────────────────────────────────────────────────┐
│ 초기 상태:                                       │
│ Code KR - Status: Inactive (IsActive = ' ')     │
│ [Activate] 버튼 표시                             │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 1. 사용자가 "Activate" 버튼 클릭                 │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 2. Feature Control 체크                         │
│    → get_instance_features                      │
│      - IsActive = ' ' → 액션 활성화 OK          │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 3. setActive 액션 실행                           │
│    → IsActive = 'X' 설정                        │
│    → LastChangedBy, LastChangedAt 자동 업데이트  │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 4. Side Effect 트리거                            │
│    → UI의 IsActive 필드 자동 갱신               │
│    → [Activate] 버튼 숨김                        │
│    → [Deactivate] 버튼 표시                      │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 5. 완료 (페이지 새로고침 없음!)                  │
│ Code KR - Status: Active (IsActive = 'X')       │
│ [Deactivate] 버튼 표시                           │
└─────────────────────────────────────────────────┘
```

### 시나리오 3: 중복 코드 생성 시도 (검증 실패)

```
┌─────────────────────────────────────────────────┐
│ 기존 데이터:                                     │
│ CodeGroup: "COUNTRY", CodeValue: "KR"           │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 1. 사용자가 동일한 코드 생성 시도                │
│    - CodeGroup: "COUNTRY"                       │
│    - CodeValue: "KR"                            │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 2. "Save" 클릭 → Validations 실행               │
│    ✓ __validateCodeGroup__ (통과)               │
│    ✓ __validateCodeValue__ (통과)               │
│    ✗ __checkDuplicateCode__ (실패!)             │
│      → SELECT 결과: 중복 발견                    │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 3. 에러 메시지 표시                              │
│    ❌ "Duplicate code: COUNTRY-KR"               │
│    → CodeGroup, CodeValue 필드가 빨간색 표시    │
│    → Draft는 유지 (사용자가 수정 가능)          │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 4. 사용자가 CodeValue 수정                       │
│    - CodeValue: "KR" → "JP"                     │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 5. 다시 "Save" 클릭 → 검증 통과 → 저장 성공     │
└─────────────────────────────────────────────────┘
```

### 시나리오 4: 시스템 코드 삭제 시도 (검증 실패)

```
┌─────────────────────────────────────────────────┐
│ 기존 데이터:                                     │
│ CodeGroup: "SYSTEM", CodeValue: "ADMIN"         │
│ IsSystem: 'X' (시스템 필수 코드)                 │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 1. 사용자가 "Delete" 버튼 클릭                   │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 2. __validateSystemCode__ 검증 실행              │
│    → IsSystem = 'X' 확인                        │
│    → 삭제 작업 차단!                             │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 3. 에러 메시지 표시                              │
│    ❌ "Cannot delete system code"                │
│    → 삭제 취소                                   │
└─────────────────────────────────────────────────┘
```

### 시나리오 5: 코드 복사

```
┌─────────────────────────────────────────────────┐
│ 원본 코드:                                       │
│ CodeID: "ABC123"                                │
│ CodeGroup: "COUNTRY"                            │
│ CodeValue: "KR"                                 │
│ CodeNameKo: "대한민국"                          │
│ SortOrder: 10                                   │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 1. 사용자가 "Copy" 버튼 클릭                     │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 2. copyCode 액션 실행                            │
│    → 원본 데이터 읽기                            │
│    → 새 레코드 생성 (CREATE)                    │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 3. 복사된 데이터:                                │
│    CodeID: (새 UUID 자동 생성)                  │
│    CodeGroup: "COUNTRY" (동일)                  │
│    CodeValue: "KR_COPY" (접미사 추가)           │
│    CodeNameKo: "대한민국 (복사)" (표시 추가)    │
│    SortOrder: 11 (원본 + 1)                     │
│    IsSystem: ' ' (사용자 코드로 설정)           │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ 4. 사용자에게 복사된 레코드 표시                 │
│    → 즉시 편집 가능 상태                         │
└─────────────────────────────────────────────────┘
```

---

## 데이터 흐름도

### 전체 아키텍처

```
┌─────────────────────────────────────────────────────┐
│                   UI Layer (Fiori)                  │
│  - List Report: 코드 목록                            │
│  - Object Page: 코드 상세/편집                       │
└─────────────────────────────────────────────────────┘
                         ↕ OData V4
┌─────────────────────────────────────────────────────┐
│              Service Layer (OData)                  │
│  - ZUI_EACODE_O4 (Service Binding)                  │
│  - ZUI_EACODE (Service Definition)                  │
└─────────────────────────────────────────────────────┘
                         ↕ CDS Projection
┌─────────────────────────────────────────────────────┐
│            Business Object Layer (RAP)              │
│  - ZC_EACODE (Consumption View)                     │
│    └── UI Annotations                               │
│  - ZR_EACODE (Interface View)                       │
│    └── Associations, Value Helps                    │
│  - ZBP_R_EACODE (Behavior Implementation)           │
│    └── Validations, Determinations, Actions         │
└─────────────────────────────────────────────────────┘
                         ↕ SQL
┌─────────────────────────────────────────────────────┐
│              Database Layer                         │
│  - ZEA_CODE (Active Table)                          │
│  - ZEACODE_D (Draft Table)                          │
└─────────────────────────────────────────────────────┘
```

### CRUD 작업 상세 흐름

#### CREATE (생성)

```
UI: Create 버튼 클릭
  ↓
Service Binding: POST 요청 수신
  ↓
CDS Projection: 데이터 전달
  ↓
Behavior Definition: CREATE 처리
  ↓
┌─────────────────────────────────────┐
│ 1. Draft 생성 (ZEACODE_D)           │
│    IS_ACTIVE_ENTITY = ' '           │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 2. Early Numbering                  │
│    → CodeID UUID 생성               │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 3. Determination: setDefaultValues  │
│    → IsActive = 'X'                 │
│    → SortOrder = 10                 │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 4. Validation (on save)             │
│    → 모든 검증 로직 실행            │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 5. Draft Activate                   │
│    → ZEA_CODE로 이동                │
│    → CreatedBy/At 자동 설정         │
└─────────────────────────────────────┘
  ↓
Service Binding: 201 Created 응답
  ↓
UI: 생성 완료 메시지 표시
```

#### UPDATE (수정)

```
UI: Edit 버튼 클릭
  ↓
Behavior: draft action Edit
  ↓
┌─────────────────────────────────────┐
│ 1. Lock 획득                        │
│    → 다른 사용자 편집 차단          │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 2. Active → Draft 복사              │
│    ZEA_CODE → ZEACODE_D             │
└─────────────────────────────────────┘
  ↓
UI: 편집 모드 진입
  ↓
사용자: 필드 수정
  ↓
UI: Save 버튼 클릭
  ↓
Behavior: draft action Activate
  ↓
┌─────────────────────────────────────┐
│ 3. Validation 실행                  │
│    → 수정된 필드에 대한 검증        │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 4. ETag 체크                        │
│    → LocalLastChangedAt 비교        │
│    → 충돌 감지                      │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 5. Draft → Active 이동              │
│    → LastChangedBy/At 업데이트      │
│    → Lock 해제                      │
└─────────────────────────────────────┘
  ↓
UI: 수정 완료, 읽기 모드로 전환
```

#### DELETE (삭제)

```
UI: Delete 버튼 클릭
  ↓
Behavior: DELETE 처리
  ↓
┌─────────────────────────────────────┐
│ 1. Validation: __validateSystemCode__│
│    → IsSystem 체크                  │
└─────────────────────────────────────┘
  ↓
  검증 통과?
  ├─ YES → 계속
  └─ NO → 에러 메시지, 삭제 중단
  ↓
┌─────────────────────────────────────┐
│ 2. 종속 데이터 체크 (선택사항)      │
│    → ParentCodeID 참조 확인         │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 3. DB에서 삭제                      │
│    DELETE FROM zea_code             │
│    WHERE code_id = ...              │
└─────────────────────────────────────┘
  ↓
UI: 삭제 완료, 목록에서 제거
```

---

## 트랜잭션 관리

### Managed Scenario의 자동 트랜잭션

```abap
managed implementation in class ZBP_R_EACODE unique;
```

**RAP이 자동으로 처리하는 것들:**

1. **트랜잭션 경계**
   - COMMIT WORK 자동 실행
   - ROLLBACK 시 자동 복구

2. **Lock 관리**
   - Enqueue/Dequeue 자동 처리
   - Lock 충돌 자동 감지

3. **변경 추적**
   - CreatedBy, CreatedAt
   - LastChangedBy, LastChangedAt
   - LocalLastChangedAt (ETag)

### Additional Save

```abap
with additional save
```

**사용 가능한 메서드:**

#### save_modified
```abap
METHOD save_modified.
  " 저장 직전에 실행되는 로직
  " 예: 외부 시스템 연동, 로그 기록
  
  IF create-zreacode IS NOT INITIAL.
    " 생성된 레코드 처리
    LOOP AT create-zreacode INTO DATA(created).
      " 로그 테이블에 기록
      INSERT INTO zea_code_log VALUES @( VALUE #(
        code_id = created-CodeID
        action = 'CREATE'
        changed_by = sy-uname
        changed_at = sy-datum
      ) ).
    ENDLOOP.
  ENDIF.
  
  IF update-zreacode IS NOT INITIAL.
    " 수정된 레코드 처리
    LOOP AT update-zreacode INTO DATA(updated).
      " 변경 이력 저장
      INSERT INTO zea_code_log VALUES @( VALUE #(
        code_id = updated-CodeID
        action = 'UPDATE'
        changed_by = sy-uname
        changed_at = sy-datum
      ) ).
    ENDLOOP.
  ENDIF.
  
  IF delete-zreacode IS NOT INITIAL.
    " 삭제된 레코드 처리
    LOOP AT delete-zreacode INTO DATA(deleted).
      " 삭제 로그 기록
      INSERT INTO zea_code_log VALUES @( VALUE #(
        code_id = deleted-CodeID
        action = 'DELETE'
        changed_by = sy-uname
        changed_at = sy-datum
      ) ).
    ENDLOOP.
  ENDIF.
ENDMETHOD.
```

#### cleanup_finalize
```abap
METHOD cleanup_finalize.
  " 트랜잭션 종료 후 정리 작업
  " 예: 임시 파일 삭제, 캐시 정리
  
  " 성공 여부 확인
  IF sy-subrc = 0.
    " 성공 시 로직
    WRITE: / 'Transaction completed successfully'.
  ELSE.
    " 실패 시 로직
    WRITE: / 'Transaction failed, cleanup in progress'.
  ENDIF.
ENDMETHOD.
```

---

## 성능 최적화 팁

### 1. Optimized Draft Action

```abap
draft action Activate optimized;
```

**효과:**
- 변경된 필드만 업데이트
- 불필요한 DB 접근 최소화
- 대용량 데이터 처리 시 성능 향상

### 2. Validation 최적화

**❌ 비효율적인 방법:**
```abap
METHOD __checkDuplicateCode__.
  READ ENTITIES OF ZR_EACODE IN LOCAL MODE
    ENTITY ZrEacode
    ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(codes).
    
  LOOP AT codes INTO DATA(code).
    " 매번 SELECT 실행 (N번)
    SELECT SINGLE @abap_true FROM zea_code
      WHERE code_group = @code-CodeGroup
        AND code_value = @code-CodeValue
      INTO @DATA(exists).
  ENDLOOP.
ENDMETHOD.
```

**✅ 효율적인 방법:**
```abap
METHOD __checkDuplicateCode__.
  READ ENTITIES OF ZR_EACODE IN LOCAL MODE
    ENTITY ZrEacode
    FIELDS ( CodeGroup CodeValue ) WITH CORRESPONDING #( keys )
    RESULT DATA(codes).
    
  " 한 번에 모든 데이터 조회 (1번)
  SELECT code_group, code_value, code_id
    FROM zea_code
    FOR ALL ENTRIES IN @codes
    WHERE code_group = @codes-CodeGroup
      AND code_value = @codes-CodeValue
    INTO TABLE @DATA(existing_codes).
    
  LOOP AT codes INTO DATA(code).
    READ TABLE existing_codes WITH KEY 
      code_group = code-CodeGroup
      code_value = code-CodeValue
      TRANSPORTING NO FIELDS.
    IF sy-subrc = 0.
      " 중복 발견
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

### 3. Side Effects 최소화

**원칙:**
- 필요한 필드만 영향 관계 설정
- 불필요한 UI 갱신 방지

**❌ 과도한 Side Effects:**
```abap
side effects
{
  field CodeGroup affects entity;  // 전체 엔티티 갱신 (느림!)
}
```

**✅ 최적화된 Side Effects:**
```abap
side effects
{
  field CodeGroup affects field CodeValue;  // 특정 필드만 갱신
}
```

---

## 보안 및 권한 관리

### Authorization Master

```abap
authorization master( global )
```

### CDS Access Control 정의

**파일: ZR_EACODE.dcls**
```sql
@EndUserText.label: 'Access Control for Code Management'
@MappingRole: true
define role ZR_EACODE {
  grant
    select
      on
        ZR_EACODE
          where
            -- 모든 사용자는 활성 코드 조회 가능
            ( IsActive = 'X' )
            
            -- 또는 본인이 생성한 코드
            or ( CreatedBy = $user.id )
            
            -- 또는 관리자 권한 보유
            or ( $user.id = 'ADMIN' );
}
```

### Behavior 레벨 권한 제어

**Implementation에서 권한 체크:**
```abap
METHOD get_global_authorizations.
  " 전역 권한 체크
  
  AUTHORITY-CHECK OBJECT 'Z_CODE_MGT'
    ID 'ACTVT' FIELD '01'.  " 01 = 생성
  
  IF sy-subrc = 0.
    result-%create = if_abap_behv=>auth-allowed.
  ELSE.
    result-%create = if_abap_behv=>auth-unauthorized.
  ENDIF.
  
  " 업데이트 권한
  AUTHORITY-CHECK OBJECT 'Z_CODE_MGT'
    ID 'ACTVT' FIELD '02'.  " 02 = 수정
  
  IF sy-subrc = 0.
    result-%update = if_abap_behv=>auth-allowed.
  ELSE.
    result-%update = if_abap_behv=>auth-unauthorized.
  ENDIF.
  
  " 삭제 권한
  AUTHORITY-CHECK OBJECT 'Z_CODE_MGT'
    ID 'ACTVT' FIELD '06'.  " 06 = 삭제
  
  IF sy-subrc = 0.
    result-%delete = if_abap_behv=>auth-allowed.
  ELSE.
    result-%delete = if_abap_behv=>auth-unauthorized.
  ENDIF.
ENDMETHOD.
```

### Instance 레벨 권한 제어

```abap
METHOD get_instance_authorizations.
  READ ENTITIES OF ZR_EACODE IN LOCAL MODE
    ENTITY ZrEacode
    FIELDS ( CreatedBy IsSystem ) WITH CORRESPONDING #( keys )
    RESULT DATA(codes).
    
  LOOP AT codes INTO DATA(code).
    " 본인이 생성한 코드만 수정 가능
    IF code-CreatedBy = sy-uname.
      result = VALUE #( BASE result (
        %tky = code-%tky
        %update = if_abap_behv=>auth-allowed
      ) ).
    ELSE.
      result = VALUE #( BASE result (
        %tky = code-%tky
        %update = if_abap_behv=>auth-unauthorized
        %update-message = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = 'You can only edit codes you created'
        )
      ) ).
    ENDIF.
    
    " 시스템 코드는 삭제 불가
    IF code-IsSystem = 'X'.
      result = VALUE #( BASE result (
        %tky = code-%tky
        %delete = if_abap_behv=>auth-unauthorized
      ) ).
    ELSE.
      result = VALUE #( BASE result (
        %tky = code-%tky
        %delete = if_abap_behv=>auth-allowed
      ) ).
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

---

## 에러 처리 및 메시지

### 메시지 유형

| Severity | 설명 | UI 동작 |
|----------|------|---------|
| `severity-error` | 에러 (저장 차단) | 빨간색 메시지, 저장 불가 |
| `severity-warning` | 경고 (저장 가능) | 노란색 메시지, 저장 가능 |
| `severity-information` | 정보 | 파란색 메시지 |
| `severity-success` | 성공 | 초록색 메시지 |

### 메시지 생성 방법

#### 1. 텍스트 직접 입력
```abap
APPEND VALUE #( 
  %tky = code-%tky
  %msg = new_message_with_text( 
    severity = if_abap_behv_message=>severity-error
    text = |Invalid code group: { code-CodeGroup }|
  )
) TO reported-zreacode.
```

#### 2. 메시지 클래스 사용
```abap
APPEND VALUE #( 
  %tky = code-%tky
  %msg = NEW zcm_code_messages(
    severity = if_abap_behv_message=>severity-error
    textid = zcm_code_messages=>invalid_code_group
    code_group = code-CodeGroup
  )
) TO reported-zreacode.
```

#### 3. 필드 레벨 메시지
```abap
APPEND VALUE #( 
  %tky = code-%tky
  %msg = new_message_with_text( 
    severity = if_abap_behv_message=>severity-error
    text = 'Code value is mandatory'
  )
  %element-CodeValue = if_abap_behv=>mk-on  " 필드 강조
) TO reported-zreacode.
```

---

## 테스트 전략

### 1. Unit Test (ABAP Unit)

```abap
CLASS ltc_code_management DEFINITION FINAL 
  FOR TESTING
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
      
      " 테스트 메서드들
      test_create_code FOR TESTING RAISING cx_static_check,
      test_duplicate_code FOR TESTING RAISING cx_static_check,
      test_validate_system_code FOR TESTING RAISING cx_static_check,
      test_activate_code FOR TESTING RAISING cx_static_check.
ENDCLASS.

CLASS ltc_code_management IMPLEMENTATION.

  METHOD class_setup.
    environment = cl_cds_test_environment=>create_for_multiple_cds(
      i_for_entities = VALUE #(
        ( i_for_entity = 'ZR_EACODE' )
      )
    ).
  ENDMETHOD.

  METHOD class_teardown.
    environment->destroy( ).
  ENDMETHOD.

  METHOD setup.
    environment->clear_doubles( ).
  ENDMETHOD.

  METHOD teardown.
    ROLLBACK ENTITIES.
  ENDMETHOD.

  METHOD test_create_code.
    " Given
    DATA(code_to_create) = VALUE ztea_code(
      code_group = 'COUNTRY'
      code_value = 'KR'
      code_name_ko = '대한민국'
      is_active = 'X'
    ).

    " When
    MODIFY ENTITIES OF zr_eacode
      ENTITY zreacode
      CREATE FIELDS ( code_group code_value code_name_ko is_active )
      WITH VALUE #( ( %cid = 'CID1'
                      code_group = code_to_create-code_group
                      code_value = code_to_create-code_value
                      code_name_ko = code_to_create-code_name_ko
                      is_active = code_to_create-is_active ) )
      MAPPED DATA(mapped)
      FAILED DATA(failed)
      REPORTED DATA(reported).

    COMMIT ENTITIES.

    " Then
    cl_abap_unit_assert=>assert_initial(
      act = failed
      msg = 'Code creation should succeed'
    ).

    READ ENTITIES OF zr_eacode
      ENTITY zreacode
      FIELDS ( code_group code_value )
      WITH VALUE #( ( %tky = mapped-zreacode[ 1 ]-%tky ) )
      RESULT DATA(created_codes).

    cl_abap_unit_assert=>assert_equals(
      act = created_codes[ 1 ]-code_group
      exp = 'COUNTRY'
      msg = 'Code group should be COUNTRY'
    ).
  ENDMETHOD.

  METHOD test_duplicate_code.
    " Given: 기존 코드 생성
    MODIFY ENTITIES OF zr_eacode
      ENTITY zreacode
      CREATE FIELDS ( code_group code_value code_name_ko is_active )
      WITH VALUE #( ( %cid = 'CID1'
                      code_group = 'COUNTRY'
                      code_value = 'KR'
                      code_name_ko = '대한민국'
                      is_active = 'X' ) ).
    COMMIT ENTITIES.

    " When: 중복 코드 생성 시도
    MODIFY ENTITIES OF zr_eacode
      ENTITY zreacode
      CREATE FIELDS ( code_group code_value code_name_ko is_active )
      WITH VALUE #( ( %cid = 'CID2'
                      code_group = 'COUNTRY'
                      code_value = 'KR'
                      code_name_ko = '대한민국 (중복)'
                      is_active = 'X' ) )
      FAILED DATA(failed)
      REPORTED DATA(reported).

    " Then: 실패해야 함
    cl_abap_unit_assert=>assert_not_initial(
      act = failed
      msg = 'Duplicate code creation should fail'
    ).
  ENDMETHOD.

ENDCLASS.
```

### 2. Integration Test

Fiori Elements Preview를 통한 수동 테스트:
1. 코드 생성 → Draft 저장 → Activate
2. 코드 수정 → ETag 충돌 테스트
3. 액션 실행 → Side Effects 확인
4. 권한 테스트 → 다른 사용자로 로그인

---

## 모범 사례 (Best Practices)

### 1. Naming Convention

| 객체 유형 | 접두사 | 예시 |
|-----------|--------|------|
| Interface View | ZR_ | ZR_EACODE |
| Consumption View | ZC_ | ZC_EACODE |
| Behavior Definition | ZR_ | ZR_EACODE (동일) |
| Behavior Implementation | ZBP_R_ | ZBP_R_EACODE |
| Service Definition | ZUI_ | ZUI_EACODE |
| Service Binding | ZUI_*_O4 | ZUI_EACODE_O4 |
| Database Table | Z*_* | ZEA_CODE |

### 2. Field Naming

```abap
" ✅ 좋은 예
CodeID           " 명확하고 일관성 있음
CodeGroup
CodeValue
IsActive         " Boolean은 Is/Has 접두사

" ❌ 나쁜 예
ID              " 너무 일반적
Group           " 불명확
Value
Active          " Boolean 의미 불명확
```

### 3. Validation 구조

```abap
" ✅ 단일 책임 원칙
validation __validateCodeGroup__ { ... }   " 코드 그룹만 검증
validation __validateCodeValue__ { ... }   " 코드 값만 검증
validation __checkDuplicateCode__ { ... }  " 중복만 검증

" ❌ 여러 책임
validation __validateAll__ { ... }         " 모든 것을 한 번에
```

### 4. 에러 메시지

```abap
" ✅ 구체적이고 실행 가능한 메시지
'Code value must contain only uppercase letters (A-Z)'
'Duplicate code: COUNTRY-KR already exists'
'Parent code ABC123 not found'

" ❌ 모호하고 도움이 안 되는 메시지
'Invalid input'
'Error occurred'
'Please check your data'
```

### 5. Action 설계

```abap
" ✅ 명확한 액션 이름
action setActive result [1] $self;
action setInactive result [1] $self;
action copyCode result [1] $self;

" ❌ 모호한 액션 이름
action toggle result [1] $self;
action process result [1] $self;
action execute result [1] $self;
```

---

## 확장 가능성

### extensible 키워드의 활용

```abap
managed implementation in class ZBP_R_EACODE unique;
strict ( 2 );
with draft;
extensible;  " ← 확장 가능
```

### 확장 시나리오

#### 1. 새 필드 추가

```abap
" 기본 테이블에 필드 추가
ALTER TABLE zea_code ADD code_desc_long VARCHAR(255);

" CDS View 확장
EXTEND VIEW ZR_EACODE WITH
{
  @EndUserText.label: 'Long Description'
  code_desc_long as CodeDescLong
}

" Behavior 확장
EXTEND BEHAVIOR FOR ZR_EACODE
{
  field ( mandatory ) CodeDescLong;
  
  validation validateDescLength on save {
    field CodeDescLong; create; update;
  }
}
```

#### 2. 새 액션 추가

```abap
EXTEND BEHAVIOR FOR ZR_EACODE
{
  action ( features : instance ) archiveCode result [1] $self;
  
  side effects
  {
    action archiveCode affects field IsActive, field IsArchived;
  }
}
```

#### 3. 새 연관 추가

```abap
EXTEND VIEW ZR_EACODE WITH ASSOCIATION
{
  @EndUserText.label: 'Code History'
  _History : redirected to composition child ZR_EACODE_HISTORY on
    $projection.CodeID = _History.CodeID
}
```

---

## 문제 해결 (Troubleshooting)

### 일반적인 문제와 해결책

#### 1. Draft가 활성화되지 않음

**증상:**
```
Error: Entity cannot be activated
```

**원인 및 해결:**
- Validation 실패 확인
- `reported` 테이블에서 에러 메시지 확인
- ETag 충돌 확인

#### 2. Side Effects가 작동하지 않음

**증상:**
- 필드 변경 후 UI가 자동 갱신되지 않음

**해결:**
```abap
" Behavior Definition에서 확인
side effects
{
  field SourceField affects field TargetField;  " 올바른 필드명 확인
}

" Service Definition에서 Side Effects 노출 확인
@UI.sideEffects: true
```

#### 3. Lock 에러

**증상:**
```
Error: Record is locked by another user
```

**해결:**
```abap
" 프로그램에서 Lock 해제
CALL FUNCTION 'ENQUEUE_EZEA_CODE'
  EXPORTING
    code_id = lv_code_id.
```

#### 4. UUID가 생성되지 않음

**증상:**
- CodeID가 비어있음

**해결:**
```abap
" Behavior Definition 확인
field ( numbering : managed ) CodeID;  " 추가 필요

" Early Numbering 메서드 구현 확인
METHOD earlynumbering_create.
  " UUID 생성 로직
ENDMETHOD.
```

---

## 추가 학습 자료

### SAP 공식 문서
- [ABAP RESTful Application Programming Model](https://help.sap.com/docs/abap-cloud/abap-rap)
- [Behavior Definition](https://help.sap.com/docs/abap-cloud/abap-rap/behavior-definition)
- [Draft Handling](https://help.sap.com/docs/abap-cloud/abap-rap/draft-handling)

### 권장 학습 경로
1. RAP 기본 개념
2. CDS View 생성
3. Behavior Definition 작성
4. Behavior Implementation 구현
5. Service Definition/Binding
6. Fiori Elements 연동

---

## 요약

### 핵심 포인트

1. **Managed Scenario**: RAP이 대부분의 작업을 자동화
2. **Draft 기능**: 사용자 친화적인 편집 경험 제공
3. **Validations**: 데이터 품질 보장
4. **Determinations**: 자동화된 비즈니스 로직
5. **Actions**: 커스텀 비즈니스 작업
6. **Side Effects**: 반응형 UI 구현
7. **Extensible**: 미래 확장 가능

### 이 Behavior Definition의 장점

✅ **선언적 프로그래밍**: 코드보다 설정으로 로직 정의  
✅ **자동화**: CRUD, Lock, ETag, 감사 필드 자동 관리  
✅ **일관성**: SAP 표준 패턴 준수  
✅ **확장성**: 필드/액션 추가 용이  
✅ **유지보수성**: 구조화되고 명확한 코드  
✅ **성능**: 최적화된 DB 접근  
✅ **사용자 경험**: Draft, Side Effects로 최상의 UX  

---

## 결론

이 Behavior Definition은 **엔터프라이즈급 공통 코드 관리 시스템**의 모범 사례를 보여줍니다.

**주요 특징:**
- 계층 구조 지원
- 시스템 코드 보호
- Draft를 통한 안전한 편집
- 실시간 UI 갱신
- 포괄적인 유효성 검증
- 확장 가능한 아키텍처

이 가이드를 참고하여 자신만의 SAP RAP 애플리케이션을 개발하실 수 있습니다! 🚀

---

## GS RAP Skills 연계 가이드

이 Behavior Definition은 **9개의 GS RAP Skills**와 함께 사용하여 더욱 강력한 기능을 구현할 수 있습니다.

### Skills 적용 시나리오

#### 1. History 추적 추가 (gs-rap-history-pattern)

**요구사항:**
```
"모든 코드 변경 이력을 추적하고 싶습니다."
```

**적용 결과:**
```abap
" ZEA_CODE_HIST 테이블 자동 생성
" save_modified 메서드에 이력 저장 로직 추가
" 변경/삭제 이력 자동 기록
```

**사용 방법:**
```
Skill(gs-rap-history-pattern)
엔티티: ZR_EACODE
이력 테이블명: ZEA_CODE_HIST
추적 필드: CodeGroup, CodeValue, CodeNameKo, IsActive
```

#### 2. 복잡한 계산 로직 (gs-rap-table-function)

**요구사항:**
```
"코드별 사용 빈도를 HANA에서 계산하고 싶습니다."
```

**적용 결과:**
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
define table function ZI_EACODE_USAGE_TF
returns {
  CodeID : abap.char(16);
  CodeGroup : abap.char(20);
  UsageCount : abap.int4;
  LastUsedAt : abap.timestamp;
}
implemented by method ZCL_EACODE_AMDP=>get_code_usage;
```

**사용 방법:**
```
Skill(gs-rap-table-function)
엔티티: ZR_EACODE
계산 로직: 사용 빈도, 최종 사용일
```

#### 3. 배치 작업 및 알림 (gs-rap-app-job)

**요구사항:**
```
"매일 비활성 코드를 자동으로 정리하고 관리자에게 이메일 발송"
```

**적용 결과:**
```abap
CLASS zcl_eacode_job_catalog DEFINITION PUBLIC.
  INTERFACES if_apj_dt_exec_object.
  INTERFACES if_apj_rt_exec_object.
ENDCLASS.

CLASS zcl_eacode_job_catalog IMPLEMENTATION.
  METHOD if_apj_rt_exec_object~execute.
    " 1. 비활성 코드 조회
    " 2. 정리 작업 수행
    " 3. 이메일 발송
  ENDMETHOD.
ENDCLASS.
```

**사용 방법:**
```
Skill(gs-rap-app-job)
작업명: CLEANUP_INACTIVE_CODES
스케줄: 매일 자정
이메일: admin@company.com
```

#### 4. 고급 검증 로직 (gs-rap-advanced-validation)

**요구사항:**
```
"CodeValue는 영문 대문자와 숫자만 허용 (정규표현식)"
```

**적용 결과:**
```abap
METHOD validatecodevalue.
  READ ENTITIES OF zr_eacode IN LOCAL MODE
    ENTITY zreacode
      FIELDS ( codevalue )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_codes).

  LOOP AT lt_codes INTO DATA(ls_code).
    " 정규표현식 검증
    IF ls_code-codevalue CN 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'.
      APPEND VALUE #(
        %tky = ls_code-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '코드 값은 영문 대문자와 숫자만 허용됩니다.'
        )
        %element-codevalue = if_abap_behv=>mk-on
      ) TO reported-zreacode.
      APPEND VALUE #( %tky = ls_code-%tky ) TO failed-zreacode.
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

**사용 방법:**
```
Skill(gs-rap-advanced-validation)
필드: CodeValue
검증 규칙: 정규표현식 ^[A-Z0-9]+$
```

#### 5. 외부 시스템 REST API 연동 (gs-rap-http-service)

**요구사항:**
```
"외부 시스템에서 코드 정보를 REST API로 조회하고 싶습니다."
```

**적용 결과:**
```abap
CLASS zcl_eacode_http_service DEFINITION PUBLIC.
  INTERFACES if_http_service_extension.
ENDCLASS.

CLASS zcl_eacode_http_service IMPLEMENTATION.
  METHOD if_http_service_extension~handle_request.
    " GET /codes?group=COUNTRY
    DATA(lv_group) = request->get_form_field( 'group' ).
    
    " 코드 조회
    SELECT FROM zea_code
      FIELDS code_group, code_value, code_name_ko
      WHERE code_group = @lv_group
      INTO TABLE @DATA(lt_codes).
    
    " JSON 응답
    response->set_text(
      /ui2/cl_json=>serialize(
        data = lt_codes
        compress = abap_true
      )
    ).
  ENDMETHOD.
ENDCLASS.
```

**HTTP Service 정의:**
```xml
<service_definition>
  <name>ZEACODE_HTTP</name>
  <path>/codes</path>
  <handler>ZCL_EACODE_HTTP_SERVICE</handler>
</service_definition>
```

**사용 방법:**
```
Skill(gs-rap-http-service)
엔드포인트: /codes
HTTP Method: GET, POST
인증: Basic Auth
```

#### 6. 일괄 처리 액션 (gs-rap-deep-action)

**요구사항:**
```
"여러 코드를 한 번에 선택해서 일괄 활성화/비활성화"
```

**Abstract Entity 정의:**
```cds
@EndUserText.label: 'Bulk Code Update Parameters'
define abstract entity ZD_BULK_CODE_UPDATE {
  @EndUserText.label: 'Target Status'
  target_status : abap.char(1);
  
  @EndUserText.label: 'Reason'
  reason : abap.char(255);
  
  @EndUserText.label: 'Code IDs'
  code_ids : abap.string(0);
}
```

**Deep Action 구현:**
```abap
action bulkUpdateStatus parameter ZD_BULK_CODE_UPDATE result [*] $self;

METHOD bulkupdatestatus.
  DATA lt_code_ids TYPE TABLE OF abap.char16.
  
  " 파라미터에서 코드 ID 목록 추출
  SPLIT keys[ 1 ]-%param-code_ids AT ',' INTO TABLE lt_code_ids.
  
  " 일괄 업데이트
  MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
    ENTITY zreacode
      UPDATE FIELDS ( isactive )
      WITH VALUE #(
        FOR lv_id IN lt_code_ids (
          %key-codeid = lv_id
          isactive = keys[ 1 ]-%param-target_status
        )
      )
    REPORTED reported
    FAILED failed.
  
  " 결과 반환
  READ ENTITIES OF zr_eacode IN LOCAL MODE
    ENTITY zreacode
      ALL FIELDS
      WITH VALUE #( FOR lv_id IN lt_code_ids ( %key-codeid = lv_id ) )
    RESULT DATA(lt_result).
  
  result = VALUE #(
    FOR ls_result IN lt_result (
      %tky = ls_result-%tky
      %param = ls_result
    )
  ).
ENDMETHOD.
```

**사용 방법:**
```
Skill(gs-rap-deep-action)
액션명: bulkUpdateStatus
파라미터: Code IDs, Target Status, Reason
```

### Skills 조합 패턴

#### 패턴 A: 완전한 Master 엔티티
```
1. gs-rap-draft-pattern (기본 Draft)
2. gs-rap-instance-features (동적 필드 제어)
3. gs-rap-advanced-validation (고급 검증)
4. gs-rap-history-pattern (변경 이력)
```

#### 패턴 B: 외부 연동 엔티티
```
1. gs-rap-http-service (REST API)
2. gs-rap-deep-action (일괄 처리)
3. gs-rap-history-pattern (처리 이력)
```

#### 패턴 C: 배치 + 알림
```
1. gs-rap-app-job (스케줄링)
2. gs-rap-table-function (집계 계산)
3. Email 발송 (내장)
```

---

## 도메인과 데이터 엘리먼트 관리 가이드

### 개념 이해

#### 도메인 (Domain)
**기술적 특성을 정의하는 재사용 가능한 객체**

```
도메인: ZD_CODE_GROUP
├─ 데이터 타입: CHAR
├─ 길이: 20
├─ 대소문자 구분: Yes
└─ 고정값 (Fixed Values):
   ├─ COUNTRY = '국가'
   ├─ CURRENCY = '통화'
   └─ STATUS = '상태'
```

**특징:**
- 데이터 타입과 길이만 정의
- 고정값(Value Range) 설정 가능
- 여러 데이터 엘리먼트에서 재사용
- F4 Help 제공 (고정값 설정 시)

#### 데이터 엘리먼트 (Data Element)
**의미적 특성을 정의하는 객체**

```
데이터 엘리먼트: ZE_CODE_GROUP
├─ 도메인: ZD_CODE_GROUP
├─ 필드 레이블:
│  ├─ Short: 코드그룹
│  ├─ Medium: 코드 그룹
│  ├─ Long: 공통 코드 그룹
│  └─ Heading: 그룹
├─ Search Help: (Optional)
└─ 문서화: "공통 코드를 그룹화하는 식별자"
```

**특징:**
- 비즈니스 의미 부여
- 다국어 레이블 제공
- Search Help 연결
- 문서화 및 설명

### 계층 구조

```
테이블 필드 (ZEA_CODE-CODE_GROUP)
    ↓ 참조
데이터 엘리먼트 (ZE_CODE_GROUP)
    ↓ 사용
도메인 (ZD_CODE_GROUP)
    ↓ 기반
기본 타입 (CHAR, NUMC, INT4, etc.)
```

### 명명 규칙

#### 1. 도메인 명명 규칙

| 패턴 | 예시 | 설명 |
|------|------|------|
| `ZD_[PURPOSE]` | `ZD_CODE_GROUP` | 일반 도메인 |
| `ZD_[ENTITY]_[FIELD]` | `ZD_CODE_VALUE` | 특정 필드용 |
| `ZD_AMOUNT` | `ZD_AMOUNT` | 금액 (통화 연계) |
| `ZD_QUANTITY` | `ZD_QUANTITY` | 수량 (단위 연계) |
| `ZD_FLAG` | `ZD_FLAG` | Boolean (X/' ') |
| `ZD_TIMESTAMP` | `ZD_TIMESTAMP` | 타임스탬프 |

**금액/수량 도메인 특별 규칙:**
```abap
" 금액 도메인
Domain: ZD_AMOUNT
  Data Type: CURR
  Length: 15
  Decimal: 2
  Reference Table: TCURC
  Reference Field: WAERS

" 수량 도메인
Domain: ZD_QUANTITY
  Data Type: QUAN
  Length: 13
  Decimal: 3
  Reference Table: T006
  Reference Field: MSEHI
```

#### 2. 데이터 엘리먼트 명명 규칙

| 패턴 | 예시 | 설명 |
|------|------|------|
| `ZE_[ENTITY]_[FIELD]` | `ZE_CODE_GROUP` | 엔티티별 필드 |
| `ZE_[COMMON]` | `ZE_DESCRIPTION` | 공통 필드 |
| `ZE_[TYPE]_ID` | `ZE_CODE_ID` | ID 필드 |
| `ZE_[TYPE]_NAME` | `ZE_CODE_NAME_KO` | 이름 필드 |
| `ZE_[TYPE]_FLAG` | `ZE_ACTIVE_FLAG` | 플래그 필드 |

### 재사용 전략

#### 전략 1: 공통 도메인 라이브러리

**기본 도메인 세트:**
```abap
" 1. 식별자 도메인
ZD_UUID         -> CHAR(16)  " UUID 형식
ZD_CODE         -> CHAR(20)  " 일반 코드
ZD_CODE_SHORT   -> CHAR(10)  " 짧은 코드
ZD_CODE_LONG    -> CHAR(40)  " 긴 코드

" 2. 텍스트 도메인
ZD_TEXT_SHORT   -> CHAR(40)  " 짧은 텍스트
ZD_TEXT_MEDIUM  -> CHAR(100) " 중간 텍스트
ZD_TEXT_LONG    -> CHAR(255) " 긴 텍스트
ZD_DESCRIPTION  -> STRING    " 설명 (무제한)

" 3. 숫자 도메인
ZD_INT4         -> INT4      " 정수
ZD_DECIMAL_2    -> DEC(15,2) " 소수점 2자리
ZD_DECIMAL_3    -> DEC(13,3) " 소수점 3자리
ZD_PERCENTAGE   -> DEC(5,2)  " 퍼센트 (0.00~100.00)

" 4. 날짜/시간 도메인
ZD_DATE         -> DATS      " 날짜
ZD_TIME         -> TIMS      " 시간
ZD_TIMESTAMP    -> TIMESTAMPL " 타임스탬프

" 5. 플래그 도메인
ZD_FLAG         -> CHAR(1)   " X/' '
ZD_YESNO        -> CHAR(1)   " Y/N
  Fixed Values:
    Y = '예'
    N = '아니오'

" 6. 금액/수량 도메인
ZD_AMOUNT       -> CURR(15,2) with TCURC
ZD_QUANTITY     -> QUAN(13,3) with T006
ZD_PRICE        -> CURR(11,2) with TCURC

" 7. 통신 도메인
ZD_EMAIL        -> CHAR(241)  " RFC 5321 표준
ZD_PHONE        -> CHAR(30)
ZD_URL          -> CHAR(255)
```

#### 전략 2: 엔티티별 데이터 엘리먼트

**코드 관리 엔티티 예시:**
```abap
" 코드 엔티티 데이터 엘리먼트
ZE_CODE_ID           -> ZD_UUID
ZE_CODE_GROUP        -> ZD_CODE
ZE_CODE_VALUE        -> ZD_CODE
ZE_CODE_NAME_KO      -> ZD_TEXT_MEDIUM
ZE_CODE_NAME_EN      -> ZD_TEXT_MEDIUM
ZE_CODE_DESCRIPTION  -> ZD_DESCRIPTION
ZE_CODE_SORT_ORDER   -> ZD_INT4
ZE_CODE_ACTIVE_FLAG  -> ZD_FLAG
ZE_CODE_SYSTEM_FLAG  -> ZD_FLAG
```

### 고정값 (Fixed Values) 설정

#### 방법 1: 도메인에서 직접 설정

**시나리오:** 변하지 않는 시스템 코드

```abap
도메인: ZD_CODE_STATUS
  Data Type: CHAR(1)
  Length: 1
  
고정값:
  O = 'Open (열림)'
  A = 'Approved (승인됨)'
  X = 'Rejected (거부됨)'
  C = 'Completed (완료됨)'
```

**장점:**
- F4 Help 자동 제공
- 입력 검증 자동 수행
- 성능 우수

**단점:**
- 수정 시 개발 필요
- 다국어 제한적
- 사용자가 추가 불가

#### 방법 2: Value Help (Customizing Table)

**시나리오:** 사용자가 관리 가능한 코드

```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
define view entity ZI_CODE_STATUS_VH
  as select from zea_code
{
  @ObjectModel.text.element: ['StatusText']
  key code_value as Status,
  
  @Semantics.text: true
  code_name_ko as StatusText
}
where
  code_group = 'STATUS'
  and is_active = 'X';
```

**CDS View에서 사용:**
```cds
@Consumption.valueHelpDefinition: [{
  entity: {
    name: 'ZI_CODE_STATUS_VH',
    element: 'Status'
  },
  additionalBinding: [{
    localElement: 'StatusText',
    element: 'StatusText',
    usage: #RESULT
  }]
}]
Status;
```

**장점:**
- 런타임 수정 가능
- 완전한 다국어 지원
- 사용자 관리 가능
- 확장 가능

**단점:**
- 추가 테이블 필요
- DB 조회 오버헤드
- 입력 검증 로직 필요

#### 방법 3: Domain + DDIC Search Help

**복합 Value Help (여러 필드 검색):**
```abap
" Search Help: ZSH_CUSTOMER
SEARCH HELP ZSH_CUSTOMER
  FOR TABLE KNA1
  PARAMETER:
    KUNNR EXPORT DEFAULT,
    NAME1,
    ORT01,
    LAND1.
```

**데이터 엘리먼트에 연결:**
```
데이터 엘리먼트: ZE_CUSTOMER_ID
  Domain: ZD_CODE
  Search Help: ZSH_CUSTOMER
```

### 실전 예제

#### 예제 1: 기본 코드 관리 시스템

**1. 도메인 생성**
```abap
" 파일: zd_code_group.doma.xml
@EndUserText.label: '코드 그룹'
@AbapCatalog.sqlDataType.dataType: 'CHAR'
@AbapCatalog.sqlDataType.length: 20
define domain ZD_CODE_GROUP {
  @EndUserText.label: '코드 그룹'
}

" 파일: zd_code_value.doma.xml
@EndUserText.label: '코드 값'
@AbapCatalog.sqlDataType.dataType: 'CHAR'
@AbapCatalog.sqlDataType.length: 20
define domain ZD_CODE_VALUE {
  @EndUserText.label: '코드 값'
}
```

**2. 데이터 엘리먼트 생성**
```abap
" 파일: ze_code_group.dtel.xml
@EndUserText.label: '코드 그룹'
@EndUserText.quickInfo: '공통 코드를 그룹화하는 식별자'
define type ZE_CODE_GROUP {
  domain: ZD_CODE_GROUP;
  
  @EndUserText.label: '코드그룹'
  @EndUserText.heading: '그룹'
  field_label: {
    short: '코드그룹',
    medium: '코드 그룹',
    long: '공통 코드 그룹'
  };
}

" 파일: ze_code_value.dtel.xml
@EndUserText.label: '코드 값'
@EndUserText.quickInfo: '공통 코드의 고유 식별 값'
define type ZE_CODE_VALUE {
  domain: ZD_CODE_VALUE;
  
  @EndUserText.label: '코드값'
  @EndUserText.heading: '값'
  field_label: {
    short: '코드값',
    medium: '코드 값',
    long: '공통 코드 값'
  };
}
```

**3. 테이블에서 사용**
```abap
@EndUserText.label: '공통 코드'
@AbapCatalog.tableCategory: #TRANSPARENT
define table ZEA_CODE {
  key client : abap.clnt not null;
  key code_id : sysuuid_x16 not null;
  
  @EndUserText.label: '코드 그룹'
  code_group : ze_code_group not null;
  
  @EndUserText.label: '코드 값'
  code_value : ze_code_value not null;
  
  @EndUserText.label: '코드명(한글)'
  code_name_ko : ze_code_name_ko not null;
  
  ...
}
```

#### 예제 2: 플래그 필드 표준화

**도메인 (고정값 포함):**
```abap
도메인: ZD_ACTIVE_FLAG
  Data Type: CHAR(1)
  Length: 1
  
고정값:
  'Y' = '활성'
  'N' = '비활성'
  
초기값: 'Y'
```

**데이터 엘리먼트:**
```abap
데이터 엘리먼트: ZE_ACTIVE_FLAG
  Domain: ZD_ACTIVE_FLAG
  
  필드 레이블:
    Short: 활성
    Medium: 활성 여부
    Long: 활성화 상태
    Heading: 상태
```

**CDS View에서 사용:**
```cds
define view entity ZI_EACODE as select from zea_code {
  key code_id as CodeID,
  
  @EndUserText.label: '활성 여부'
  is_active as IsActive,
  
  " Boolean 표시용 계산 필드
  @Semantics.boolean: true
  case is_active
    when 'Y' then cast('X' as abap.char(1))
    else cast(' ' as abap.char(1))
  end as IsActiveBoolean,
  
  " 텍스트 표시용 계산 필드
  case is_active
    when 'Y' then '활성'
    when 'N' then '비활성'
    else ''
  end as IsActiveText
}
```

#### 예제 3: 금액 필드 (통화 연계)

**도메인:**
```abap
도메인: ZD_AMOUNT
  Data Type: CURR
  Length: 15
  Decimal: 2
  Currency/Unit Key:
    Reference Table: TCURC
    Reference Field: WAERS
```

**데이터 엘리먼트:**
```abap
ZE_BOOKING_FEE -> ZD_AMOUNT
ZE_TOTAL_PRICE -> ZD_AMOUNT
ZE_DISCOUNT_AMOUNT -> ZD_AMOUNT
```

**테이블 정의:**
```abap
define table ZTRAVEL {
  ...
  
  @Semantics.amount.currencyCode: 'currency_code'
  booking_fee : ze_booking_fee;
  
  @Semantics.amount.currencyCode: 'currency_code'
  total_price : ze_total_price;
  
  @Semantics.currencyCode: true
  currency_code : /dmo/currency_code;
}
```

**CDS View:**
```cds
define view entity ZI_TRAVEL as select from ztravel {
  key travel_id as TravelID,
  
  @Semantics.amount.currencyCode: 'CurrencyCode'
  booking_fee as BookingFee,
  
  @Semantics.amount.currencyCode: 'CurrencyCode'
  total_price as TotalPrice,
  
  @Semantics.currencyCode: true
  currency_code as CurrencyCode
}
```

### 모범 사례 (Best Practices)

#### 1. 재사용 우선 원칙

```
✅ DO:
- 공통 도메인 라이브러리 구축
- 유사한 필드는 같은 도메인 사용
- 엔티티별 데이터 엘리먼트 생성

❌ DON'T:
- 필드마다 새 도메인 생성
- 도메인을 직접 테이블에 참조
- 데이터 엘리먼트 없이 도메인만 사용
```

#### 2. 명명 규칙 일관성

```
✅ 일관된 패턴:
ZD_CODE_GROUP      (도메인)
ZE_CODE_GROUP      (데이터 엘리먼트)
CODE_GROUP         (테이블 필드)
CodeGroup          (CDS 필드)

❌ 비일관적:
ZDOMAIN_CODEGROUP
ZCODEGRP
code_grp
CdGrp
```

#### 3. 고정값 vs Customizing 테이블

**고정값 사용 시나리오:**
- 시스템 상수 (변경 없음)
- 5개 이하의 값
- 성능 중요
- 다국어 불필요

**예시:**
```abap
ZD_GENDER: 'M'/'F'/'O'
ZD_PRIORITY: 'H'/'M'/'L'
ZD_BOOLEAN: 'X'/' '
```

**Customizing 테이블 사용 시나리오:**
- 사용자 관리 필요
- 10개 이상의 값
- 다국어 필수
- 동적 추가/삭제

**예시:**
```abap
Country Codes -> ZCUSTOMIZING_COUNTRY
Product Categories -> ZCUSTOMIZING_CATEGORY
Status Codes -> ZEA_CODE (CODE_GROUP='STATUS')
```

#### 4. 문서화

```abap
데이터 엘리먼트: ZE_CODE_GROUP
  
  @EndUserText.label: '코드 그룹'
  @EndUserText.quickInfo: '공통 코드를 그룹화하는 식별자 (예: COUNTRY, CURRENCY)'
  
  설명 문서:
  "이 필드는 공통 코드를 논리적으로 그룹화합니다.
   예시 값:
   - COUNTRY: 국가 코드
   - CURRENCY: 통화 코드
   - STATUS: 상태 코드
   
   사용 규칙:
   - 영문 대문자만 허용
   - 최대 20자
   - 공백 불가"
```

#### 5. 금액/수량 필드 표준화

```abap
" ✅ 올바른 방법: Semantics 사용
@Semantics.amount.currencyCode: 'CurrencyCode'
amount : ze_amount;

@Semantics.currencyCode: true
currency_code : /dmo/currency_code;

" ✅ 올바른 방법: 수량 단위
@Semantics.quantity.unitOfMeasure: 'Unit'
quantity : ze_quantity;

@Semantics.unitOfMeasure: true
unit : /dmo/unit_of_measure;

" ❌ 잘못된 방법: 연계 없이 사용
amount : ze_amount;  " Currency 필드 누락!
```

### 마이그레이션 전략

#### 기존 시스템 정리

**1단계: 현황 분석**
```sql
-- 도메인 사용 빈도 분석
SELECT domname, COUNT(*) as usage_count
FROM dd04l
WHERE domname LIKE 'Z%'
GROUP BY domname
ORDER BY usage_count DESC;

-- 중복 도메인 찾기 (같은 특성)
SELECT d1.domname, d2.domname, d1.datatype, d1.leng
FROM dd01l as d1
INNER JOIN dd01l as d2
  ON d1.datatype = d2.datatype
  AND d1.leng = d2.leng
  AND d1.domname < d2.domname
WHERE d1.domname LIKE 'Z%'
  AND d2.domname LIKE 'Z%';
```

**2단계: 표준 도메인 생성**
```abap
" 공통 라이브러리 도메인
ZD_CODE -> CHAR(20)
ZD_TEXT_SHORT -> CHAR(40)
ZD_TEXT_MEDIUM -> CHAR(100)
ZD_UUID -> CHAR(16)
...
```

**3단계: 점진적 마이그레이션**
```
신규 개발:
  → 표준 도메인 사용 (필수)
  
기존 코드 수정:
  → 가능하면 표준 도메인으로 변경
  
레거시 코드:
  → 그대로 유지 (호환성)
```

### 품질 체크리스트

#### 도메인 생성 시
```
□ 명명 규칙 준수 (ZD_*)
□ 적절한 데이터 타입 선택
□ 길이 최적화 (너무 크지 않게)
□ 고정값 필요 여부 검토
□ 재사용 가능성 평가
□ 유사 도메인 존재 여부 확인
□ 금액/수량은 참조 테이블 설정
```

#### 데이터 엘리먼트 생성 시
```
□ 명명 규칙 준수 (ZE_*)
□ 올바른 도메인 참조
□ 4가지 레이블 모두 작성 (Short/Medium/Long/Heading)
□ Quick Info 작성
□ Search Help 필요 시 연결
□ 문서화 작성 (사용 예시 포함)
□ 한글 레이블 작성
```

#### 테이블 필드 정의 시
```
□ 데이터 엘리먼트 사용 (도메인 직접 참조 금지)
□ NOT NULL 제약 조건 검토
□ 기본값 설정 검토
□ 인덱스 필요 여부 검토
□ 금액 필드는 통화 필드와 쌍으로
□ 수량 필드는 단위 필드와 쌍으로
```

### 도구 및 자동화

#### ABAP Development Tools (ADT) 팁

**1. 도메인 빠른 생성**
```
1. Package Explorer에서 우클릭
2. New > Other ABAP Repository Object
3. Dictionary > Domain
4. 템플릿 선택 (Character, Numeric, etc.)
```

**2. 데이터 엘리먼트 템플릿**
```abap
@EndUserText.label: '[레이블]'
@EndUserText.quickInfo: '[상세 설명]'
define type ZE_[NAME] {
  domain: ZD_[DOMAIN];
}
```

**3. 일괄 생성 스크립트**
```abap
CLASS zcl_domain_generator DEFINITION PUBLIC.
  PUBLIC SECTION.
    METHODS generate_standard_domains.
ENDCLASS.

CLASS zcl_domain_generator IMPLEMENTATION.
  METHOD generate_standard_domains.
    DATA lt_domains TYPE TABLE OF ...
    
    " 표준 도메인 정의
    lt_domains = VALUE #(
      ( name = 'ZD_CODE'        type = 'CHAR' length = 20 )
      ( name = 'ZD_TEXT_SHORT'  type = 'CHAR' length = 40 )
      ( name = 'ZD_TEXT_MEDIUM' type = 'CHAR' length = 100 )
      ( name = 'ZD_UUID'        type = 'CHAR' length = 16 )
    ).
    
    " 도메인 생성 로직
    LOOP AT lt_domains INTO DATA(ls_domain).
      " XMI API 또는 RFC를 통한 생성
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

---

## 실전 체크리스트

### 개발 전 점검사항

#### 1. 요구사항 명확화
```
□ 비즈니스 목적이 명확한가?
□ 핵심 엔티티가 정의되었는가?
□ CRUD 범위가 결정되었는가?
□ 검증 규칙이 문서화되었는가?
□ 권한 정책이 정의되었는가?
```

#### 2. 데이터 모델 설계
```
□ 테이블 명명 규칙 준수?
□ 키 전략 결정 (UUID vs 자연키)?
□ 감사 필드 포함?
□ 연관 관계 정의?
□ 인덱스 설계 완료?
```

#### 3. Behavior Definition
```
□ Managed vs Unmanaged 선택?
□ Draft 필요 여부?
□ Early vs Late Numbering?
□ ETag/Lock 전략?
□ Authorization 수준?
```

#### 4. UI 설계
```
□ List Report 필드 선정?
□ Object Page 구조 설계?
□ Facet 구성?
□ Value Help 정의?
□ Actions 배치 계획?
```

### 개발 중 점검사항

#### 1. CDS View
```
□ Interface View 생성?
□ Consumption View 생성?
□ Associations 정의?
□ UI Annotations 추가?
□ @Search 활성화?
```

#### 2. Behavior Implementation
```
□ Validations 구현?
□ Determinations 구현?
□ Actions 구현?
□ Features 구현?
□ Side Effects 정의?
```

#### 3. 서비스
```
□ Service Definition 생성?
□ Service Binding 생성?
□ Preview 확인?
□ Metadata 확인?
```

### 테스트 체크리스트

#### 1. Unit Test
```
□ CREATE 테스트?
□ UPDATE 테스트?
□ DELETE 테스트?
□ Validation 테스트?
□ Action 테스트?
```

#### 2. Integration Test
```
□ Draft 저장/활성화?
□ ETag 충돌 처리?
□ Lock 경합 처리?
□ Side Effects 동작?
□ 권한 체크?
```

#### 3. Performance Test
```
□ 대용량 데이터 테스트?
□ SQL 쿼리 최적화?
□ 응답 시간 측정?
□ 메모리 사용량 확인?
```

---

## 참고 자료

### 공식 문서
- [SAP RAP 공식 가이드](https://help.sap.com/docs/abap-cloud/abap-rap)
- [Behavior Definition 문법](https://help.sap.com/docs/abap-cloud/abap-rap/behavior-definition)
- [Draft Handling](https://help.sap.com/docs/abap-cloud/abap-rap/draft-handling)
- [Side Effects](https://help.sap.com/docs/abap-cloud/abap-rap/side-effects)

### GitHub 리포지토리
- [ABAP Cheat Sheets](https://github.com/SAP-samples/abap-cheat-sheets)
- [RAP Workshops](https://github.com/SAP-samples/abap-platform-rap-workshops)
- [Fiori Feature Showcase](https://github.com/SAP-samples/abap-platform-fiori-feature-showcase)

### 학습 자료
- [openSAP RAP 코스](https://open.sap.com/courses/cp13)
- [RAP100 Workshop](learning_resources/abap-platform-rap100/)
- [RAP110 Workshop](learning_resources/abap-platform-rap110/)

### 회사 내부 자료
- MCP 서버: `sap-rap-analyzer`
- Skills 정의: `.claude/skills/gs-rap-*/`
- 요구사항 템플릿: `.kiro/specs/sap-rap-pattern-analyzer/`

---

## 용어 사전

### RAP 핵심 용어

| 용어 | 영문 | 설명 |
|------|------|------|
| 행위 정의 | Behavior Definition | 비즈니스 로직을 선언적으로 정의하는 파일 (BDEF) |
| 행위 구현 | Behavior Implementation | 실제 로직을 구현하는 ABAP 클래스 |
| 관리형 | Managed | RAP이 CRUD를 자동 처리 |
| 비관리형 | Unmanaged | 개발자가 CRUD를 직접 구현 |
| 임시저장 | Draft | 활성화 전 임시 저장 기능 |
| 이택 | ETag | 낙관적 잠금 메커니즘 (변경 감지) |
| 연관 | Association | 엔티티 간 관계 정의 |
| 구성 | Composition | 부모-자식 종속 관계 |

### Behavior 용어

| 용어 | 영문 | 설명 |
|------|------|------|
| 유효성 검증 | Validation | 데이터 저장 전 검증 로직 |
| 결정 | Determination | 자동 값 설정 로직 |
| 액션 | Action | 사용자 정의 비즈니스 작업 |
| 기능 제어 | Feature Control | 동적 필드/작업 활성화 제어 |
| 부작용 | Side Effects | UI 자동 갱신 트리거 |

### UI 용어

| 용어 | 영문 | 설명 |
|------|------|------|
| 목록 리포트 | List Report | 데이터 목록 화면 |
| 객체 페이지 | Object Page | 상세/편집 화면 |
| 패싯 | Facet | 화면 섹션 그룹 |
| 라인 아이템 | Line Item | 목록의 각 행 |
| 필드 그룹 | Field Group | 필드 묶음 |
| 값 도움 | Value Help | F4 검색 도움말 |

---

**문서 버전**: 2.0  
**최종 업데이트**: 2025-01-09  
**작성자**: Claude (Anthropic)  
**대상 독자**: SAP ABAP/RAP 개발자  
**관련 문서**: [Guide/README.ko.md](../README.ko.md)