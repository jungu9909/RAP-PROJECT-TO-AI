

###########################
CLASS zbp_i_criticality DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF zi_criticality01.
ENDCLASS.


CLASS ZBP_I_CRITICALITY IMPLEMENTATION.
ENDCLASS.
#########
CLASS lhc_criticality DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR criticality RESULT result.
    METHODS criticality_remarks FOR DETERMINE ON SAVE
      IMPORTING keys FOR criticality~criticality_remarks.
    METHODS chkuserdata FOR MODIFY
      IMPORTING keys FOR ACTION criticality~chkuserdata RESULT result.
ENDCLASS.
CLASS lhc_criticality IMPLEMENTATION.
  METHOD get_instance_authorizations.
  ENDMETHOD.
  METHOD criticality_remarks.
    DATA lt_KEYS TYPE TABLE FOR READ IMPORT zi_criticality01.
    CLEAR : lt_KEYS, lt_KEYS[].
    MOVE-CORRESPONDING keys TO lt_KEYS.
    READ ENTITIES OF zi_criticality01 IN LOCAL MODE
      ENTITY criticality
       ALL FIELDS WITH lt_KEYS
       RESULT DATA(lt_result)
       FAILED DATA(lt_faeild)
       REPORTED DATA(lt_reported).
    IF lt_faeild IS INITIAL.
      LOOP AT lt_result ASSIGNING FIELD-SYMBOL(<FS_result>).
        CASE <FS_result>-Criticality.
          WHEN 1.
            <FS_result>-Remarks = |만료일 - { <FS_result>-DaysTo } 일 미만|.
          WHEN 2.
            <FS_result>-Remarks = |경고 - { <FS_result>-DaysFrom }일 ~ { <FS_result>-DaysTo }일|.
          WHEN 3.
            <FS_result>-Remarks =  |안전 - { <FS_result>-DaysFrom }일 이상|.
        ENDCASE.
        MODIFY ENTITIES OF zi_criticality01 IN LOCAL MODE
          ENTITY criticality
           UPDATE FIELDS ( Remarks )
              WITH VALUE #( ( id = <fs_result>-Id
                              Remarks = <fs_result>-Remarks
                              %control-Remarks = if_abap_behv=>mk-on ) )
              FAILED DATA(lt_modi_failed)
              MAPPED DATA(lt_modi_mapped)
              REPORTED DATA(lt_modi_reported).
        MOVE-CORRESPONDING lt_modi_reported-criticality TO reported-criticality.
        "reported-criticality = lt_modi_reported.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
  METHOD chkuserdata.
    DATA(lv_thisuser) = cl_abap_context_info=>get_user_technical_name(  ).
    SELECT *
      FROM ztgsmm0110
     WHERE created_by = @lv_thisuser
      AND  delete_flag = ''
      INTO TABLE @DATA(LT_ztgsmm0110).
    IF sy-subrc <> 0.
      DATA lt_result TYPE TABLE FOR ACTION RESULT zi_criticality01\\criticality~chkuserdata.
      "APPEND INITIAL LINE TO LT_RESULT ASSIGNING FIELD-SYMBOL(<FS_RESULT>).
      MODIFY ENTITIES OF zi_criticality01 IN LOCAL MODE
       ENTITY criticality
        CREATE AUTO FILL CID FIELDS ( criticality daysfrom daysto remarks deleteflag )
        WITH VALUE #(   ( Criticality = 1
                          DaysFrom = -10000
                          DaysTo = 0
                          Remarks = '만료일 - 0일 미만'
                          %control-Criticality = if_abap_behv=>mk-on
                          %control-DaysFrom = if_abap_behv=>mk-on
                          %control-DaysTo = if_abap_behv=>mk-on
                          %control-Remarks = if_abap_behv=>mk-on
                        )
                        ( Criticality = 2
                          DaysFrom = 1
                          DaysTo = 30
                          Remarks = '경고 - 1일 ~ 30일'
                           %control-Criticality = if_abap_behv=>mk-on
                          %control-DaysFrom = if_abap_behv=>mk-on
                          %control-DaysTo = if_abap_behv=>mk-on
                          %control-Remarks = if_abap_behv=>mk-on
                        )
                        ( Criticality = 3
                          DaysFrom = 31
                          DaysTo = 9999
                          Remarks = '안전 - 31일 이상'
                           %control-Criticality = if_abap_behv=>mk-on
                          %control-DaysFrom = if_abap_behv=>mk-on
                          %control-DaysTo = if_abap_behv=>mk-on
                          %control-Remarks = if_abap_behv=>mk-on
                        )
        )
        MAPPED DATA(lS_MAPPED)
        FAILED DATA(lt_failed)
        REPORTED DATA(lt_reported).

      DATA lt_read_created TYPE TABLE FOR READ IMPORT zi_criticality01.
      CLEAR : lt_read_created, lt_read_created[].
      MOVE-CORRESPONDING ls_mapped-criticality TO lt_read_created.
      READ ENTITIES OF zi_criticality01 IN LOCAL MODE
        ENTITY criticality
        ALL FIELDS WITH lt_read_created
         RESULT DATA(lt_read_result)
         REPORTED DATA(lt_read_reported)
         FAILED DATA(lt_read_failed).

      LOOP AT lt_read_result ASSIGNING FIELD-SYMBOL(<FS_read_result>).
        APPEND INITIAL LINE TO result ASSIGNING FIELD-SYMBOL(<FS_action_result>).
        <FS_action_result>-%cid = keys[ 1 ]-%cid.
        MOVE-CORRESPONDING <FS_read_result> TO <fs_action_result>-%param.
        <fs_action_result>-%param-days_from = <FS_read_result>-DaysFrom.
        <fs_action_result>-%param-days_to = <FS_read_result>-DaysTo.
      ENDLOOP.

    ELSE.
      LOOP AT LT_ztgsmm0110 ASSIGNING FIELD-SYMBOL(<FS_ztgsmm0110>).
        APPEND INITIAL LINE TO result ASSIGNING FIELD-SYMBOL(<fs_action_exits_result>).
        <fs_action_exits_result>-%cid = keys[ 1 ]-%cid.
        MOVE-CORRESPONDING <FS_ztgsmm0110> TO <fs_action_exits_result>-%param.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
