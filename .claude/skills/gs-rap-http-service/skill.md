---
name: GS RAP HTTP Service
description: Implement HTTP Service Extension for REST API endpoints, handling POST/GET/PUT/DELETE requests with JSON serialization, validation, and EML integration. Use when exposing custom REST APIs.
---

# GS RAP HTTP Service Extension Skill

이 스킬은 회사의 HTTP Service Extension 패턴을 구현합니다. REST API 엔드포인트를 직접 구현하여 외부 시스템과 통합하거나 커스텀 API를 제공할 때 사용합니다.

## When to Use

- 외부 시스템과 REST API로 통합할 때
- RAP OData 서비스만으로는 부족한 복잡한 로직
- 커스텀 JSON 구조가 필요할 때
- POST로 복잡한 데이터를 받아 처리할 때
- EML(MODIFY ENTITIES)로 송장/주문 등을 생성할 때

## Pattern Components

### 1. HTTP Service Class Definition

**Basic Structure:**
```abap
CLASS zcl_myservice_http DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    " HTTP Service Interface (필수)
    INTERFACES if_http_service_extension.

    " Testing Interface (선택적)
    INTERFACES if_oo_adt_classrun.

    " Input/Output Type Definitions
    TYPES:
      BEGIN OF ty_input,
        field1 TYPE char10,
        field2 TYPE char20,
        _item  TYPE standard_table_type,
      END OF ty_input,

      BEGIN OF ty_output,
        status  TYPE c LENGTH 1,
        message TYPE string,
        data    TYPE string,
      END OF ty_output.

    DATA: ls_input  TYPE ty_input,
          ls_output TYPE ty_output.

  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.
```

### 2. handle_request Implementation

**Complete Pattern:**
```abap
METHOD if_http_service_extension~handle_request.
  " 1. Get HTTP Method
  DATA(lv_method) = request->get_method( ).

  " 2. Handle different methods
  CASE lv_method.
    WHEN 'POST'.
      handle_post( request = request response = response ).
    WHEN 'GET'.
      handle_get( request = request response = response ).
    WHEN 'PUT'.
      handle_put( request = request response = response ).
    WHEN 'DELETE'.
      handle_delete( request = request response = response ).
    WHEN OTHERS.
      " Method not allowed
      response->set_status( '405' ).
      ls_output-status = 'F'.
      ls_output-message = '허용되지 않는 메서드입니다.'.
      response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
  ENDCASE.
ENDMETHOD.
```

### 3. POST Handler Pattern

