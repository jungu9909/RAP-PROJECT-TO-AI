---
name: GS RAP Deep Action
description: Implement RAP actions with deep parameter structures (parent-child hierarchy) using abstract entities and composition. Use when actions need to accept complex nested data structures.
---

# GS RAP Deep Action Skill

이 스킬은 회사의 Deep Parameter Action 패턴을 구현합니다. 계층 구조(부모-자식)의 복잡한 파라미터를 받는 Action을 구현할 때 사용합니다.

## When to Use

- Action이 부모-자식 관계의 데이터를 받아야 할 때
- 일괄 처리(Batch Operation)가 필요할 때
- 여러 엔티티를 동시에 처리하는 Action
- 복잡한 Input 구조가 필요한 비즈니스 로직
- 여러 송장/주문 등을 한 번에 처리하는 경우

## Pattern Components

### 1. Abstract Entity Pattern

Abstract Entity는 파라미터 구조를 정의하는 데 사용됩니다.

**Input Parameter (Parent):**
```cds
@EndUserText.label: 'Action Input - Parent'
define root abstract entity ZA_ACTION_IN_H
with hierarchy
{
  // Parent fields
  Field1 : abap.char(10);
  Field2 : abap.char(20);

  // Composition to child
  selected : composition [0..*] of ZA_ACTION_IN_I;
}
```

**Input Parameter (Child):**
```cds
@EndUserText.label: 'Action Input - Child'
define abstract entity ZA_ACTION_IN_I
{
  // Child fields
  Key1   : abap.char(10);
  Key2   : abap.char(10);
  Field1 : abap.char(50);

  // Association to parent
  _header : association to parent ZA_ACTION_IN_H;
}
```

**Output Parameter:**
```cds
@EndUserText.label: 'Action Output'
define abstract entity ZA_ACTION_OUT
{
  // Output fields
  ResultField1 : abap.char(10);
  ResultField2 : abap.char(20);
  Message      : abap.string;
  Status       : abap.char(1);
}
```

### 2. BDEF Pattern

**Action Definition:**
```abap
unmanaged implementation in class zbp_i_entity unique;
strict ( 2 );

define behavior for ZI_Entity
lock master
authorization master ( global, instance )
{
  // Deep Parameter Action
  static action processData
    deep parameter ZA_ACTION_IN_H
    result [0..*] ZA_ACTION_OUT;
}
```

**핵심 키워드:**
- `deep parameter`: 계층 구조 파라미터
- `static action`: 인스턴스와 무관
- `result [0..*]`: 다중 결과 반환

### 3. Behavior Definition for Abstract Entity

**Abstract Behavior:**
```abap
abstract;
strict ( 2 );
with hierarchy;

define behavior for ZA_ACTION_IN_H alias ActionInHead
{
  association selected;
}

define behavior for ZA_ACTION_IN_I alias ActionInItem
{
}
```

**핵심 특징:**
- `abstract`: Abstract entity용 behavior
- `with hierarchy`: 계층 구조 지원
- `association selected`: Composition 연결

### 4. Handler Implementation

**Complete Example:**
```abap
CLASS lhc_entity DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS processdata FOR MODIFY
      IMPORTING keys FOR ACTION entity~processdata RESULT result.
ENDCLASS.

CLASS lhc_entity IMPLEMENTATION.

  METHOD processdata.
    DATA lv_cid TYPE abp_behv_cid.

    LOOP AT keys INTO DATA(ls_key).
      " CID 저장 (첫 번째만)
      IF lv_cid IS INITIAL.
        lv_cid = ls_key-%cid.
      ENDIF.

      " Parent 파라미터 접근
      DATA(lv_parent_field1) = ls_key-%param-Field1.
      DATA(lv_parent_field2) = ls_key-%param-Field2.

      " Child 파라미터 접근 (composition)
      DATA(lt_selected) = ls_key-%param-selected.

      " Child 데이터 처리
      LOOP AT lt_selected INTO DATA(ls_selected).
        " Business logic
        DATA(lv_result) = process_item(
          parent_field = lv_parent_field1
          child_key1 = ls_selected-Key1
          child_key2 = ls_selected-Key2
          child_field1 = ls_selected-Field1
        ).

        " Result 추가
        APPEND VALUE #(
          %cid = lv_cid
          %param-ResultField1 = lv_result-field1
          %param-ResultField2 = lv_result-field2
          %param-Message = lv_result-message
          %param-Status = 'S'
        ) TO result.
      ENDLOOP.
    ENDLOOP.
  ENDMETHOD.

ENDCLASS.
```

## Complete Example

**수입제비용 배부 Action:**

