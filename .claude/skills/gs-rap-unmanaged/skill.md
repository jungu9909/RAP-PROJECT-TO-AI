---
name: GS RAP Unmanaged
description: Implement Unmanaged RAP behavior where you have full control over READ, LOCK, and persistence. Use when integrating external systems, complex business logic, or when managed behavior is not sufficient.
---

# GS RAP Unmanaged Behavior Skill

이 스킬은 회사의 Unmanaged RAP 패턴을 구현합니다. READ, LOCK, 저장 로직을 직접 구현하여 완전한 제어가 필요한 복잡한 시나리오에 사용합니다.

## When to Use

- 외부 시스템과 통합해야 할 때
- 복잡한 비즈니스 로직이 필요할 때
- Managed behavior로는 표현할 수 없는 로직
- READ, LOCK을 커스터마이즈해야 할 때
- 데이터베이스가 아닌 다른 소스에서 데이터를 가져올 때

## Pattern Components

### 1. Unmanaged BDEF Pattern

**Basic Structure:**
```abap
unmanaged implementation in class zbp_i_importexpensereglist unique;
strict ( 2 );

define behavior for ZI_IMPORTEXPENSEREGLIST
lock master
authorization master ( global, instance )
{
  // No create, update, delete for read-only
  field ( readonly ) SupplierInvoice, FiscalYear;

  // Static Action (not instance action)
  static action confirmAndPostExpense
    deep parameter ZA_CONFRIMANDPOSTEXPNSE_IN_H
    result [0..*] ZA_CONFRIMANDPOSTEXPNSE_OUT;
}
```

**핵심 특징:**
- `unmanaged implementation in class`
- `lock master` (LOCK 메서드 필수)
- `authorization master ( global, instance )`
- READ-only인 경우 create/update/delete 없음
- `static action` 사용 (인스턴스 기반 아님)

### 2. Handler Implementation Pattern

**Complete Handler:**
```abap
CLASS lhc_zi_importexpensereglist DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    " Instance Authorization (선택적)
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR zi_importexpensereglist RESULT result.

    " Global Authorization (선택적)
    METHODS get_global_authorizations FOR GLOBAL AUTHORIZATION
      IMPORTING REQUEST requested_authorizations FOR zi_importexpensereglist RESULT result.

    " READ (필수)
    METHODS read FOR READ
      IMPORTING keys FOR READ zi_importexpensereglist RESULT result.

    " LOCK (필수)
    METHODS lock FOR LOCK
      IMPORTING keys FOR LOCK zi_importexpensereglist.

    " Static Action
    METHODS confirmandpostexpense FOR MODIFY
      IMPORTING keys FOR ACTION zi_importexpensereglist~confirmandpostexpense RESULT result.
ENDCLASS.

CLASS lhc_zi_importexpensereglist IMPLEMENTATION.

  METHOD get_instance_authorizations.
    " Authorization logic (선택적)
  ENDMETHOD.

  METHOD get_global_authorizations.
    " Global authorization logic (선택적)
  ENDMETHOD.

  METHOD read.
    " READ 로직 구현 (필수)
    SELECT * FROM zi_importexpensereglist
      FOR ALL ENTRIES IN @keys
      WHERE supplierinvoice = @keys-SupplierInvoice
        AND fiscalyear = @keys-FiscalYear
      INTO CORRESPONDING FIELDS OF TABLE @result.
  ENDMETHOD.

  METHOD lock.
    " LOCK 로직 구현 (필수)
    " Unmanaged는 lock master이므로 LOCK 메서드 필수
    " 보통 ENQUEUE 함수 호출
  ENDMETHOD.

  METHOD confirmandpostexpense.
    " Action 로직 구현
  ENDMETHOD.

ENDCLASS.
```

### 3. Saver Implementation (Optional)

Unmanaged는 보통 saver가 필요 없지만, 복잡한 시나리오에서는 사용 가능:

```abap
CLASS lsc_zi_importexpensereglist DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS finalize REDEFINITION.
    METHODS check_before_save REDEFINITION.
    METHODS save REDEFINITION.
    METHODS cleanup REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.
ENDCLASS.

CLASS lsc_zi_importexpensereglist IMPLEMENTATION.
  METHOD finalize.
    " 최종 검증
  ENDMETHOD.

  METHOD check_before_save.
    " 저장 전 체크
  ENDMETHOD.

  METHOD save.
    " 실제 저장 로직
  ENDMETHOD.

  METHOD cleanup.
    " Cleanup 로직
  ENDMETHOD.

  METHOD cleanup_finalize.
    " Final cleanup
  ENDMETHOD.
ENDCLASS.
```

## Managed vs Unmanaged Comparison

| 항목 | Managed | Unmanaged |
|------|---------|-----------|
| **READ** | 자동 | 직접 구현 필수 |
| **LOCK** | 자동 | 직접 구현 필수 |
| **CRUD** | 자동 | 직접 구현 |
| **저장** | 자동 또는 saver | saver에서 구현 |
| **사용 시나리오** | 단순 CRUD | 복잡한 로직, 외부 연동 |
| **제어 수준** | 제한적 | 완전 제어 |
| **구현 난이도** | 낮음 | 높음 |

## READ Implementation Patterns

### Pattern 1: Simple SELECT
```abap
METHOD read.
  SELECT * FROM zi_entity
    FOR ALL ENTRIES IN @keys
    WHERE key_field1 = @keys-KeyField1
      AND key_field2 = @keys-KeyField2
    INTO CORRESPONDING FIELDS OF TABLE @result.
ENDMETHOD.
```

### Pattern 2: WITH PRIVILEGED ACCESS
```abap
METHOD read.
  SELECT * FROM zi_entity WITH PRIVILEGED ACCESS
    FOR ALL ENTRIES IN @keys
    WHERE key_field = @keys-KeyField
    INTO CORRESPONDING FIELDS OF TABLE @result.
ENDMETHOD.
```

### Pattern 3: External System Read
```abap
METHOD read.
  LOOP AT keys INTO DATA(key).
    " Call external API
    DATA(external_data) = get_from_external_system( key-KeyField ).

    APPEND VALUE #(
      %tky = key-%tky
      Field1 = external_data-field1
      Field2 = external_data-field2
    ) TO result.
  ENDLOOP.
ENDMETHOD.
```

## LOCK Implementation Patterns

### Pattern 1: Empty Lock (No Lock)
```abap
METHOD lock.
  " No locking required
ENDMETHOD.
```

### Pattern 2: ENQUEUE Function
```abap
METHOD lock.
  LOOP AT keys INTO DATA(key).
    CALL FUNCTION 'ENQUEUE_EZTABLE'
      EXPORTING
        mode_ztable = 'E'
        mandt       = sy-mandt
        key_field   = key-KeyField
      EXCEPTIONS
        foreign_lock = 1
        system_failure = 2
        OTHERS = 3.

    IF sy-subrc <> 0.
      APPEND VALUE #(
        %tky = key-%tky
        %fail = VALUE #( cause = if_abap_behv=>cause-locked )
      ) TO failed-entity.
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

## Authorization Patterns

### Global Authorization
```abap
METHOD get_global_authorizations.
  " 전역 권한 체크
  IF requested_authorizations-%create = if_abap_behv=>mk-on.
    IF has_create_authorization( ).
      result-%create = if_abap_behv=>auth-allowed.
    ELSE.
      result-%create = if_abap_behv=>auth-unauthorized.
    ENDIF.
  ENDIF.
ENDMETHOD.
```

### Instance Authorization
```abap
METHOD get_instance_authorizations.
  " 인스턴스별 권한 체크
  LOOP AT keys INTO DATA(key).
    DATA(user_has_access) = check_user_access( key ).

    APPEND VALUE #(
      %tky = key-%tky
      %update = COND #( WHEN user_has_access THEN if_abap_behv=>auth-allowed
                        ELSE if_abap_behv=>auth-unauthorized )
      %delete = COND #( WHEN user_has_access THEN if_abap_behv=>auth-allowed
                        ELSE if_abap_behv=>auth-unauthorized )
    ) TO result.
  ENDLOOP.