**Complete POST Implementation:**
```abap
METHOD handle_post.
  DATA lv_chkvalidation TYPE abap_boolean.
  CLEAR lv_chkvalidation.

  "======================================================================
  " 1. Get Body and Deserialize
  "======================================================================
  DATA(lv_body) = request->get_text( ).

  /ui2/cl_json=>deserialize(
    EXPORTING
      json = lv_body
    CHANGING
      data = ls_input
  ).

  " 대문자 변환 (필요 시)
  TRANSLATE ls_input-field1 TO UPPER CASE.

  "======================================================================
  " 2. Validation Check
  "======================================================================
  " Example 1: 중복 체크
  SELECT SINGLE * FROM ztable
    WHERE key_field = @ls_input-field1
    INTO @DATA(ls_duplicate).

  IF sy-subrc = 0.
    ls_output-message = '기존에 존재하고 있는 데이터입니다.'.
    ls_output-status = 'F'.
    response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
    response->set_status( '400' ).
    response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
    lv_chkvalidation = 'X'.
  ENDIF.

  " Example 2: 필수 값 체크
  IF ls_input-field1 IS INITIAL.
    ls_output-message = '필수 값이 입력되지 않았습니다.'.
    ls_output-status = 'F'.
    response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
    response->set_status( '400' ).
    response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
    lv_chkvalidation = 'X'.
  ENDIF.

  " Example 3: 비즈니스 규칙 체크
  DATA lv_check TYPE abap_boolean VALUE abap_false.
  LOOP AT ls_input-_item INTO DATA(ls_item).
    IF ls_item-amount <> 0.
      lv_check = abap_true.
    ENDIF.
  ENDLOOP.

  IF lv_check = abap_false.
    ls_output-message = '금액이 전부 0인 상태로 처리할 수 없습니다.'.
    ls_output-status = 'F'.
    response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
    response->set_status( '400' ).
    response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
    lv_chkvalidation = 'X'.
  ENDIF.

  "======================================================================
  " 3. Business Logic (if validation passed)
  "======================================================================
  IF lv_chkvalidation = ''.
    " EML: MODIFY ENTITIES
    DATA: lt_create TYPE TABLE FOR ACTION IMPORT i_someentitytp~create.
    CLEAR lt_create.

    APPEND INITIAL LINE TO lt_create ASSIGNING FIELD-SYMBOL(<fs_create>).
    <fs_create>-%cid = 'main'.
    <fs_create>-%param = VALUE #(
      field1 = ls_input-field1
      field2 = ls_input-field2
      postingdate = sy-datum
      _items = VALUE #(
        FOR item IN ls_input-_item (
          field1 = item-field1
          amount = item-amount / 100  " Internal format
        )
      )
    ).

    " Execute EML
    MODIFY ENTITIES OF i_someentitytp FORWARDING PRIVILEGED
      ENTITY someentity
        EXECUTE create
          AUTO FILL CID
          WITH lt_create
          MAPPED DATA(lt_mapped)
          FAILED DATA(lt_failed)
          REPORTED DATA(lt_reported).

    IF lt_failed IS INITIAL.
      " Success
      COMMIT ENTITIES RESPONSE OF i_someentitytp
        FAILED DATA(lt_commit_failed)
        REPORTED DATA(lt_commit_reported).

      " Get created document number
      DATA(lv_new_doc) = lt_mapped-someentity[ 1 ]-SomeKey.

      " Save to custom table (if needed)
      DATA lt_custom TYPE TABLE OF ztable.
      APPEND VALUE #(
        id = cl_system_uuid=>create_uuid_x16_static( )
        field1 = ls_input-field1
        field2 = ls_input-field2
        created_by = cl_abap_context_info=>get_user_technical_name( )
        created_at = cl_abap_context_info=>get_system_date( )
      ) TO lt_custom.

      INSERT ztable FROM TABLE @lt_custom.

      " Response
      ls_output-message = '처리가 완료되었습니다.'.
      ls_output-status = 'S'.
      ls_output-data = lv_new_doc.
      response->set_status( '200' ).

    ELSE.
      " Failed
      LOOP AT lt_failed-someentity INTO DATA(ls_failed).
        CASE ls_failed-%fail-cause.
          WHEN if_abap_behv=>cause-unauthorized.
            ls_output-message = '권한이 없습니다.'.
            response->set_status( '403' ).
          WHEN if_abap_behv=>cause-unspecific.
            ls_output-message = '처리에 실패하였습니다.'.
            response->set_status( '400' ).
        ENDCASE.
      ENDLOOP.
      ls_output-status = 'F'.
    ENDIF.

    " Set response
    response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
    response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
  ENDIF.
ENDMETHOD.
```

## Complete Example

**송장 생성 HTTP Service:**

### 1. Type Definitions
```abap
TYPES:
  " Input Structure
  BEGIN OF ty_input,
    distributetype                TYPE zdegsmm001210,
    invoicingparty                TYPE lifnr,
    suplrinvcdeliverycostcndntype TYPE kschl,
    documentcurrency              TYPE waers,
    documentdate                  TYPE bldat,
    postingdate                   TYPE budat,
    supplierinvoiceidbyinvcgparty TYPE xblnr,
    documentheadertext            TYPE bktxt,
    paymentterms                  TYPE dzterm,
    invoicegrossamount            TYPE f,
    taxcode                       TYPE mwskz,
    taxamountincocodecrcy         TYPE f,
    _item                         TYPE zttgsmm001230,  " Item table
    _selected                     TYPE zttgsmm001260,  " Selected invoices
  END OF ty_input,

  " Output Structure
  BEGIN OF ty_output,
    status          TYPE c LENGTH 1,
    message         TYPE string,
    element         TYPE string,
    supplierinvoice TYPE re_belnr,
  END OF ty_output.
```