### 1. Input Abstract Entity (Parent)
```cds
@EndUserText.label: 'Confirm And Post Expense Input - Head'
define root abstract entity ZA_CONFRIMANDPOSTEXPNSE_IN_H
{
  // Parent: 조건 유형
  SuplrInvcDeliveryCostCndnType : kschl;

  // Composition to child (선택된 송장들)
  selected : composition [0..*] of ZA_CONFRIMANDPOSTEXPNSE_IN_I;
}
```

### 2. Input Abstract Entity (Child)
```cds
@EndUserText.label: 'Confirm And Post Expense Input - Item'
define abstract entity ZA_CONFRIMANDPOSTEXPNSE_IN_I
{
  // Child: 송장 키
  SupplierInvoice               : belnr_d;
  FiscalYear                    : gjahr;
  SupplierInvoiceIDByInvcgParty : xblnr;
  PostingDate                   : budat;

  // Association to parent
  _header : association to parent ZA_CONFRIMANDPOSTEXPNSE_IN_H;
}
```

### 3. Output Abstract Entity
```cds
@EndUserText.label: 'Confirm And Post Expense Output'
define abstract entity ZA_CONFRIMANDPOSTEXPNSE_OUT
{
  // Output: 처리 결과
  PurchaseOrder                 : ebeln;
  PurchaseOrderItem             : ebelp;
  PurchaseOrderItemMaterial     : matnr;
  PurchaseOrderItemText         : txz01;
  SupplierInvoiceIDByInvcgParty : xblnr;

  @Semantics.quantity.unitOfMeasure: 'PurchaseOrderQuantityUnit'
  QuantityInPurchaseOrderUnit   : menge_d;
  PurchaseOrderQuantityUnit     : bstme;

  @Semantics.amount.currencyCode: 'DocumentCurrency'
  SupplierInvoiceItemAmount     : wrbtr;
  @Semantics.currencyCode: true
  DocumentCurrency              : waers;

  ConditionRateValue            : abap.dec( 24, 9 );
  AmountInCondition             : abap.dec( 24, 9 );
  AmountInDistribution          : abap.dec( 24, 9 );
}
```

### 4. BDEF
```abap
unmanaged implementation in class zbp_i_importexpensereglist unique;
strict ( 2 );

define behavior for ZI_IMPORTEXPENSEREGLIST
lock master
authorization master ( global, instance )
{
  field ( readonly ) SupplierInvoice, FiscalYear;

  // Deep Parameter Action
  static action confirmAndPostExpense
    deep parameter ZA_CONFRIMANDPOSTEXPNSE_IN_H
    result [0..*] ZA_CONFRIMANDPOSTEXPNSE_OUT;
}
```

### 5. Abstract Behavior
```abap
abstract;
strict ( 2 );
with hierarchy;

define behavior for ZA_CONFRIMANDPOSTEXPNSE_IN_H alias ConfirmPostExpenseHead
{
  association selected;
}

define behavior for ZA_CONFRIMANDPOSTEXPNSE_IN_I alias ConfirmPostExpenseItem
{
}
```