ENDMETHOD.
```

## Static Action Pattern

### BDEF Definition
```abap
define behavior for ZI_Entity
{
  static action myAction
    parameter MyActionInput
    result [0..*] MyActionOutput;
}
```

### Handler Implementation
```abap
METHOD myaction FOR MODIFY
  IMPORTING keys FOR ACTION entity~myaction RESULT result.

  " Static action은 keys가 비어있을 수 있음
  IF keys IS INITIAL.
    " Process without specific instance
  ENDIF.

  LOOP AT keys INTO DATA(key).
    DATA(param) = key-%param.

    " Business logic
    DATA(output) = process_action( param ).

    APPEND VALUE #(
      %cid = key-%cid
      %param = output
    ) TO result.
  ENDLOOP.
ENDMETHOD.
```

## Complete Example

**수입제비용 배부 (Import Expense Allocation):**

### 1. BDEF
```abap
unmanaged implementation in class zbp_i_importexpensereglist unique;
strict ( 2 );

define behavior for ZI_IMPORTEXPENSEREGLIST
lock master
authorization master ( global, instance )
{
  field ( readonly ) SupplierInvoice, FiscalYear;

  static action confirmAndPostExpense
    deep parameter ZA_CONFRIMANDPOSTEXPNSE_IN_H
    result [0..*] ZA_CONFRIMANDPOSTEXPNSE_OUT;
}
```

### 2. Handler
```abap
CLASS lhc_zi_importexpensereglist DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR zi_importexpensereglist RESULT result.

    METHODS read FOR READ
      IMPORTING keys FOR READ zi_importexpensereglist RESULT result.

    METHODS lock FOR LOCK
      IMPORTING keys FOR LOCK zi_importexpensereglist.

    METHODS confirmandpostexpense FOR MODIFY
      IMPORTING keys FOR ACTION zi_importexpensereglist~confirmandpostexpense RESULT result.

    METHODS get_global_authorizations FOR GLOBAL AUTHORIZATION
      IMPORTING REQUEST requested_authorizations FOR zi_importexpensereglist RESULT result.
ENDCLASS.

CLASS lhc_zi_importexpensereglist IMPLEMENTATION.

  METHOD get_instance_authorizations.
    " Authorization logic
  ENDMETHOD.

  METHOD read.
    " Read from view
    SELECT * FROM zi_importexpensereglist WITH PRIVILEGED ACCESS
      FOR ALL ENTRIES IN @keys
      WHERE supplierinvoice = @keys-SupplierInvoice
        AND fiscalyear = @keys-FiscalYear
      INTO CORRESPONDING FIELDS OF TABLE @result.
  ENDMETHOD.

  METHOD lock.
    " No lock required for this scenario
  ENDMETHOD.

  METHOD confirmandpostexpense.
    DATA lv_cid TYPE abp_behv_cid.

    LOOP AT keys INTO DATA(ls_key).
      IF lv_cid IS INITIAL.
        lv_cid = ls_key-%cid.
      ENDIF.

      " Get parameters (deep structure)
      DATA(lt_param) = ls_key-%param-selected.

      " Read data from API
      SELECT * FROM i_suplrinvcitempurordrefapi01 WITH PRIVILEGED ACCESS
        WHERE ( supplierinvoice, fiscalyear )
          IN ( SELECT supplierinvoice, fiscalyear FROM @lt_param AS param )
          AND suplrinvcdeliverycostcndntype = ''
        INTO TABLE @DATA(lt_purordref).

      " Business logic processing
      LOOP AT lt_purordref INTO DATA(ls_purordref).
        APPEND VALUE #(
          %cid = lv_cid
          %param-PurchaseOrder = ls_purordref-purchaseorder
          %param-PurchaseOrderItem = ls_purordref-purchaseorderitem
          " ... other fields
        ) TO result.
      ENDLOOP.
    ENDLOOP.
  ENDMETHOD.

  METHOD get_global_authorizations.
    " Global authorization
  ENDMETHOD.