ENDCLASS.
CLASS lsc_ZI_CRITICALITY01 DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.
  PRIVATE SECTION.
    METHODS save_gsmm0110h
      IMPORTING
        is_gsmm0110 TYPE ztgsmm0110
        iv_action   TYPE zgsdecm0110
      EXPORTING
        ev_message  TYPE string
        ev_status   TYPE text10.
ENDCLASS.
CLASS lsc_ZI_CRITICALITY01 IMPLEMENTATION.
  METHOD save_gsmm0110h.
    DATA: ls_gsmm0110h TYPE ztgsmm0110h.
    CLEAR: lS_gsmm0110h, ev_status, ev_message.
    TRY.
        MOVE-CORRESPONDING is_gsmm0110 TO ls_gsmm0110h.
        lS_gsmm0110h-id = cl_system_uuid=>create_uuid_x16_static(  ).
        lS_gsmm0110h-refhead = is_gsmm0110-id.
        lS_gsmm0110h-action = iv_action.
      CATCH cx_uuid_error INTO DATA(lo_error).
        ev_message = 'GUID Create Error'.
        ev_status = 'F'.
    ENDTRY.
    CHECK ev_status IS INITIAL.
    INSERT ztgsmm0110h FROM @ls_gsmm0110h.
    IF sy-subrc = 0.
      ev_message = '히스토리 데이터 저장 성공'.
      ev_status = 'S'.
    ELSE.
      ev_message = '히스토리 데이터 저장 실패'.
      ev_status = 'F'.
    ENDIF.

  ENDMETHOD.
  METHOD save_modified.
    IF create-criticality IS NOT INITIAL.
      DATA lt_gsmm0110 TYPE TABLE OF ztgsmm0110.
      CLEAR:  lt_gsmm0110, lt_gsmm0110[].
      "MOVE-CORRESPONDING create-criticality TO lt_gsmm0110.
      LOOP AT create-criticality INTO DATA(LS_create_criticality).
        APPEND INITIAL LINE TO lt_gsmm0110 ASSIGNING FIELD-SYMBOL(<FS_gsmm0110>).
        MOVE-CORRESPONDING LS_create_criticality TO <FS_gsmm0110>.
        <FS_gsmm0110>-created_at = ls_create_criticality-CreatedAt.
        <FS_gsmm0110>-created_by = ls_create_criticality-CreatedBy.
        <FS_gsmm0110>-days_from = ls_create_criticality-DaysFrom.
        <FS_gsmm0110>-days_to = ls_create_criticality-DaysTo.
        <FS_gsmm0110>-delete_flag = ls_create_criticality-DeleteFlag.
        <FS_gsmm0110>-last_changed_at = ls_create_criticality-LastChangedAt.
        <FS_gsmm0110>-last_changed_by = ls_create_criticality-LastChangedBy.
      ENDLOOP.
      """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
      "  Create
      """"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
      INSERT ztgsmm0110 FROM TABLE @lt_gsmm0110.
      """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
      "  Hisotry - Create
      """"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
      LOOP AT lt_gsmm0110 INTO DATA(Ls_gsmm0110_c).
        save_gsmm0110h(
          EXPORTING
              is_gsmm0110 = Ls_gsmm0110_c
              iv_action = 'C'
          IMPORTING
              ev_message = DATA(lv_message_C)
              ev_status = DATA(lv_status_C)
           ).
      ENDLOOP.
    ENDIF.
    IF update-criticality IS NOT INITIAL.
      LOOP AT update-criticality INTO DATA(LS_criticality).
        SELECT SINGLE * FROM ztgsmm0110 WHERE id = @ls_criticality-Id INTO @DATA(LS_ztgsmm0110_U) .
        IF LS_criticality-%control-DaysFrom = if_abap_behv=>mk-on.
          LS_ztgsmm0110_U-days_from = ls_criticality-DaysFrom.
        ENDIF.
        IF LS_criticality-%control-DaysTo = if_abap_behv=>mk-on.
          LS_ztgsmm0110_U-days_to = ls_criticality-DaysTo.
        ENDIF.
        IF LS_criticality-%control-Remarks = if_abap_behv=>mk-on.
          LS_ztgsmm0110_U-remarks = ls_criticality-Remarks.
        ENDIF.
        """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        "  Update
        """"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        MODIFY ztgsmm0110 FROM @LS_ztgsmm0110_U.
        """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        "  Hisotry - Update
        """"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        save_gsmm0110h(
          EXPORTING
              is_gsmm0110 = ls_ztgsmm0110_U
              iv_action = 'U'
          IMPORTING
              ev_message = DATA(lv_message_U)
              ev_status = DATA(lv_status_U)
           ).
      ENDLOOP.
    ENDIF.
    IF delete-criticality IS NOT INITIAL.
      LOOP AT delete-criticality INTO DATA(LS_delete_criticality).
        SELECT SINGLE * FROM ztgsmm0110 WHERE id = @LS_delete_criticality-Id INTO @DATA(LS_ztgsmm0110_d).
        LS_ztgsmm0110_d-delete_flag = abap_true.
        """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        "  Delete
        """"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        MODIFY ztgsmm0110 FROM @LS_ztgsmm0110_d.

        """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        "  Hisotry - Delete
        """"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        save_gsmm0110h(
          EXPORTING
              is_gsmm0110 = LS_ztgsmm0110_d
              iv_action = 'D'
          IMPORTING
              ev_message = DATA(lv_message_D)
              ev_status = DATA(lv_status_D)
           ).

      ENDLOOP.
    ENDIF.

  ENDMETHOD.
  METHOD cleanup_finalize.
  ENDMETHOD.
