
CLASS zbp_i_importexpensereglist DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF zi_importexpensereglist.
ENDCLASS.


CLASS ZBP_I_IMPORTEXPENSEREGLIST IMPLEMENTATION.
ENDCLASS.
################################
CLASS lhc_ZI_IMPORTEXPENSEREGLIST DEFINITION INHERITING FROM cl_abap_behavior_handler.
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
CLASS lhc_ZI_IMPORTEXPENSEREGLIST IMPLEMENTATION.
  METHOD get_instance_authorizations.
  ENDMETHOD.
  METHOD read.
  ENDMETHOD.
  METHOD lock.
  ENDMETHOD.
  METHOD confirmAndPostExpense.
    DATA lv_cid TYPE abp_behv_cid.
    CLEAR lv_cid.
    LOOP AT keys INTO DATA(ls_key).
      IF lv_cid IS INITIAL.
        lv_cid = ls_key-%cid.
      ENDIF.
      DATA(lt_param) = ls_key-%param-selected.

      SELECT SupplierInvoice
            ,FiscalYear
            ,SupplierInvoiceItem
            ,PurchaseOrder
            ,PurchaseOrderItem
            ,PurchaseOrderItemMaterial
            ,PurchaseOrderQuantityUnit
            ,QuantityInPurchaseOrderUnit
            ,PurchaseOrderPriceUnit
            ,QtyInPurchaseOrderPriceUnit
            ,DocumentCurrency
            ,SupplierInvoiceItemAmount
            ,SuplrInvcDeliveryCostCndnType
       FROM I_SuplrInvcItemPurOrdRefAPI01
       WITH PRIVILEGED ACCESS
      WHERE ( supplierinvoice, fiscalyear )
            IN ( SELECT supplierinvoice, fiscalyear  FROM @lt_param AS param )
        AND SuplrInvcDeliveryCostCndnType = ''
        INTO TABLE @DATA(LT_PurOrdRef).
      SELECT  PurchaseOrder
             ,PurchaseOrderItem
             ,PurchaseOrderItemText
             ,DocumentCurrency
             ,NetPriceAmount
             ,ItemWeightUnit
             ,ItemGrossWeight
         FROM I_PurchaseOrderItemAPI01
         WITH PRIVILEGED ACCESS
       WHERE ( PurchaseOrder, PurchaseOrderItem )
             IN ( SELECT PurchaseOrder, PurchaseOrderItem  FROM @LT_PurOrdRef AS PurOrdRef )
         INTO TABLE @DATA(LT_POItem).
      SELECT PurchaseOrder
            ,PurchaseOrderItem
            ,ConditionRateValue
            ,ConditionType
        FROM I_PurOrdItmPricingElementAPI01
        WITH PRIVILEGED ACCESS
      WHERE ( PurchaseOrder, PurchaseOrderItem )
            IN ( SELECT PurchaseOrder, PurchaseOrderItem   FROM @LT_PurOrdRef AS PurOrdRef )
        AND ConditionType = @ls_key-%param-SuplrInvcDeliveryCostCndnType
        INTO TABLE @DATA(LT_PurOrdItm).
      SELECT main~SupplierInvoice
            ,main~FiscalYear
            ,main~SupplierInvoiceItem
            ,main~PurchaseOrder
            ,main~PurchaseOrderItem
            ,main~PurchaseOrderItemMaterial
            ,main~PurchaseOrderQuantityUnit
            ,main~QuantityInPurchaseOrderUnit
            ,main~PurchaseOrderPriceUnit
            ,main~QtyInPurchaseOrderPriceUnit
            ,main~DocumentCurrency
            ,main~SupplierInvoiceItemAmount
            ,PurOrdItm~ConditionType AS SuplrInvcDeliveryCostCndnType
            ,param~SupplierInvoiceIDByInvcgParty
            ,param~PostingDate
            ,poitm~NetPriceAmount
            ,poitm~ItemWeightUnit
            ,poitm~ItemGrossWeight
            ,poitm~PurchaseOrderItemText
            ,PurOrdItm~ConditionRateValue
        FROM @LT_PurOrdRef AS main
  LEFT OUTER JOIN @lt_param AS param
          ON param~supplierinvoice = main~supplierinvoice
         AND param~fiscalyear = main~fiscalyear
  LEFT OUTER JOIN @LT_POItem AS poitm
          ON poitm~PurchaseOrder = main~PurchaseOrder
         AND poitm~PurchaseOrderItem = main~PurchaseOrderItem
  LEFT OUTER JOIN @LT_PurOrdItm AS PurOrdItm
          ON PurOrdItm~PurchaseOrder = main~PurchaseOrder
         AND PurOrdItm~PurchaseOrderItem = main~PurchaseOrderItem
        INTO TABLE @DATA(LT_PurOrdRefWithjoin).
      LOOP AT LT_PurOrdRefWithjoin ASSIGNING FIELD-SYMBOL(<fs_purordref>).
        APPEND INITIAL LINE TO result ASSIGNING FIELD-SYMBOL(<fs_result>).
        <fs_result>-%cid = lv_cid.
            <fs_purordref>-supplierinvoiceitemamount *= 100.
        MOVE-CORRESPONDING <fs_purordref> TO <fs_result>-%param.
        CASE <fs_result>-%param-DocumentCurrency.
        WHEN 'KRW' OR 'JPY' OR 'VND'.
        ENDCASE.
        TRY.
            cl_exchange_rates=>convert_to_local_currency(
               EXPORTING
                    foreign_currency = <fs_purordref>-documentcurrency
                    local_currency = 'KRW'
                    date = <fs_purordref>-postingdate
                    foreign_amount = <fs_purordref>-supplierinvoiceitemamount
               IMPORTING
                    local_amount = <fs_result>-%param-supplierinvoiceitemamountkor
             ).
            <fs_result>-%param-KorCurrency  = 'KRW'.
            <fs_result>-%param-AmountInCondition = <fs_result>-%param-supplierinvoiceitemamountkor
                                                  / 100
                                                  * <fs_result>-%param-ConditionRateValue.