### 6. Handler Implementation
```abap
METHOD confirmandpostexpense.
  DATA lv_cid TYPE abp_behv_cid.

  LOOP AT keys INTO DATA(ls_key).
    " CID 저장
    IF lv_cid IS INITIAL.
      lv_cid = ls_key-%cid.
    ENDIF.

    " Parent 파라미터: 조건 유형
    DATA(lv_condition_type) = ls_key-%param-SuplrInvcDeliveryCostCndnType.

    " Child 파라미터: 선택된 송장들
    DATA(lt_selected_invoices) = ls_key-%param-selected.

    " 송장 아이템 데이터 조회
    SELECT SupplierInvoice,
           FiscalYear,
           SupplierInvoiceItem,
           PurchaseOrder,
           PurchaseOrderItem,
           PurchaseOrderItemMaterial,
           PurchaseOrderQuantityUnit,
           QuantityInPurchaseOrderUnit,
           DocumentCurrency,
           SupplierInvoiceItemAmount,
           SuplrInvcDeliveryCostCndnType
      FROM I_SuplrInvcItemPurOrdRefAPI01
      WITH PRIVILEGED ACCESS
      WHERE ( supplierinvoice, fiscalyear )
        IN ( SELECT supplierinvoice, fiscalyear FROM @lt_selected_invoices AS param )
        AND SuplrInvcDeliveryCostCndnType = ''
      INTO TABLE @DATA(lt_purordref).

    " PO Item 상세 정보 조회
    SELECT PurchaseOrder,
           PurchaseOrderItem,
           PurchaseOrderItemText,
           DocumentCurrency,
           NetPriceAmount,
           ItemWeightUnit,
           ItemGrossWeight
      FROM I_PurchaseOrderItemAPI01
      WITH PRIVILEGED ACCESS
      WHERE ( PurchaseOrder, PurchaseOrderItem )
        IN ( SELECT PurchaseOrder, PurchaseOrderItem FROM @lt_purordref AS ref )
      INTO TABLE @DATA(lt_poitem).

    " Pricing Element 조회
    SELECT PurchaseOrder,
           PurchaseOrderItem,
           ConditionRateValue,
           ConditionType
      FROM I_PurOrdItmPricingElementAPI01
      WITH PRIVILEGED ACCESS
      WHERE ( PurchaseOrder, PurchaseOrderItem )
        IN ( SELECT PurchaseOrder, PurchaseOrderItem FROM @lt_purordref AS ref )
        AND ConditionType = @lv_condition_type
      INTO TABLE @DATA(lt_priceelement).

    " Join all data
    SELECT main~SupplierInvoice,
           main~FiscalYear,
           main~SupplierInvoiceItem,
           main~PurchaseOrder,
           main~PurchaseOrderItem,
           main~PurchaseOrderItemMaterial,
           main~PurchaseOrderQuantityUnit,
           main~QuantityInPurchaseOrderUnit,
           main~DocumentCurrency,
           main~SupplierInvoiceItemAmount,
           pricing~ConditionType AS SuplrInvcDeliveryCostCndnType,
           param~SupplierInvoiceIDByInvcgParty,
           param~PostingDate,
           poitm~NetPriceAmount,
           poitm~PurchaseOrderItemText,
           pricing~ConditionRateValue
      FROM @lt_purordref AS main
      LEFT OUTER JOIN @lt_selected_invoices AS param
        ON param~supplierinvoice = main~supplierinvoice
       AND param~fiscalyear = main~fiscalyear
      LEFT OUTER JOIN @lt_poitem AS poitm
        ON poitm~PurchaseOrder = main~PurchaseOrder
       AND poitm~PurchaseOrderItem = main~PurchaseOrderItem
      LEFT OUTER JOIN @lt_priceelement AS pricing
        ON pricing~PurchaseOrder = main~PurchaseOrder
       AND pricing~PurchaseOrderItem = main~PurchaseOrderItem
      INTO TABLE @DATA(lt_result_data).

    " 환율 변환 및 배부 금액 계산
    LOOP AT lt_result_data ASSIGNING FIELD-SYMBOL(<fs_data>).
      APPEND INITIAL LINE TO result ASSIGNING FIELD-SYMBOL(<fs_result>).
      <fs_result>-%cid = lv_cid.

      " 금액 계산 (100 곱하기 - 내부 포맷)
      <fs_data>-supplierinvoiceitemamount *= 100.

      MOVE-CORRESPONDING <fs_data> TO <fs_result>-%param.

      " 환율 변환
      TRY.
          cl_exchange_rates=>convert_to_local_currency(
            EXPORTING
              foreign_currency = <fs_data>-documentcurrency
              local_currency   = 'KRW'
              date             = <fs_data>-postingdate
              foreign_amount   = <fs_data>-supplierinvoiceitemamount
            IMPORTING
              local_amount     = DATA(lv_local_amount)
          ).

          " 배부 금액 계산
          <fs_result>-%param-SupplierInvoiceItemAmountkor = lv_local_amount.
          <fs_result>-%param-KorCurrency = 'KRW'.
          <fs_result>-%param-AmountInCondition = lv_local_amount / 100
                                                * <fs_result>-%param-ConditionRateValue.
          <fs_result>-%param-AmountInDistribution = <fs_result>-%param-AmountInCondition.

        CATCH cx_exchange_rates INTO DATA(lx_exchange).
          " Error handling
      ENDTRY.
    ENDLOOP.
  ENDLOOP.
ENDMETHOD.
```

## Key Patterns

### 1. Parent-Child Structure
```abap
" Parent
DATA(lv_parent_field) = ls_key-%param-ParentField.

" Child (composition)
DATA(lt_children) = ls_key-%param-selected.

LOOP AT lt_children INTO DATA(ls_child).
  " Process each child
ENDLOOP.
```

### 2. CID Management
```abap
DATA lv_cid TYPE abp_behv_cid.

LOOP AT keys INTO DATA(ls_key).
  IF lv_cid IS INITIAL.
    lv_cid = ls_key-%cid.  " Save first CID
  ENDIF.

  " Use same CID for all results
  APPEND VALUE #(
    %cid = lv_cid
    %param = ...
  ) TO result.
ENDLOOP.
```

### 3. Multiple Data Sources
```abap
" 1. Child parameters
DATA(lt_params) = ls_key-%param-selected.

" 2. Query based on parameters
SELECT ... FROM table1
  WHERE ( key1, key2 ) IN ( SELECT key1, key2 FROM @lt_params )
  INTO TABLE @DATA(lt_data1).

" 3. Additional queries
SELECT ... FROM table2
  WHERE ( key ) IN ( SELECT key FROM @lt_data1 )
  INTO TABLE @DATA(lt_data2).

" 4. Join data
SELECT ... FROM @lt_data1 AS d1
  JOIN @lt_data2 AS d2
    ON d1~key = d2~key
  INTO TABLE @DATA(lt_final).
```