### 2. Validation Pattern
```abap
" HBL No. 중복 방지
SELECT SINGLE * FROM zc_splinvcidinvcgparty_vh
  WHERE supplierinvoiceidbyinvcgparty = @ls_input-supplierinvoiceidbyinvcgparty
  INTO @DATA(ls_duplicate).

IF sy-subrc = 0.
  ls_output-message = '기존에 존재하고 있는 HBL No.입니다.'.
  ls_output-status = 'F'.
  ls_output-element = 'Supplierinvoiceidbyinvcgparty'.
  response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
  response->set_status( '400' ).
  response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
  RETURN.
ENDIF.

" 헤더 텍스트 중복 방지
SELECT SINGLE documentheadertext FROM i_supplierinvoiceapi01
  WHERE documentheadertext = @ls_input-documentheadertext
  INTO @DATA(ls_headertext).

IF sy-subrc = 0.
  ls_output-message = '기존에 존재하고 있는 헤더 텍스트 입니다.'.
  ls_output-status = 'F'.
  ls_output-element = 'DocumentHeaderText'.
  response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
  response->set_status( '400' ).
  response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
  RETURN.
ENDIF.
```

### 3. EML Integration
```abap
" Prepare EML data
DATA: lt_create TYPE TABLE FOR ACTION IMPORT i_supplierinvoicetp~create.
APPEND INITIAL LINE TO lt_create ASSIGNING FIELD-SYMBOL(<fs_create>).

<fs_create>-%cid = 'supplierinvoice'.
<fs_create>-%param = VALUE #(
  postingdate = ls_input-postingdate
  companycode = '4310'
  documentdate = ls_input-documentdate
  supplierinvoiceidbyinvcgparty = ls_input-supplierinvoiceidbyinvcgparty
  invoicingparty = CONV zdegsmm001250( ls_input-invoicingparty )
  documentheadertext = ls_input-documentheadertext
  documentcurrency = 'KRW'
  taxdeterminationdate = ls_input-postingdate
  paymentterms = ls_input-paymentterms
  invoicegrossamount = CONV rmwwr( ls_input-invoicegrossamount ) / 100

  _taxes = VALUE #( (
    taxcode = ls_input-taxcode
    documentcurrency = 'KRW'
    taxamountindoccry = CONV rmwwr( ls_input-taxamountincocodecrcy ) / 100
  ) )
).

" Add items
LOOP AT ls_input-_item ASSIGNING FIELD-SYMBOL(<fs_item>).
  IF <fs_item>-amountindistribution = 0.
    CONTINUE.  " Skip zero amount
  ENDIF.

  APPEND INITIAL LINE TO <fs_create>-%param-_itemswithporeference
    ASSIGNING FIELD-SYMBOL(<fs_itemref>).

  <fs_itemref> = VALUE #(
    purchaseorder = <fs_item>-purchaseorder
    purchaseorderitem = <fs_item>-purchaseorderitem
    documentcurrency = 'KRW'
    supplierinvoiceitem = CONV rblgp( sy-tabix )
    purchaseorderquantityunit = <fs_item>-purchaseorderquantityunit
    supplierinvoiceitemamount = CONV wrbtr( <fs_item>-amountindistribution ) / 100
    quantityinpurchaseorderunit = <fs_item>-quantityinpurchaseorderunit
    taxcode = ls_input-taxcode
    suplrinvcdeliverycostcndntype = <fs_item>-suplrinvcdeliverycostcndntype
    suplrinvcdeliverycostcndnstep = '760'
    suplrinvcdeliverycostcndncount = '001'
  ).
ENDLOOP.

" Execute EML
MODIFY ENTITIES OF i_supplierinvoicetp FORWARDING PRIVILEGED
  ENTITY supplierinvoice
    EXECUTE create
      AUTO FILL CID
      WITH lt_create
      MAPPED DATA(lt_mapped)
      FAILED DATA(lt_failed)
      REPORTED DATA(lt_reported).
```