ENDCLASS.
```

## Best Practices

### 1. READ Method
- 항상 `FOR ALL ENTRIES` 사용
- `WITH PRIVILEGED ACCESS` 필요 시 사용
- 결과를 `result` 테이블에 APPEND

### 2. LOCK Method
- 잠금이 필요 없으면 빈 메서드
- ENQUEUE 함수 사용 권장
- 실패 시 `failed` 테이블에 추가

### 3. Authorization
- Global: 전역 권한 (create 가능 여부 등)
- Instance: 인스턴스별 권한 (특정 데이터 접근 가능 여부)
- 권한 없으면 `auth-unauthorized`

### 4. Static Action
- 인스턴스와 무관한 작업
- `%cid` 사용하여 응답 매핑
- `%param`으로 파라미터 접근

### 5. Error Handling
```abap
APPEND VALUE #(
  %tky = key-%tky
  %fail = VALUE #( cause = if_abap_behv=>cause-unspecific )
) TO failed-entity.

APPEND VALUE #(
  %tky = key-%tky
  %msg = new_message_with_text(
    severity = if_abap_behv_message=>severity-error
    text = 'Error message'
  )
) TO reported-entity.
```

## Implementation Checklist

Unmanaged RAP 구현 체크리스트:

- [ ] BDEF에 `unmanaged implementation in class` 명시
- [ ] `lock master` 설정
- [ ] `authorization master ( global, instance )` 설정
- [ ] Handler class 생성
- [ ] `read` 메서드 구현 (필수)
  - [ ] FOR ALL ENTRIES 사용
  - [ ] result 테이블 채우기
- [ ] `lock` 메서드 구현 (필수)
  - [ ] ENQUEUE 함수 또는 빈 메서드
- [ ] `get_instance_authorizations` 구현 (선택)
- [ ] `get_global_authorizations` 구현 (선택)
- [ ] Action 메서드 구현
  - [ ] %param으로 파라미터 접근
  - [ ] %cid로 응답 매핑
  - [ ] result 테이블 반환
- [ ] Saver class (필요 시)
  - [ ] save 메서드 구현
  - [ ] cleanup_finalize 구현

## Testing

### F8 Preview
Unmanaged RAP도 Fiori Elements Preview 가능:
1. CDS View F8 실행
2. READ 메서드가 호출되어 데이터 표시
3. Action 버튼 클릭 시 Action 메서드 실행

### Debug
- READ 메서드에 breakpoint
- LOCK 메서드에 breakpoint
- Action 메서드에 breakpoint

## Important Notes

- **READ와 LOCK은 필수**: Unmanaged에서는 직접 구현해야 함
- **Managed보다 복잡**: 모든 로직을 직접 제어
- **외부 시스템 연동에 적합**: REST API, RFC 등
- **Static Action 활용**: 인스턴스 기반 아님
- **Authorization 세밀 제어**: Global + Instance
- **Error Handling 중요**: failed, reported 테이블 활용

## Common Use Cases

### 1. External System Integration
```abap
METHOD read.
  LOOP AT keys INTO DATA(key).
    DATA(external_data) = call_external_api( key-Id ).
    APPEND VALUE #( %tky = key-%tky ... ) TO result.
  ENDLOOP.
ENDMETHOD.
```

### 2. Complex Business Logic
```abap
METHOD read.
  " Multiple table joins, calculations
  SELECT ... COMPLEX QUERY ...
  " Post-processing
  LOOP AT result ASSIGNING FIELD-SYMBOL(<data>).
    <data>-calculatedfield = complex_calculation( <data> ).
  ENDLOOP.
ENDMETHOD.
```

### 3. Read-Only Reporting
```abap
define behavior for ZI_Report
lock master
authorization master ( global )
{
  field ( readonly ) AllFields;
  // No create, update, delete
}
```

Unmanaged RAP는 **완전한 제어**가 필요한 복잡한 시나리오에서 강력한 패턴입니다!