ENDCLASS.
###########################
CLASS zbp_i_emailreceiver DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF zi_emailreceiver01.
ENDCLASS.


CLASS ZBP_I_EMAILRECEIVER IMPLEMENTATION.
ENDCLASS.
#########
CLASS lhc_mailreceivers DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR mailreceivers RESULT result.
    METHODS beforesave FOR VALIDATE ON SAVE
      IMPORTING keys FOR mailreceivers~beforesave.
ENDCLASS.
CLASS lhc_mailreceivers IMPLEMENTATION.
  METHOD get_instance_authorizations.
  ENDMETHOD.
  METHOD beforesave.
  "이메일 중복체크 로직 추가 250716
*필수값 체크
    READ ENTITIES OF zi_emailreceiver01 IN LOCAL MODE
    ENTITY mailreceivers
    ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_resulted)
    FAILED DATA(lt_failed)
    REPORTED DATA(lt_reported).
    LOOP AT lt_resulted INTO DATA(ls_mailreceivers).
      DATA(lv_error) = abap_false.
      IF ls_mailreceivers-Username IS INITIAL OR
      ls_mailreceivers-Useremail IS INITIAL.
        lv_error = abap_true.
      ENDIF.
*필수값 오류날 경우
      IF lv_error = abap_true.
        APPEND VALUE #( %create = if_abap_behv=>mk-on
                        %fail-cause = if_abap_behv=>cause-conflict
                        id = ls_mailreceivers-Id ) TO
                        failed-mailreceivers.
        APPEND VALUE #( %create = if_abap_behv=>mk-on
                        %msg = new_message(
                            id = 'ZMCGSMM0110'
                            number = '001'
                            severity = if_abap_behv_message=>severity-error
                        )
        ) TO reported-mailreceivers.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
CLASS lsc_ZI_EMAILRECEIVER01 DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.
  PRIVATE SECTION.
    METHODS save_gsmm0120h
      IMPORTING
        is_gsmm0120 TYPE ztgsmm0120
        iv_action   TYPE zgsdecm0110
      EXPORTING
        ev_message  TYPE string
        ev_status   TYPE text10.