### 4. Commit and Response
```abap
IF lt_failed IS INITIAL.
  " Commit
  COMMIT ENTITIES RESPONSE OF i_supplierinvoicetp
    FAILED DATA(lt_commit_failed)
    REPORTED DATA(lt_commit_reported).

  " Get created invoice number
  DATA: lv_new_invoice TYPE re_belnr,
        lv_new_fiscalyear TYPE gjahr.

  LOOP AT lt_commit_reported-supplierinvoice INTO DATA(ls_reported).
    lv_new_invoice = ls_reported-supplierinvoice.
    lv_new_fiscalyear = ls_reported-supplierinvoicefiscalyear.
  ENDLOOP.

  " Save to custom table
  INSERT ztable FROM @( VALUE #(
    id = cl_system_uuid=>create_uuid_x16_static( )
    supplierinvoice = lv_new_invoice
    fiscalyear = lv_new_fiscalyear
    created_by = cl_abap_context_info=>get_user_technical_name( )
    created_at = cl_abap_context_info=>get_system_date( )
  ) ).

  " Success response
  ls_output-message = '송장 생성에 성공하였습니다.'.
  ls_output-status = 'S'.
  ls_output-supplierinvoice = lv_new_invoice.
  response->set_status( '200' ).

ELSE.
  " Failed response
  ls_output-message = '송장 생성에 실패하였습니다.'.
  ls_output-status = 'F'.
  response->set_status( '400' ).
ENDIF.

" Set response
response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
```

## Key Patterns

### 1. JSON Deserialization
```abap
DATA(lv_body) = request->get_text( ).

/ui2/cl_json=>deserialize(
  EXPORTING json = lv_body
  CHANGING  data = ls_input
).
```

### 2. JSON Serialization
```abap
DATA(lv_json) = /ui2/cl_json=>serialize( data = ls_output ).
response->set_text( lv_json ).
```

### 3. HTTP Status Codes
```abap
" Success
response->set_status( '200' ).

" Bad Request
response->set_status( '400' ).

" Unauthorized
response->set_status( '401' ).

" Forbidden
response->set_status( '403' ).

" Not Found
response->set_status( '404' ).

" Method Not Allowed
response->set_status( '405' ).

" Internal Server Error
response->set_status( '500' ).
```

### 4. Content-Type Header
```abap
response->set_header_field(
  i_name = 'Content-Type'
  i_value = 'application/json'
).
```

### 5. Amount Internal Format
```abap
" External (JSON) → Internal (100x)
<fs_param>-amount = CONV rmwwr( ls_input-amount ) / 100.

" 또는
<fs_param>-amount *= 100.
```

### 6. UUID Generation
```abap
TRY.
    DATA(lv_uuid) = cl_system_uuid=>create_uuid_x16_static( ).
  CATCH cx_uuid_error INTO DATA(lx_error).
    " Error handling
ENDTRY.
```

### 7. User Context
```abap
" Current user
DATA(lv_user) = cl_abap_context_info=>get_user_technical_name( ).

" Current date
DATA(lv_date) = cl_abap_context_info=>get_system_date( ).

" Current time
DATA(lv_time) = cl_abap_context_info=>get_system_time( ).

" Timezone
DATA(lv_timezone) = cl_abap_context_info=>get_user_time_zone( ).

" Timestamp
DATA lv_timestamp TYPE abp_creation_tstmpl.
CONVERT DATE lv_date TIME lv_time
  INTO TIME STAMP lv_timestamp TIME ZONE lv_timezone.
```

## Testing with if_oo_adt_classrun