*        CALL FUNCTION 'BAPI_CURRENCY_CONV_TO_EXTERNAL'
*          EXPORTING
*            amount_internal = <fs_result>-%param-SupplierInvoiceItemAmountkor
*            currency        = <fs_result>-%param-KorCurrency
*          IMPORTING
*            amount_external = <fs_result>-%param-SupplierInvoiceItemAmountkor.
          CATCH cx_exchange_rates INTO DATA(lx_exchange_rates).
            "handle exception
            DATA(lo_error) = lx_exchange_rates.
        ENDTRY.
      ENDLOOP.
    ENDLOOP.

  ENDMETHOD.
  METHOD get_global_authorizations.
  ENDMETHOD.
ENDCLASS.
CLASS lsc_ZI_IMPORTEXPENSEREGLIST DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS finalize REDEFINITION.
    METHODS check_before_save REDEFINITION.
    METHODS save REDEFINITION.
    METHODS cleanup REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.
ENDCLASS.
CLASS lsc_ZI_IMPORTEXPENSEREGLIST IMPLEMENTATION.
  METHOD finalize.
  ENDMETHOD.
  METHOD check_before_save.
  ENDMETHOD.
  METHOD save.
  ENDMETHOD.
  METHOD cleanup.
  ENDMETHOD.
  METHOD cleanup_finalize.
  ENDMETHOD.
ENDCLASS.
################################################################
CLASS zcl_createdsuppinvcsduty_http DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC .
  PUBLIC SECTION.
    INTERFACES if_http_service_extension .
    INTERFACES if_oo_adt_classrun.
    TYPES:
      BEGIN OF ty_inputs,
        distributetype                TYPE zdegsmm001210,
        invoicingparty                TYPE lifnr,
        suplrinvcdeliverycostcndntype TYPE kschl,
        documentcurrency              TYPE waers,
        documentdate                  TYPE bldat,
        postingdate                   TYPE budat,
        supplierinvoiceidbyinvcgparty TYPE xblnr,
        documentheadertext            TYPE bktxt,
        paymentterms                  TYPE dzterm,
        spplytempamount               TYPE f,
        invoicegrossamount            TYPE f,
        taxcode                       TYPE mwskz,
        taxamountincocodecrcy         TYPE f,
        totalquantity                 TYPE p LENGTH 16 DECIMALS 3,
        totalgrossweight              TYPE p LENGTH 16 DECIMALS 3,
        totalamountkor                TYPE f,
        totaldistributedamount        TYPE f,
        remainingdistributableamount  TYPE f,
        _Item                         TYPE zttgsmm001230,
        _Selected                     TYPE zttgsmm001260,
      END OF ty_inputs,
      BEGIN OF ty_output,
        status          TYPE c LENGTH 1,
        message         TYPE string,
        element         TYPE string,
        SupplierInvoice TYPE re_belnr,
      END OF ty_output.

    DATA: ls_inputs TYPE ty_inputs.
    DATA: ls_output TYPE ty_output.
  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.