### 4. Result Building
```abap
LOOP AT lt_final INTO DATA(ls_final).
  APPEND VALUE #(
    %cid = lv_cid
    %param-Field1 = ls_final-field1
    %param-Field2 = ls_final-field2
    %param-Status = 'S'
  ) TO result.
ENDLOOP.
```

## Projection Behavior

**Consumption View에서 Action 노출:**
```abap
projection;
strict ( 2 );

define behavior for ZC_Entity
{
  use action confirmAndPostExpense;
}
```

## UI Integration

### Button Definition
```xml
@UI: {
  lineItem: [
    {
      type: #FOR_ACTION,
      dataAction: 'confirmAndPostExpense',
      label: '확정 및 전기'
    }
  ]
}
```

### Frontend Call (JavaScript)
```javascript
const action = model.bindContext(
  "/Entity/confirmAndPostExpense(...)",
  context
);

action.setParameter("SuplrInvcDeliveryCostCndnType", "ZFA1");
action.setParameter("selected", [
  {
    SupplierInvoice: "1234567890",
    FiscalYear: "2025",
    PostingDate: "2025-01-07"
  },
  {
    SupplierInvoice: "0987654321",
    FiscalYear: "2025",
    PostingDate: "2025-01-07"
  }
]);

action.execute();
```

## Best Practices

### 1. Abstract Entity 설계
- Parent: 공통 파라미터
- Child: 항목별 파라미터
- Output: 명확한 결과 구조

### 2. Composition 사용
```cds
selected : composition [0..*] of ChildEntity;
```

### 3. CID 관리
- 한 번만 저장
- 모든 결과에 동일한 CID 사용

### 4. Error Handling
```abap
TRY.
  " Business logic
CATCH cx_root INTO DATA(lx_error).
  APPEND VALUE #(
    %cid = lv_cid
    %param-Status = 'E'
    %param-Message = lx_error->get_text( )
  ) TO result.
ENDTRY.
```

### 5. Batch Processing
- 여러 항목을 루프로 처리
- 각 항목의 결과를 result에 추가

## Implementation Checklist

Deep Action 구현 체크리스트:

- [ ] Input Abstract Entity (Parent) 정의
  - [ ] Parent 필드
  - [ ] `composition [0..*] of Child`
- [ ] Input Abstract Entity (Child) 정의
  - [ ] Child 필드
  - [ ] `association to parent`
- [ ] Output Abstract Entity 정의
  - [ ] Result 필드
  - [ ] Status, Message 필드
- [ ] Abstract Behavior 정의
  - [ ] `with hierarchy`
  - [ ] `association selected`
- [ ] BDEF에 Action 정의
  - [ ] `static action`
  - [ ] `deep parameter`
  - [ ] `result [0..*]`
- [ ] Handler 구현
  - [ ] CID 관리
  - [ ] Parent 파라미터 접근
  - [ ] Child 파라미터 루프
  - [ ] 비즈니스 로직
  - [ ] Result 반환
- [ ] Projection Behavior에 `use action` 추가
- [ ] UI Button 정의

## Testing

### Console Test (if_oo_adt_classrun)
```abap
METHOD if_oo_adt_classrun~main.
  " Prepare test data
  DATA(lt_params) = VALUE za_confrimandpostexpnse_in_h(
    suplrinvcdeliverycostcndntype = 'ZFA1'
    selected = VALUE #(
      ( supplierinvoice = '1234567890'
        fiscalyear = '2025'
        postingdate = '20250107' )
      ( supplierinvoice = '0987654321'
        fiscalyear = '2025'
        postingdate = '20250107' )
    )
  ).

  " Call action (requires EML)
  " Not directly testable in console
ENDMETHOD.
```

### Fiori Elements Test
1. List Report에서 항목 선택
2. Action 버튼 클릭
3. Parameter 입력
4. 실행
5. Result 확인

## Important Notes

- **Deep Parameter는 계층 구조**: Parent-Child 관계
- **Composition 필수**: `composition [0..*] of`
- **Association to Parent**: Child에서 Parent 참조
- **Static Action 권장**: 인스턴스 기반 아님
- **CID 일관성**: 동일한 CID 사용
- **Result 다중 반환**: `[0..*]`
- **Abstract Entity**: 파라미터 정의 전용
- **with hierarchy**: Abstract behavior에 필수

Deep Action은 **복잡한 일괄 처리**에 최적화된 강력한 패턴입니다!