**Console Test:**
```abap
METHOD if_oo_adt_classrun~main.
  " Test data operations
  SELECT * FROM ztable
    UP TO 10 ROWS
    INTO TABLE @DATA(lt_data).

  out->write( lt_data ).

  " Or cleanup operations
  " DELETE FROM ztable WHERE ...
  " UPDATE ztable SET ...
ENDMETHOD.
```

## Service Definition and Binding

### HTTP Service Definition
```xml
<!-- Service Definition in BAS/ADT -->
<ServiceDefinition>
  <Name>ZSD_MYSERVICE</Name>
  <Implementation>zcl_myservice_http</Implementation>
</ServiceDefinition>
```

### URL Pattern
```
https://<system>/sap/bc/http/sap/zsd_myservice
```

## Postman Testing

### POST Request
```json
POST https://system/sap/bc/http/sap/zsd_myservice
Content-Type: application/json

{
  "distributetype": "1",
  "invoicingparty": "VENDOR001",
  "documentcurrency": "KRW",
  "documentdate": "2025-01-07",
  "postingdate": "2025-01-07",
  "invoicegrossamount": 1000000,
  "_item": [
    {
      "purchaseorder": "4500000001",
      "purchaseorderitem": "00010",
      "amountindistribution": 500000
    },
    {
      "purchaseorder": "4500000002",
      "purchaseorderitem": "00010",
      "amountindistribution": 500000
    }
  ]
}
```

### Response
```json
{
  "status": "S",
  "message": "처리가 완료되었습니다.",
  "supplierinvoice": "5105123456"
}
```

## Best Practices

### 1. Early Return on Validation Errors
```abap
IF validation_failed.
  response->set_status( '400' ).
  response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
  RETURN.  " Early return
ENDIF.
```

### 2. Always Set Content-Type
```abap
response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
```

### 3. Consistent Error Format
```abap
ls_output-status = 'F'.
ls_output-message = 'Error description'.
ls_output-element = 'FieldName'.  " Which field caused error
```

### 4. Transaction Safety
```abap
" Use EML with COMMIT ENTITIES
MODIFY ENTITIES ...
IF lt_failed IS INITIAL.
  COMMIT ENTITIES RESPONSE ...
ENDIF.
```

### 5. Privilege Escalation
```abap
" Use FORWARDING PRIVILEGED when needed
MODIFY ENTITIES OF i_entity FORWARDING PRIVILEGED ...
```

## Implementation Checklist

HTTP Service 구현 체크리스트:

- [ ] Class 생성 (zcl_*_http)
- [ ] `if_http_service_extension` interface 구현
- [ ] `if_oo_adt_classrun` interface 추가 (테스트용)
- [ ] Type definitions (ty_input, ty_output)
- [ ] `handle_request` 메서드 구현
  - [ ] Method 분기 (POST/GET/PUT/DELETE)
- [ ] POST Handler 구현
  - [ ] Body deserialization
  - [ ] Validation checks
  - [ ] EML integration
  - [ ] COMMIT ENTITIES
  - [ ] Custom table insert
  - [ ] Response serialization
- [ ] Error handling
  - [ ] HTTP status codes
  - [ ] Error messages
- [ ] Service definition 생성
- [ ] Service binding 생성
- [ ] Postman 테스트

## Important Notes

- **JSON 직렬화**: `/ui2/cl_json=>serialize/deserialize`
- **EML 권한**: `FORWARDING PRIVILEGED` 사용
- **금액 포맷**: 외부(100배) → 내부(1배)
- **Commit 필수**: `COMMIT ENTITIES RESPONSE`
- **Early Return**: Validation 실패 시 즉시 리턴
- **Content-Type**: 항상 `application/json` 설정
- **Error Response**: 일관된 포맷 사용
- **Testing**: if_oo_adt_classrun으로 F9 테스트

HTTP Service Extension은 **외부 시스템 통합**과 **커스텀 API**에 필수적인 패턴입니다!