CLASS ZCL_CREATEDSUPPINVCSDUTY_HTTP IMPLEMENTATION.

  METHOD if_http_service_extension~handle_request.
    DATA(lv_method) = request->get_method(  ).
    DATA lv_chkvalidation TYPE abap_boolean.
    CLEAR : lv_chkvalidation.
    CASE lv_method.
      WHEN 'POST'.
        "*********************************************************************
        " Get Body
        "*********************************************************************
        DATA(lv_body) = request->get_text(  ).
        /ui2/cl_json=>deserialize( EXPORTING json = lv_body
                                   CHANGING  data = ls_inputs ).
        " 소문자-> 대문자 전환
        TRANSLATE ls_inputs-supplierinvoiceidbyinvcgparty TO UPPER CASE.
        "*********************************************************************
        " Validation Check
        "*********************************************************************
        " HBL No. 중복 방지
        SELECT SINGLE * FROM zc_splinvcidinvcgparty_vh WHERE supplierinvoiceidbyinvcgparty = @ls_inputs-supplierinvoiceidbyinvcgparty INTO @DATA(LS_supplierinvoiceidbyinvcgpar).
        IF sy-subrc = 0.
          ls_output-message = '기존에 존재하고 있는 HBL No.입니다.'.
          ls_output-status = 'F'.
          ls_output-element = 'Supplierinvoiceidbyinvcgparty'.
          response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
          response->set_status( '400' ).
          response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
          lv_chkvalidation = 'X'.
        ENDIF.
        " 헤더 텍스트 중복 방지
        SELECT SINGLE DocumentHeaderText FROM I_SupplierInvoiceAPI01 WHERE DocumentHeaderText = @ls_inputs-DocumentHeaderText INTO @DATA(LS_DocumentHeaderText).
        IF sy-subrc = 0.
          ls_output-message = '기존에 존재하고 있는 헤더 텍스트 입니다.'.
          ls_output-status = 'F'.
          ls_output-element = 'DocumentHeaderText'.
          response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
          response->set_status( '400' ).
          response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
          lv_chkvalidation = 'X'.
        ENDIF.

        " Item 배부금액이 전부 0일 경우 트랜잭션 방지
        DATA lv_check0 TYPE abap_boolean VALUE abap_false.
        CLEAR : lv_check0.
        LOOP AT ls_inputs-_item INTO DATA(ls_item_check0).
          IF ls_item_check0-amountindistribution <> 0.
            lv_check0 = abap_true.
          ENDIF.
        ENDLOOP.
        IF lv_check0 = abap_false.
          ls_output-message = '배부금액이 전부 0인 상태로 송장을 생성할 수 없습니다.'.
          ls_output-status = 'F'.
          ls_output-element = 'DistributedAmount'.
          response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
          response->set_status( '400' ).
          response->set_text( /ui2/cl_json=>serialize( data = ls_output ) ).
          lv_chkvalidation = 'X'.
        ENDIF.
        "*********************************************************************
        " 송장 전기 데이터 가공
        "*********************************************************************
        IF lv_chkvalidation = ''.
          DATA : lt_table TYPE TABLE FOR ACTION IMPORT i_supplierinvoicetp~create.
          CLEAR : lt_table,lt_table[].
          APPEND INITIAL LINE TO lt_table ASSIGNING FIELD-SYMBOL(<fs_table>).
          <fs_table>-%cid = 'supplierinvoice'.
          <fs_table>-%param = VALUE #( postingdate = ls_inputs-PostingDate
                                       companycode = '4310'
                                       documentdate = ls_inputs-DocumentDate
                                       supplierinvoiceidbyinvcgparty = ls_inputs-SupplierInvoiceIDByInvcgParty
                                       invoicingparty = CONV zdegsmm001250( ls_inputs-InvoicingParty )
                                       DocumentHeaderText = ls_inputs-documentheadertext
                                       documentcurrency = 'KRW'
                                       taxdeterminationdate = ls_inputs-PostingDate
                                       paymentterms = ls_inputs-PaymentTerms
                                       invoicegrossamount = CONV rmwwr( ls_inputs-invoicegrossamount ) / 100
                                       _taxes = VALUE #( (
                                          taxcode = ls_inputs-TaxCode
                                          documentcurrency = 'KRW'
                                          companycodecurrency = 'KRW'
                                          TaxAmountInDocCry = CONV rmwwr( ls_inputs-TaxAmountInCoCodeCrcy ) / 100 ) )
                                       ).

          SELECT purchaseorder, Supplier
            FROM I_PurchaseOrderAPI01 WITH PRIVILEGED ACCESS
           WHERE PurchaseOrder IN (
                      SELECT PurchaseOrder
                        FROM @ls_inputs-_item AS item )
                 INTO TABLE @DATA(lt_posupp).
          LOOP AT ls_inputs-_item ASSIGNING FIELD-SYMBOL(<fs_item>).
            IF <fs_item>-AmountInDistribution = 0.
                CONTINUE.
            ENDIF.
            APPEND INITIAL LINE TO <fs_table>-%param-_itemswithporeference ASSIGNING FIELD-SYMBOL(<fs_itemswithporeference>).
            <fs_itemswithporeference> = VALUE #(
                  purchaseorder = <fs_item>-PurchaseOrder
                  purchaseorderitem = <fs_item>-PurchaseOrderItem
                  documentcurrency = 'KRW'
                  supplierinvoiceitem = CONV rblgp( sy-tabix )
                  purchaseorderquantityunit = <fs_item>-PurchaseOrderQuantityUnit
                  supplierinvoiceitemamount = CONV wrbtr( <fs_item>-AmountInDistribution ) / 100
                  quantityinpurchaseorderunit = <fs_item>-quantityinpurchaseorderunit
                  taxcode = ls_inputs-TaxCode ).
            READ TABLE lt_posupp WITH KEY PurchaseOrder = <fs_item>-purchaseorder REFERENCE INTO DATA(LR_posupp).
            <fs_itemswithporeference>-FreightSupplier = LR_posupp->Supplier.
            CASE ls_inputs-SuplrInvcDeliveryCostCndnType.
              WHEN 'ZFA1'.
                <fs_itemswithporeference>-SuplrInvcDeliveryCostCndnType = <fs_item>-SuplrInvcDeliveryCostCndnType.
                <fs_itemswithporeference>-SuplrInvcDeliveryCostCndnStep = '760'.
                <fs_itemswithporeference>-SuplrInvcDeliveryCostCndnCount = '001'.
              WHEN 'ZFB1'.
                <fs_itemswithporeference>-SuplrInvcDeliveryCostCndnType = <fs_item>-SuplrInvcDeliveryCostCndnType.
                <fs_itemswithporeference>-SuplrInvcDeliveryCostCndnStep = '770'.
                <fs_itemswithporeference>-SuplrInvcDeliveryCostCndnCount = '001'.
            ENDCASE.
          ENDLOOP.
          "*********************************************************************
          " 송장 전기
          "*********************************************************************
          MODIFY ENTITIES OF i_supplierinvoicetp FORWARDING PRIVILEGED
                  ENTITY supplierinvoice
                      EXECUTE create
                         AUTO FILL CID
                           WITH lt_table
                           MAPPED DATA(lt_mappded)
                           FAILED DATA(lt_failed)
                           REPORTED DATA(lt_reported).
          IF lt_failed IS INITIAL.
            DATA : lv_new_supplierinvoice TYPE re_belnr,
                   lv_new_fiscalyear      TYPE gjahr.
            CLEAR : lv_new_supplierinvoice, lv_new_fiscalyear.
            "*********************************************************************
            " 송장 전기 성공 후 처리 - 송장 전기 생성 리스트 저장
            "*********************************************************************
            COMMIT ENTITIES RESPONSE OF i_supplierinvoicetp
                  FAILED DATA(lt_commit_faield)
                  REPORTED DATA(lt_commit_reported).
            DATA(lv_date) = cl_abap_context_info=>get_system_date(  ).
            DATA(lv_time) = cl_abap_context_info=>get_system_TIME(  ).
            DATA : lv_timestamp TYPE abp_creation_tstmpl.
            TRY.
                DATA(lv_timezone) = cl_abap_context_info=>get_user_time_zone(  ).
                CONVERT DATE lv_date TIME lv_time INTO TIME STAMP lv_timestamp TIME ZONE lv_timezone.
              CATCH cx_abap_context_info_error INTO DATA(LO__abap_context_info_error).
                DATA(lo_message) = LO__abap_context_info_error->get_text(  ).
                "handle exception
            ENDTRY.

            DATA lt_new_supphead TYPE TABLE OF ztgsmm001220.
            DATA lt_new_suppitem TYPE TABLE OF ztgsmm001231.
            CLEAR: lt_new_supphead, lt_new_supphead[], lt_new_suppitem, lt_new_suppitem[].
            LOOP AT lt_commit_reported-supplierinvoice ASSIGNING FIELD-SYMBOL(<fs_supplierinvoice_new>).
              APPEND INITIAL LINE TO lt_new_supphead ASSIGNING FIELD-SYMBOL(<fs_new_supphead>).
              MOVE-CORRESPONDING ls_inputs TO <fs_new_supphead>.
              lv_new_supplierinvoice = <fs_supplierinvoice_new>-SupplierInvoice.
              lv_new_fiscalyear = <fs_supplierinvoice_new>-SupplierInvoiceFiscalYear.
              <fs_new_supphead>-supplierinvoice = lv_new_supplierinvoice.
              <fs_new_supphead>-fiscalyear = lv_new_fiscalyear.
              <fs_new_supphead>-created_by = cl_abap_context_info=>get_user_technical_name(  ).
              <fs_new_supphead>-created_at = lv_timestamp.
              <fs_new_supphead>-last_changed_by = cl_abap_context_info=>get_user_technical_name(  ).
              <fs_new_supphead>-last_changed_at = lv_timestamp.
              <fs_new_supphead>-Spplytempamount = <fs_new_supphead>-Spplytempamount / 100.
              <fs_new_supphead>-Invoicegrossamount = <fs_new_supphead>-Invoicegrossamount / 100.
              <fs_new_supphead>-taxamountincocodecrcy = <fs_new_supphead>-taxamountincocodecrcy / 100.
              <fs_new_supphead>-totalamountkor = CONV rmwwr( ls_inputs-totalamountkor ).
              <fs_new_supphead>-totaldistributedamount = CONV rmwwr( ls_inputs-totaldistributedamount ).
              <fs_new_supphead>-remainingdistributableamount = CONV rmwwr( ls_inputs-remainingdistributableamount ).
              TRY.
                  <fs_new_supphead>-id = cl_system_uuid=>create_uuid_x16_static(  ).
                CATCH cx_uuid_error INTO DATA(lo_uuid_error).
                  DATA(ls_errormessage) = lo_uuid_error->get_text(  ).
              ENDTRY.
              LOOP AT ls_inputs-_item INTO DATA(ls_item).
                APPEND INITIAL LINE TO lt_new_suppitem ASSIGNING FIELD-SYMBOL(<fs_new_suppitem>).
                MOVE-CORRESPONDING ls_item TO <fs_new_suppitem>.
                <fs_new_suppitem>-suppllierinvoice = lv_new_supplierinvoice.
                <fs_new_suppitem>-fiscalyear = lv_new_fiscalyear.
                <fs_new_suppitem>-ref_head = <fs_new_supphead>-id.
                <fs_new_suppitem>-supplierinvoiceitemamountkor = CONV wrbtr( ls_item-supplierinvoiceitemamountkor ).

                <fs_new_suppitem>-created_by = cl_abap_context_info=>get_user_technical_name(  ).
                <fs_new_suppitem>-created_at = lv_timestamp.
                <fs_new_suppitem>-last_changed_by = cl_abap_context_info=>get_user_technical_name(  ).
                <fs_new_suppitem>-last_changed_at = lv_timestamp.
                TRY.
                    <fs_new_suppitem>-id = cl_system_uuid=>create_uuid_x16_static(  ).
                  CATCH cx_uuid_error INTO DATA(lo_uuid_error2).
                    DATA(ls_errormessage2) = lo_uuid_error2->get_text(  ).
                ENDTRY.
              ENDLOOP.
            ENDLOOP.
            INSERT ztgsmm001220 FROM TABLE @lt_new_supphead.
            INSERT ztgsmm001231 FROM TABLE @lt_new_suppitem.
            "*********************************************************************
            " 송장 전기 성공 후 처리 - 송장 생성 이력 저장
            "*********************************************************************
            DATA lt_history TYPE TABLE OF ztgsmm001210.
            CLEAR : lt_history, lt_history[].
            LOOP AT ls_inputs-_selected INTO DATA(lS_selected).
              APPEND INITIAL LINE TO lt_history ASSIGNING FIELD-SYMBOL(<fs_history>).
              <fs_history>-targetinoivce = lv_new_supplierinvoice.
              <fs_history>-targetfiscalyear = lv_new_fiscalyear.
              <fs_history>-suplrinvcdeliverycostcndntype = ls_inputs-SuplrInvcDeliveryCostCndnType.
              <fs_history>-sorcefiscalyear = ls_selected-fiscalyear.
              <fs_history>-sorceinoivce = ls_selected-supplierinvoice.
              <fs_history>-created_by = cl_abap_context_info=>get_user_technical_name(  ).
              <fs_history>-created_at = lv_timestamp.
              <fs_history>-last_changed_by = cl_abap_context_info=>get_user_technical_name(  ).
              <fs_history>-last_changed_at = lv_timestamp.
              TRY.
                  <fs_history>-id = cl_system_uuid=>create_uuid_x16_static(  ).
                CATCH cx_uuid_error INTO DATA(lo_uuid_error_3).
                  DATA(ls_errormessage3) = lo_uuid_error_3->get_text(  ).
              ENDTRY.
            ENDLOOP.
            INSERT ztgsmm001210 FROM TABLE @lt_history.
            "*********************************************************************
            " Response 보내기
            "*********************************************************************
            "IF sy-subrc = 0.
            ls_output-message = '송장 생성에 성공하였습니다.'.
            ls_output-status = 'S'.
            ls_output-supplierinvoice = lv_new_supplierinvoice.
            response->set_status( '200' ).
            "ENDIF.
          ELSE.
            LOOP AT lt_failed-supplierinvoice INTO DATA(lt_faield_action).
              CASE lt_faield_action-%fail-cause.
                WHEN if_abap_behv=>cause-unauthorized.
                  ls_output-message = '송장 생성 권한이 없습니다.'.
                  response->set_status( '403' ).
                WHEN if_abap_behv=>cause-unspecific.
                  ls_output-message = '송장 생성에 실패하였습니다. 입력하신 정보를 확인 해주세요'.
                  response->set_status( '400' ).
              ENDCASE.
            ENDLOOP.
            ls_output-status = 'F'.
          ENDIF.

          DATA(lv_return) = /ui2/cl_json=>serialize( data = ls_output ).
          response->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
          response->set_text( lv_return ).
        ENDIF.
      WHEN OTHERS.
        response->set_status( '405' ).
        ls_output-message = '허용되지 않는 메서드입니다.'.
        ls_output-status = 'F'.
        response->set_text(  /ui2/cl_json=>serialize( data = ls_output ) ).
    ENDCASE.
  ENDMETHOD.

  METHOD if_oo_adt_classrun~main.
    UPDATE ztgsmm001231
    SET supplierinvoiceitemamountkor = '4558713.80'
    WHERE supplierinvoiceitemamountkor = '45587138000000.00'.
    "DELETE FROM ztgsmm001310.
    "DELETE FROM ztgsmm001320.
    "DELETE FROM ztgsmm001210.
    "DELETE FROM ztgsmm001220.
    "DELETE FROM ztgsmm001231 WHERE suppllierinvoice <> 0.
  ENDMETHOD.
ENDCLASS.