ENDCLASS.
CLASS lsc_ZI_EMAILRECEIVER01 IMPLEMENTATION.
  METHOD save_gsmm0120h.
    DATA: ls_gsmm0120h TYPE ztgsmm0120h.
    CLEAR: lS_gsmm0120h, ev_status, ev_message.
    TRY.
        MOVE-CORRESPONDING is_gsmm0120 TO ls_gsmm0120h.
        lS_gsmm0120h-id = cl_system_uuid=>create_uuid_x16_static(  ).
        lS_gsmm0120h-refhead = is_gsmm0120-id.
        lS_gsmm0120h-action = iv_action.
      CATCH cx_uuid_error INTO DATA(lo_error).
        ev_message = 'GUID Create Error'.
        ev_status = 'F'.
    ENDTRY.
    CHECK ev_status IS INITIAL.
    INSERT ztgsmm0120h FROM @ls_gsmm0120h.
    IF sy-subrc = 0.
      ev_message = '히스토리 데이터 저장 성공'.
      ev_status = 'S'.
    ELSE.
      ev_message = '히스토리 데이터 저장 실패'.
      ev_status = 'F'.
    ENDIF.
  ENDMETHOD.
  METHOD save_modified.

    IF create-mailreceivers IS NOT INITIAL.
      DATA lt_gsmm0120 TYPE TABLE OF ztgsmm0120.
      CLEAR:  lt_gsmm0120, lt_gsmm0120[].
      "MOVE-CORRESPONDING create-criticality TO lt_gsmm0110.
      LOOP AT create-mailreceivers INTO DATA(LS_create_mailreceivers).
        APPEND INITIAL LINE TO lt_gsmm0120 ASSIGNING FIELD-SYMBOL(<FS_gsmm0120>).
        MOVE-CORRESPONDING LS_create_mailreceivers TO <FS_gsmm0120>.
        <FS_gsmm0120>-created_at = LS_create_mailreceivers-CreatedAt.
        <FS_gsmm0120>-created_by = LS_create_mailreceivers-CreatedBy.
        <FS_gsmm0120>-Useremail = LS_create_mailreceivers-Useremail.
        <FS_gsmm0120>-Userid = LS_create_mailreceivers-Userid.
        <FS_gsmm0120>-Username = LS_create_mailreceivers-Username.
        <FS_gsmm0120>-last_changed_at = LS_create_mailreceivers-LastChangedAt.
        <FS_gsmm0120>-last_changed_by = LS_create_mailreceivers-LastChangedBy.
      ENDLOOP.
      """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
      "  Hisotry - Create
      """"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
      LOOP AT lt_gsmm0120 INTO DATA(Ls_gsmm0120_c).
        save_gsmm0120h(
          EXPORTING
              is_gsmm0120 = Ls_gsmm0120_c
              iv_action = 'C'
          IMPORTING
              ev_message = DATA(lv_message_C)
              ev_status = DATA(lv_status_C)
           ).
      ENDLOOP.
    ENDIF.
    IF update-mailreceivers IS NOT INITIAL.
      LOOP AT update-mailreceivers INTO DATA(LS_mailreceivers).
        SELECT SINGLE * FROM ztgsmm0120 WHERE id = @LS_mailreceivers-Id INTO @DATA(LS_ztgsmm0120_U) .
        IF LS_mailreceivers-%control-Useremail = if_abap_behv=>mk-on.
          LS_ztgsmm0120_U-useremail = LS_mailreceivers-Useremail.
        ENDIF.
        IF LS_mailreceivers-%control-Userid = if_abap_behv=>mk-on.
          LS_ztgsmm0120_U-Userid = LS_mailreceivers-Userid.
        ENDIF.
        IF LS_mailreceivers-%control-Username = if_abap_behv=>mk-on.
          LS_ztgsmm0120_U-Username = LS_mailreceivers-Username.
        ENDIF.
        """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        "  Hisotry - Update
        """"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        save_gsmm0120h(
          EXPORTING
              is_gsmm0120 = ls_ztgsmm0120_U
              iv_action = 'U'
          IMPORTING
              ev_message = DATA(lv_message_U)
              ev_status = DATA(lv_status_U)
           ).
      ENDLOOP.
    ENDIF.
    IF delete-mailreceivers IS NOT INITIAL.
      LOOP AT delete-mailreceivers INTO DATA(LS_delete_mailreceivers).
        SELECT SINGLE * FROM ztgsmm0120 WHERE id = @LS_delete_mailreceivers-Id INTO @DATA(LS_ztgsmm0120_d). "#EC CI_ALL_FIELDS_NEEDED
        """""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        "  Hisotry - Delete
        """"""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
        save_gsmm0120h(
          EXPORTING
              is_gsmm0120 = LS_ztgsmm0120_d
              iv_action = 'D'
          IMPORTING
              ev_message = DATA(lv_message_D)
              ev_status = DATA(lv_status_D)
           ).
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
  METHOD cleanup_finalize.
  ENDMETHOD.
ENDCLASS.
###########################
CLASS zcl_duematlist02 DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC .
  PUBLIC SECTION.
    INTERFACES if_amdp_marker_hdb .
    CLASS-METHODS:
      get_remainingdays FOR TABLE FUNCTION zi_duematlist02_tf,
      get_sumstock FOR TABLE FUNCTION zi_sumstock_tf.
  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.


CLASS ZCL_DUEMATLIST02 IMPLEMENTATION.

  METHOD get_remainingdays BY DATABASE FUNCTION
    FOR HDB LANGUAGE SQLSCRIPT
    OPTIONS READ-ONLY
    USING zi_duematlist01 zi_criticality01 zi_productstorage_2.
*    lt_duematlist2 = select * from zi_duematlist2(p_curr_date => :p_curr_date);
    lt_duematlist2 = select  duemat01.*
                     from zi_duematlist01 as duemat01
                     left outer join zi_productstorage_2 as prdstrg
                     on duemat01.Product = prdstrg.Product
                     where prdstrg.TotalShelfLife != 0;

    lt_criticality = select criticality, daysfrom, daysto, remarks
                     from zi_criticality01
                     where deleteflag is null or deleteflag <> 'X';
    lt_base = select
                     material,
                     plant,
                     batch,
                     supplier,
                     BatchBySupplier,
                     Customer,
                     InventorySpecialStockType,
                     storagelocation,
                     days_between( to_date(:p_curr_date), shelflifeexpirationdate ) as remaining_days,
*                     statuscode,
*                     statustext
                     MatlDocLatestPostgDate
                from :lt_duematlist2;
    lt_final = select
                b.material,
                b.plant,
                b.batch,
                b.supplier,
                b.BatchBySupplier,
                b.Customer,
                b.InventorySpecialStockType,
                b.storagelocation,
                b.remaining_days,
                c.criticality as statuscode,
                c.remarks     as statustext,
                b.MatlDocLatestPostgDate
            from :lt_base as b
            left outer join :lt_criticality as c
              on b.remaining_days between c.daysfrom and c.daysto;
  return select
            session_context('CLIENT') as client,
            material,
            plant,
            batch,
            supplier,
            BatchBySupplier,
            Customer,
            InventorySpecialStockType,
            storagelocation,
            remaining_days,
            statuscode,
            statustext,
            MatlDocLatestPostgDate
         from :lt_final;

  endmethod.

  METHOD get_sumstock BY DATABASE FUNCTION
    FOR HDB LANGUAGE SQLSCRIPT
     OPTIONS READ-ONLY
     USING zi_duematlist02.
    lt_base = select distinct *
              from zi_duematlist02(p_curr_date => :p_curr_date)
              where MatlDocLatestPostgDate <= :p_curr_date;
    lt_result = SELECT
                      material,
                      plant,
                      storagelocation,
                      batch,
                      supplier,
                      suppliername,
                      manufacturedate,
                      shelflifeexpirationdate,
                      totalshelflife,
                      remaining_days,
                      materialbaseunit,
                      searchdate,
                      progressrate,
                      statuscode,
                      statustext,
                      MatlDocLatestPostgDate,
                      ProductDescription,
                      ProductType,
                      MaterialTypeName,
                      customer,
                      customerName,
                      InventorySpecialStockType,
                      sum(availableStock)            as availableStock,
                      sum(qualityInspectionStock)    as qualityInspectionStock,
                      sum(blockedStock)              as blockedStock,
                      sum(restrictedStock)           as restrictedStock
                from :lt_base
                group by
                      material,
                      plant,
                      storagelocation,
                      batch,
                      supplier,
                      suppliername,
                      manufacturedate,
                      shelflifeexpirationdate,
                      totalshelflife,
                      remaining_days,
                      materialbaseunit,
                      searchdate,
                      progressrate,
                      statuscode,
                      statustext,
                      MatlDocLatestPostgDate,
                      ProductDescription,
                      ProductType,
                      MaterialTypeName,
                      customer,
                      customerName,
                      InventorySpecialStockType
                      ;
          return select
                     session_context('CLIENT') as client,
                     material,
                       plant,
                       storagelocation,
                       batch,
                       supplier,
                       suppliername,
                       manufacturedate,
                       shelflifeexpirationdate,
                       totalshelflife,
                       remaining_days,
                       materialbaseunit,
                       searchdate,
                       progressrate,
                       statuscode,
                       statustext,
                       availableStock,
                       qualityInspectionStock,
                       blockedStock,
                       restrictedStock,
                       MatlDocLatestPostgDate,
                       ProductDescription,
                      ProductType,
                      MaterialTypeName,
                      customer,
                      customerName,
                      InventorySpecialStockType
      from :lt_result;


  endmethod.
ENDCLASS.
#########
###########################
CLASS zcl_shelflife_expdt_jobcatlog DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC .
  PUBLIC SECTION.
    INTERFACES if_apj_dt_exec_object .
    INTERFACES if_apj_rt_exec_object .
    INTERFACES if_oo_adt_classrun.
  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.


CLASS ZCL_SHELFLIFE_EXPDT_JOBCATLOG IMPLEMENTATION.

  METHOD if_apj_dt_exec_object~get_parameters.
    et_parameter_def = VALUE #(
        ( selname = 'DOMAIN' kind = if_apj_dt_exec_object=>parameter
          datatype = 'C'
          length = 200
          param_text = 'Domain'
          changeable_ind = abap_true
          mandatory_ind = abap_true
          list_ind = abap_false )
      ).
  ENDMETHOD.

  METHOD if_apj_rt_exec_object~execute.
*#EC CI_NOORDER
    LOOP AT it_parameters INTO DATA(l_parameter).
      CASE l_parameter-selname.
        WHEN 'DOMAIN'.
          DATA(lv_domain) = l_parameter-low.
      ENDCASE.
    ENDLOOP.
    IF lv_domain IS INITIAL.
      lv_domain = 'my423435.s4hana.cloud.sap'.
    ENDIF.
    DATA: lv_mail_subject  TYPE cl_bcs_mail_message=>ty_subject,
          lv_mail_content  TYPE string,
          lv_mail_Table    TYPE string,
          lv_system_date   TYPE d,
          lv_curr_date_str TYPE string.
    lv_system_date = cl_abap_context_info=>get_system_date( ).
    lv_curr_date_str = |{ lv_system_date+0(4) }-{ lv_system_date+4(2) }-{ lv_system_date+6(2) }|.
    SELECT  material
            ,batch
            ,storagelocation
            ,customer
            ,customerName
            ,InventorySpecialStockType
            ,manufacturedate
            ,shelflifeexpirationdate
            ,totalshelflife
            ,remaining_days
            ,Materialbaseunit
            ,SUM( availableStock ) AS availableStock
            ,SUM( qualityInspectionStock ) AS qualityInspectionStock
            ,SUM( blockedStock ) AS blockedStock
            ,SUM( restrictedStock ) AS restrictedStock
            ,ProductType
            ,MaterialTypeName
            ,ProductDescription
      FROM zc_duematlistfinal( p_curr_date = @lv_system_date )
      WITH PRIVILEGED ACCESS
     WHERE remaining_days <= 30
       AND remaining_days >= 1
     GROUP BY material, batch,storagelocation,customer,customerName,InventorySpecialStockType, manufacturedate,shelflifeexpirationdate
            ,totalshelflife, remaining_days, Materialbaseunit, ProductType, MaterialTypeName, ProductDescription
      ORDER BY producttype
      INTO TABLE @DATA(lt_duematlistfinal).
    lv_mail_table = |<table border="1" cellpadding="4" cellspacing="0" style="border-collapse:collapse;font-family:Arial;font-size:12px;">| &&
     |<thead style="background:#f2f2f2;">| &&
     |<tr>| &&
       |<th>자재타입</th>| &&
       |<th>자재타입내역</th>| &&
       |<th>자재번호</th>| &&
       |<th>자재명</th>| &&
       |<th>배치</th>| &&
       |<th>저장장소</th>| &&
       |<th>고객명</th>| &&          " customer
       |<th>고객</th>| &&            " customerName
       |<th>특별재고타입</th>| &&
       |<th>제조일</th>| &&
       |<th>만료일</th>| &&
       |<th>총셸프라이프일</th>| &&
       |<th>잔여일</th>| &&
       |<th>가용재고</th>| &&
       |<th>기본단위</th>| &&         " materialbaseunit
       |<th>품질검사재고</th>| &&
       |<th>보류재고</th>| &&
       |<th>사용제한재고</th>| &&
     |</tr></thead><tbody>|.
    "FIELD-SYMBOLS <row> TYPE any.
*    #EC CI_NOORDER
    LOOP AT lt_duematlistfinal ASSIGNING FIELD-SYMBOL(<row>).
*     #EC CI_NOORDER
      DATA lv_availablestock TYPE zgsdecm0140.
      DATA lv_qualityinspectionstock TYPE zgsdecm0140.
      DATA lv_blockedstock TYPE zgsdecm0140.
      DATA lv_restrictedstock TYPE zgsdecm0140.
      CLEAR:  lv_availablestock, lv_qualityinspectionstock, lv_blockedstock, lv_restrictedstock.
      lv_availablestock         = <row>-availablestock.
      lv_qualityinspectionstock = <row>-qualityinspectionstock.
      lv_blockedstock           = <row>-blockedstock.
      lv_restrictedstock        = <row>-restrictedstock.
      lv_mail_table &&= |<tr>| &&
                 " 자재타입 ProductType
              |<td>{ escape( val = <row>-producttype format = cl_abap_format=>e_html_text ) }</td>| &&
              " 자재타입내역 MaterialTypeName
              |<td>{ escape( val = <row>-materialtypename format = cl_abap_format=>e_html_text ) }</td>| &&
              " 자재번호 material
              |<td>{ escape( val = <row>-material format = cl_abap_format=>e_html_text ) }</td>| &&
              " 자재명 ProductDescription
              |<td>{ escape( val = <row>-ProductDescription format = cl_abap_format=>e_html_text ) }</td>| &&
              " 배치 batch
              |<td>{ escape( val = <row>-batch format = cl_abap_format=>e_html_text ) }</td>| &&
              " 저장장소 storagelocation
              |<td>{ escape( val = <row>-storagelocation format = cl_abap_format=>e_html_text ) }</td>| &&
              " 고객명 : customer  (요청 매핑 그대로)
              |<td>{ escape( val = <row>-customer format = cl_abap_format=>e_html_text ) }</td>| &&
              " 고객 : customerName
              |<td>{ escape( val = <row>-customername format = cl_abap_format=>e_html_text ) }</td>| &&
              " 특별재고타입 InventorySpecialStockType
              |<td>{ escape( val = <row>-inventoryspecialstocktype format = cl_abap_format=>e_html_text ) }</td>| &&
              " 제조일 manufacturedate (DATS 가정)
              |<td>{ COND string( WHEN <row>-manufacturedate IS INITIAL
                                   THEN ''
                                   ELSE |{ <row>-manufacturedate DATE = ISO }| ) }</td>| &&
              " 만료일 shelflifeexpirationdate (DATS 가정)
              |<td>{ COND string( WHEN <row>-shelflifeexpirationdate IS INITIAL
                                   THEN ''
                                   ELSE |{ <row>-shelflifeexpirationdate DATE = ISO }| ) }</td>| &&
              " 총셸프라이프일 totalshelflife (숫자 가정)
              |<td style="text-align:right;">{ COND string( WHEN <row>-totalshelflife IS INITIAL
                                                            THEN ''
                                                            ELSE |{ <row>-totalshelflife NUMBER = USER  }| ) }</td>| &&
              " 잔여일 remaining_days (숫자 가정)
              |<td style="text-align:right;">{ COND string( WHEN <row>-remaining_days IS INITIAL
                                                            THEN ''
                                                            ELSE |{ <row>-remaining_days NUMBER = USER }| ) }</td>| &&
              " 가용재고 availableStock
              |<td style="text-align:right;">{ COND string( WHEN <row>-availablestock IS INITIAL
                                                            THEN '0.000'
                                                            ELSE |{ lv_availablestock }| ) }</td>| &&
              " 기본단위 materialbaseunit
              |<td>{ escape( val = <row>-materialbaseunit format = cl_abap_format=>e_html_text ) }</td>| &&
              " 품질검사재고 qualityInspectionStock
              |<td style="text-align:right;">{ COND string( WHEN <row>-qualityinspectionstock IS INITIAL
                                                            THEN '0.000'
                                                            ELSE |{ lv_qualityinspectionstock }| ) }</td>| &&
              " 보류재고 blockedStock
              |<td style="text-align:right;">{ COND string( WHEN <row>-blockedstock IS INITIAL
                                                            THEN '0.000'
                                                            ELSE |{ lv_blockedstock }| ) }</td>| &&
              " 사용제한재고 restrictedStock
              |<td style="text-align:right;">{ COND string( WHEN <row>-restrictedstock IS INITIAL
                                                            THEN '0.000'
                                                            ELSE |{ lv_restrictedstock }| ) }</td>| &&


            |</tr>|            "#EC CI_NOORDER
            .
    ENDLOOP.
    lv_mail_table &&= |</tbody></table>|.

    lv_mail_subject = |[SAP] 자재 만료일 데일리 { cl_abap_context_info=>get_system_date(  ) } 일자|.
    lv_mail_content = |<h1>안녕하세요,</h1>| &&
                      |<p>우에무라 만료일 관리 알림에 대한 메일 본문입니다.</p>| &&
                      |<p>아래 링크를 클릭하시면 현재 기준일로 검색된 만료일 관리 데이터를 확인하실 수 있습니다.</p>| &&
                      |<a href="https://{ lv_domain }/ui#ShelfLife-manage?p_curr_date={ lv_curr_date_str }&viaEmail=true">Shelf-Life 만료일 관리 바로가기</a>| &&
                      |<p></p>|.
    lv_mail_content = lv_mail_content && lv_mail_table.
    " 수신자 읽기
    DATA lt_receivers TYPE STANDARD TABLE OF zi_emailreceiver01.
    SELECT *                                  "#EC CI_ALL_FIELDS_NEEDED
    FROM zi_emailreceiver01
    INTO TABLE @lt_receivers.                           "#EC CI_NOWHERE
    LOOP AT lt_receivers INTO DATA(ls_receiver).
      IF ls_receiver-useremail IS INITIAL.
        CONTINUE.
      ENDIF.
      DATA :lv_address TYPE cl_bcs_mail_message=>ty_address.
      lv_address = ls_receiver-useremail.
      TRY.
          DATA(lo_mail) = cl_bcs_mail_message=>create_instance( ).
          "lo_mail->set_sender( c_sender ).
          lo_mail->add_recipient( iv_address = lv_address ).
          lo_mail->set_subject( lv_mail_subject ).
          lo_mail->set_importance( cl_bcs_mail_message=>importance-low ).
          lo_mail->set_sensitivity( cl_bcs_mail_message=>sensitivity-confidential ).
          lo_mail->set_main( cl_bcs_mail_textpart=>create_instance(
              iv_content = lv_mail_content
              iv_content_type = 'text/html'
          ) ).
          DATA(lr_result) = lo_mail->send( ).
          DATA: ls_mail_status TYPE cl_bcs_mail_message=>tys_email_status,
                lt_statuses    TYPE cl_bcs_mail_message=>tyt_status.
          " 전송 후 상태 확인
          TRY.
              lr_result->get_email_status(
                  IMPORTING
                    es_mail_status = ls_mail_status
                    et_recipients_statuses = lt_statuses
              ).
            CATCH cx_bcs_mail INTO DATA(lcx_status_err).
              ls_mail_status-send_status = 'f'.
              ls_mail_status-status_message = lcx_status_err->get_text( ).
          ENDTRY.
          " 성공 로그 저장
          TRY.
              DATA(ls_success) = VALUE ztgsmm0130(
                identifier     = cl_system_uuid=>create_uuid_x16_static( )
                mail_subject   = lv_mail_subject
                mail_content   = lv_mail_content
                mail_receiver  = lv_address
                send_status    = ls_mail_status-send_status
                status_detail  = ls_mail_status-status_message
                jobdate        = cl_abap_context_info=>get_system_date( )
                jobtime        = cl_abap_context_info=>get_system_time( )
              ).
              INSERT ztgsmm0130 FROM @ls_success.
              COMMIT WORK.
            CATCH cx_uuid_error INTO DATA(exc_success).
              DATA(lv_check) = 'X'.
              " UUID 오류 무시 가능
          ENDTRY.
        CATCH cx_bcs_mail INTO DATA(lo_bcs_error).
          " 발송 실패시 로그
          TRY.
              DATA(ls_failed) = VALUE ztgsmm0130(
                identifier     = cl_system_uuid=>create_uuid_x16_static( )
                mail_subject   = lv_mail_subject
                mail_content   = lv_mail_content
                mail_receiver  = lv_address
                send_status    = 'f'
                status_detail  = lo_bcs_error->get_text( )
                jobdate        = cl_abap_context_info=>get_system_date( )
                jobtime        = cl_abap_context_info=>get_system_time( )
              ).
              INSERT ztgsmm0130 FROM @ls_failed.
              COMMIT WORK.
            CATCH cx_uuid_error INTO DATA(exc_fail).
              DATA(lv_check2) = 'X'.
          ENDTRY.
      ENDTRY.
    ENDLOOP.
  ENDMETHOD.

  METHOD if_oo_adt_classrun~main.
    DATA: lv_mail_subject  TYPE cl_bcs_mail_message=>ty_subject,
          lv_mail_content  TYPE string,
          lv_mail_table    TYPE string,
          lv_system_date   TYPE d,
          lv_curr_date_str TYPE string.
    lv_system_date = cl_abap_context_info=>get_system_date( ).
    lv_curr_date_str = |{ lv_system_date+0(4) }-{ lv_system_date+4(2) }-{ lv_system_date+6(2) }|.
    SELECT  material
      ,batch
      ,storagelocation
      ,customer
      ,customerName
      ,InventorySpecialStockType
      ,manufacturedate
      ,shelflifeexpirationdate
      ,totalshelflife
      ,remaining_days
      ,Materialbaseunit
      ,statuscode
      ,availableStock
      ,qualityInspectionStock
      ,blockedStock
      ,restrictedStock
      ,ProductType
      ,MaterialTypeName
FROM zc_duematlistfinal( p_curr_date = @lv_system_date )
WITH PRIVILEGED ACCESS
WHERE statuscode = '2'
INTO TABLE @DATA(lt_duematlistfinal).
    lv_mail_table = |<table border="1" cellpadding="4" cellspacing="0" style="border-collapse:collapse;font-family:Arial;font-size:12px;">| &&
     |<thead style="background:#f2f2f2;">| &&
     |<tr>| &&
       |<th>자재번호</th>| &&
       |<th>배치</th>| &&
       |<th>저장장소</th>| &&
       |<th>고객명</th>| &&          " customer
       |<th>고객</th>| &&            " customerName
       |<th>특별재고타입</th>| &&
       |<th>제조일</th>| &&
       |<th>만료일</th>| &&
       |<th>총셸프라이프일</th>| &&
       |<th>잔여일</th>| &&
       |<th>기본단위</th>| &&         " materialbaseunit
       |<th>가용재고</th>| &&
       |<th>품질검사재고</th>| &&
       |<th>보류재고</th>| &&
       |<th>사용제한재고</th>| &&
       |<th>자재타입</th>| &&
       |<th>자재타입내역</th>| &&
     |</tr></thead><tbody>|.
    "FIELD-SYMBOLS <row> TYPE any.
*          #EC CI_NOORDER
    LOOP AT lt_duematlistfinal ASSIGNING FIELD-SYMBOL(<row>).
*    #EC CI_NOORDER
      lv_mail_table &&= |<tr>| &&

              " 자재번호 material
              |<td>{ escape( val = <row>-material format = cl_abap_format=>e_html_text ) }</td>| &&
              " 배치 batch
              |<td>{ escape( val = <row>-batch format = cl_abap_format=>e_html_text ) }</td>| &&
              " 저장장소 storagelocation
              |<td>{ escape( val = <row>-storagelocation format = cl_abap_format=>e_html_text ) }</td>| &&
              " 고객명 : customer  (요청 매핑 그대로)
              |<td>{ escape( val = <row>-customer format = cl_abap_format=>e_html_text ) }</td>| &&
              " 고객 : customerName
              |<td>{ escape( val = <row>-customername format = cl_abap_format=>e_html_text ) }</td>| &&
              " 특별재고타입 InventorySpecialStockType
              |<td>{ escape( val = <row>-inventoryspecialstocktype format = cl_abap_format=>e_html_text ) }</td>| &&
              " 제조일 manufacturedate (DATS 가정)
              |<td>{ COND string( WHEN <row>-manufacturedate IS INITIAL
                                   THEN ''
                                   ELSE |{ <row>-manufacturedate DATE = ISO }| ) }</td>| &&
              " 만료일 shelflifeexpirationdate (DATS 가정)
              |<td>{ COND string( WHEN <row>-shelflifeexpirationdate IS INITIAL
                                   THEN ''
                                   ELSE |{ <row>-shelflifeexpirationdate DATE = ISO }| ) }</td>| &&
              " 총셸프라이프일 totalshelflife (숫자 가정)
              |<td style="text-align:right;">{ COND string( WHEN <row>-totalshelflife IS INITIAL
                                                            THEN ''
                                                            ELSE |{ <row>-totalshelflife NUMBER = USER }| ) }</td>| &&
              " 잔여일 remaining_days (숫자 가정)
              |<td style="text-align:right;">{ COND string( WHEN <row>-remaining_days IS INITIAL
                                                            THEN ''
                                                            ELSE |{ <row>-remaining_days NUMBER = USER }| ) }</td>| &&
              " 기본단위 materialbaseunit
              |<td>{ escape( val = <row>-materialbaseunit format = cl_abap_format=>e_html_text ) }</td>| &&
              " 가용재고 availableStock
              |<td style="text-align:right;">{ COND string( WHEN <row>-availablestock IS INITIAL
                                                            THEN '0.000'
                                                            ELSE |{ <row>-availablestock NUMBER = USER }| ) }</td>| &&
              " 품질검사재고 qualityInspectionStock
              |<td style="text-align:right;">{ COND string( WHEN <row>-qualityinspectionstock IS INITIAL
                                                            THEN '0.000'
                                                            ELSE |{ <row>-qualityinspectionstock NUMBER = USER }| ) }</td>| &&
              " 보류재고 blockedStock
              |<td style="text-align:right;">{ COND string( WHEN <row>-blockedstock IS INITIAL
                                                            THEN '0.000'
                                                            ELSE |{ <row>-blockedstock NUMBER = USER }| ) }</td>| &&
              " 사용제한재고 restrictedStock
              |<td style="text-align:right;">{ COND string( WHEN <row>-restrictedstock IS INITIAL
                                                            THEN '0.000'
                                                            ELSE |{ <row>-restrictedstock NUMBER = USER }| ) }</td>| &&
              " 자재타입 ProductType
              |<td>{ escape( val = <row>-producttype format = cl_abap_format=>e_html_text ) }</td>| &&
              " 자재타입내역 MaterialTypeName
              |<td>{ escape( val = <row>-materialtypename format = cl_abap_format=>e_html_text ) }</td>| &&
            |</tr>|.
    ENDLOOP.
    lv_mail_subject = |[SAP] 자재 만료일 데일리 { cl_abap_context_info=>get_system_date(  ) } 일자|.
    lv_mail_content = |<h1>안녕하세요,</h1>| &&
                      |<p>우에무라 만료일 관리 알림에 대한 메일 본문입니다.</p>| &&
                      |<p>아래 링크를 클릭하시면 현재 기준일로 검색된 만료일 관리 데이터를 확인하실 수 있습니다.</p>| &&
                      |<a href="https://my423359.s4hana.cloud.sap/ui#ShelfLife-manage?p_curr_date={ lv_curr_date_str }&viaEmail=true">Shelf-Life 만료일 관리 바로가기</a>|.
    " 수신자 읽기
    DATA lt_receivers TYPE STANDARD TABLE OF zi_emailreceiver01.
    SELECT *                                  "#EC CI_ALL_FIELDS_NEEDED
    FROM zi_emailreceiver01
    INTO TABLE @lt_receivers.                           "#EC CI_NOWHERE
    LOOP AT lt_receivers INTO DATA(ls_receiver).
      IF ls_receiver-useremail IS INITIAL.
        CONTINUE.
      ENDIF.
      DATA :lv_address TYPE cl_bcs_mail_message=>ty_address.
      lv_address = ls_receiver-useremail.
      TRY.
          DATA(lo_mail) = cl_bcs_mail_message=>create_instance( ).
          "lo_mail->set_sender( c_sender ).
          lo_mail->add_recipient( iv_address = lv_address ).
          lo_mail->set_subject( lv_mail_subject ).
          lo_mail->set_importance( cl_bcs_mail_message=>importance-low ).
          lo_mail->set_sensitivity( cl_bcs_mail_message=>sensitivity-confidential ).
          lo_mail->set_main( cl_bcs_mail_textpart=>create_instance(
              iv_content = lv_mail_content
              iv_content_type = 'text/html'
          ) ).
          DATA(lr_result) = lo_mail->send( ).
          DATA: ls_mail_status TYPE cl_bcs_mail_message=>tys_email_status,
                lt_statuses    TYPE cl_bcs_mail_message=>tyt_status.
          " 전송 후 상태 확인
          TRY.
              lr_result->get_email_status(
                  IMPORTING
                    es_mail_status = ls_mail_status
                    et_recipients_statuses = lt_statuses
              ).
            CATCH cx_bcs_mail INTO DATA(lcx_status_err).
              ls_mail_status-send_status = 'f'.
              ls_mail_status-status_message = lcx_status_err->get_text( ).
          ENDTRY.
          " 성공 로그 저장
          TRY.
              DATA(ls_success) = VALUE ztgsmm0130(
                identifier     = cl_system_uuid=>create_uuid_x16_static( )
                mail_subject   = lv_mail_subject
                mail_content   = lv_mail_content
                mail_receiver  = lv_address
                send_status    = ls_mail_status-send_status
                status_detail  = ls_mail_status-status_message
                jobdate        = cl_abap_context_info=>get_system_date( )
                jobtime        = cl_abap_context_info=>get_system_time( )
              ).
              INSERT ztgsmm0130 FROM @ls_success.
              COMMIT WORK.
            CATCH cx_uuid_error INTO DATA(exc_success).
              DATA(lv_check3) = 'X'.
          ENDTRY.
        CATCH cx_bcs_mail INTO DATA(lo_bcs_error).
          " 발송 실패시 로그
          TRY.
              DATA(ls_failed) = VALUE ztgsmm0130(
                identifier     = cl_system_uuid=>create_uuid_x16_static( )
                mail_subject   = lv_mail_subject
                mail_content   = lv_mail_content
                mail_receiver  = lv_address
                send_status    = 'f'
                status_detail  = lo_bcs_error->get_text( )
                jobdate        = cl_abap_context_info=>get_system_date( )
                jobtime        = cl_abap_context_info=>get_system_time( )
              ).
              INSERT ztgsmm0130 FROM @ls_failed.
              COMMIT WORK.
            CATCH cx_uuid_error INTO DATA(exc_fail).
              DATA(lv_check4) = 'X'.
          ENDTRY.
      ENDTRY.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
#########
###########################
CLASS zcl_ztgsmm0110_data_mng DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC .
  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun .
  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.


CLASS ZCL_ZTGSMM0110_DATA_MNG IMPLEMENTATION.

  METHOD if_oo_adt_classrun~main.
   DELETE FROM ztgsmm0110 WHERE created_at <> ''.
  ENDMETHOD.
ENDCLASS.

