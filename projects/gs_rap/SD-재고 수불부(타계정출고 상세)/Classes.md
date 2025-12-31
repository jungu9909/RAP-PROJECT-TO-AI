
################################################################################
CLASS zbp_i_externalaccounttransfero DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF zi_externalaccounttransferout.
protected section.
private section.
ENDCLASS.


CLASS ZBP_I_EXTERNALACCOUNTTRANSFERO IMPLEMENTATION.
ENDCLASS.
########################################
CLASS lhc_extacctmaster DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR extacctmaster RESULT result.
    METHODS beforesave FOR VALIDATE ON SAVE
      IMPORTING keys FOR extacctmaster~beforesave.
    METHODS get_instance_features FOR INSTANCE FEATURES
      IMPORTING keys REQUEST requested_authorizations FOR extacctmaster RESULT result.
ENDCLASS.
CLASS lhc_extacctmaster IMPLEMENTATION.
  METHOD get_instance_authorizations.
  ENDMETHOD.
  METHOD get_instance_features.
*   결과 행
    DATA result_line LIKE LINE OF result.
*   활성 인스턴스를 조회할 키 테이블 (활성 인스턴스 : 저장된 데이터)
    DATA keys_of_active_instances TYPE TABLE FOR INSTANCE FEATURES KEY zi_externalaccounttransferout.
*   입력 파라미터
    LOOP AT keys INTO DATA(key).
      CLEAR keys_of_active_instances.
      APPEND INITIAL LINE TO  keys_of_active_instances.
*     %tky(technical key) 복사
      keys_of_active_instances[ 1 ]-%tky = key-%tky.
*     드래프트가 아닌 (저장된 값)으로 설정
      keys_of_active_instances[ 1 ]-%is_draft = if_abap_behv=>mk-off.
      result_line-%tky = key-%tky.
*     저장된 값을 조회
      READ ENTITIES OF zi_externalaccounttransferout IN LOCAL MODE
            ENTITY extacctmaster
*              ALL FIELDS
              FIELDS ( goodsmovementtype )
              WITH CORRESPONDING #( keys_of_active_instances )
            RESULT DATA(active_entity).
*     활성 인스턴스가 존재하면 readonly로 바꿈
      IF active_entity IS NOT INITIAL.
        result_line-%features-%field-goodsmovementtype =  if_abap_behv=>fc-f-read_only .
      ELSE.
        result_line-%features-%field-goodsmovementtype = if_abap_behv=>fc-f-unrestricted.
      ENDIF.
      APPEND result_line TO result.
    ENDLOOP.
  ENDMETHOD.
  METHOD beforesave.
*   메세지 처음에 전부 정리
    APPEND VALUE #(
                      %create = if_abap_behv=>mk-on
                      %element-goodsmovementtype = if_abap_behv=>mk-on
                      %is_draft = if_abap_behv=>mk-on
                      id = keys[ 1 ]-id
                      %state_area = if_abap_behv=>state_area_all
                    ) TO reported-extacctmaster.
    DATA : lv_error TYPE abap_boolean.
    READ ENTITIES OF zi_externalaccounttransferout IN LOCAL MODE
    ENTITY extacctmaster
    ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_extacctmaster)
    FAILED DATA(lt_failed)
    REPORTED DATA(lt_reported).
*   유효성 체크
    SELECT goodsmovementtype
      FROM @lt_extacctmaster AS lt_chek
    INTO TABLE @DATA(lt_checktype).
    DATA: lr_matcher TYPE REF TO cl_abap_matcher,
          lv_success.
    DATA(lv_pattern) = '[0-9]+'.
    LOOP AT lt_checktype INTO DATA(ls_checktype).
      lr_matcher = cl_abap_matcher=>create_pcre(
                       pattern = lv_pattern
                       text    = ls_checktype-goodsmovementtype
                    ).
      lv_success = lr_matcher->match( ).
      IF  lv_success NE 'X'.
        lv_error = abap_true.
        APPEND VALUE #( %is_draft = if_abap_behv=>mk-on
                        %create = if_abap_behv=>mk-on
                        id = keys[ 1 ]-id
                        %element-goodsmovementtype = if_abap_behv=>mk-on
                        %state_area = '01'
                        %msg = new_message(
                            id = 'ZMCGSCO0010'
                            number = '005'
                            severity = if_abap_behv_message=>severity-error
                      ) ) TO reported-extacctmaster.
      ENDIF.
    ENDLOOP.
*   이동유형 중복값 체크
    SELECT goodsmovementtype
    FROM ztgsco0040
    WHERE goodsmovementtype IN ( SELECT goodsmovementtype
                                    FROM @lt_extacctmaster AS lt_checkdata )
      AND delete_flag = ''
     INTO TABLE @DATA(lt_check).
    IF sy-subrc = 0.
      lv_error = abap_true.
      LOOP AT lt_check INTO DATA(ls_check).
        APPEND VALUE #( %create = if_abap_behv=>mk-on
                        %element-goodsmovementtype = if_abap_behv=>mk-on
                        %is_draft = if_abap_behv=>mk-on
                        id = keys[ 1 ]-id
                        %state_area = '01'
                        %msg = new_message(
                            id = 'ZMCGSCO0010'
                            number = '004'
                            v1 = ls_check-goodsmovementtype
                            severity = if_abap_behv_message=>severity-error )
                      ) TO reported-extacctmaster.
      ENDLOOP.
    ENDIF.
    "오류 발생
    IF lv_error = abap_true.
      LOOP AT keys INTO DATA(ls_key).
        APPEND VALUE #( %create = if_abap_behv=>mk-on
                        %fail-cause = if_abap_behv=>cause-conflict
                        id = ls_key-id
                      )  TO failed-extacctmaster.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
ENDCLASS.
CLASS lsc_zi_externalaccounttransfer DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.
ENDCLASS.
CLASS lsc_zi_externalaccounttransfer IMPLEMENTATION.
  METHOD save_modified.
    DATA : ls_ztgsco0040  TYPE ztgsco0040,
           ls_ztgsco0040h TYPE ztgsco0040h.
**********************************************************************
* Create
**********************************************************************
    IF create-extacctmaster IS NOT INITIAL.
      LOOP AT create-extacctmaster REFERENCE INTO DATA(lr_c_extacctmaster).
        ls_ztgsco0040 = VALUE #(  id = lr_c_extacctmaster->id
                                  goodsmovementtype = lr_c_extacctmaster->goodsmovementtype
                                  externalaccountname = lr_c_extacctmaster->externalaccountname
                                  delete_flag = lr_c_extacctmaster->deleteflag
                                  created_by = lr_c_extacctmaster->createdby
                                  created_at = lr_c_extacctmaster->createdat
                                  last_changed_by = lr_c_extacctmaster->lastchangedby
                                  last_changed_at = lr_c_extacctmaster->lastchangedat
                                ).
        INSERT INTO ztgsco0040 VALUES @ls_ztgsco0040.
        IF sy-subrc = 0.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0040h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_c_extacctmaster->id
                                          action = 'C'
                                          goodsmovementtype = lr_c_extacctmaster->goodsmovementtype
                                          externalaccountname = lr_c_extacctmaster->externalaccountname
                                          delete_flag = lr_c_extacctmaster->deleteflag
                                          created_by = lr_c_extacctmaster->createdby
                                          created_at = lr_c_extacctmaster->createdat
                                          last_changed_by = lr_c_extacctmaster->lastchangedby
                                          last_changed_at = lr_c_extacctmaster->lastchangedat
                                        ).
              INSERT INTO ztgsco0040h VALUES @ls_ztgsco0040h.
            CATCH cx_uuid_error INTO DATA(exc_c).
              DATA(excc) = exc_c.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
**********************************************************************
* Delete
**********************************************************************
    IF delete-extacctmaster IS NOT INITIAL.
      SELECT *
        FROM ztgsco0040
        WHERE id IN ( SELECT id FROM @delete-extacctmaster AS zextacctmaster )
        INTO TABLE @DATA(lr_r_extacctmaster).
      LOOP AT delete-extacctmaster REFERENCE INTO DATA(lr_d_extacctmaster).
        UPDATE ztgsco0040 SET delete_flag = 'X' WHERE id = @lr_d_extacctmaster->id.
        READ TABLE lr_r_extacctmaster WITH KEY id = lr_d_extacctmaster->id INTO DATA(lr_r_data).
        IF sy-subrc = 0.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0040h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_r_data-id
                                          action = 'D'
                                          goodsmovementtype = lr_r_data-goodsmovementtype
                                          externalaccountname = lr_r_data-externalaccountname
                                          delete_flag = lr_r_data-delete_flag
                                          created_by = lr_r_data-created_by
                                          created_at = lr_r_data-created_at
                                          last_changed_by = lr_r_data-last_changed_by
                                          last_changed_at = lr_r_data-last_changed_at
                                        ).
              INSERT INTO ztgsco0040h VALUES @ls_ztgsco0040h.
            CATCH cx_uuid_error INTO DATA(exc_d).
              DATA(excd) = exc_d.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
**********************************************************************
* Update
**********************************************************************
    IF update-extacctmaster IS NOT INITIAL.
      DATA : updateflag TYPE abap_boolean.
      CLEAR updateflag.
      LOOP AT update-extacctmaster REFERENCE INTO DATA(lr_u_extacctmaster).
        "이동유형명
        IF lr_u_extacctmaster->%control-externalaccountname = if_abap_behv=>mk-on.
          updateflag = 'X'.
          UPDATE ztgsco0040 SET externalaccountname = @lr_u_extacctmaster->externalaccountname WHERE id = @lr_u_extacctmaster->id.
        ENDIF.
        IF sy-subrc = 0 AND updateflag = 'X'.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0040h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_u_extacctmaster->id
                                          action = 'U'
                                          goodsmovementtype = lr_u_extacctmaster->goodsmovementtype
                                          externalaccountname = lr_u_extacctmaster->externalaccountname
                                          delete_flag = lr_u_extacctmaster->deleteflag
                                          created_by = lr_u_extacctmaster->createdby
                                          created_at = lr_u_extacctmaster->createdat
                                          last_changed_by = lr_u_extacctmaster->lastchangedby
                                          last_changed_at = lr_u_extacctmaster->lastchangedat
                                        ).
              INSERT INTO ztgsco0040h VALUES @ls_ztgsco0040h.
            CATCH cx_uuid_error INTO DATA(exc_u).
              DATA(excu) = exc_u.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
  METHOD cleanup_finalize.
  ENDMETHOD.
ENDCLASS.

################################################################################
CLASS zbp_i_glmtvaluationclass_maste DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF zi_glmtvaluationclass_master.
protected section.
private section.
ENDCLASS.


CLASS ZBP_I_GLMTVALUATIONCLASS_MASTE IMPLEMENTATION.
ENDCLASS.
########################################
CLASS lhc_glmaster DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR glvcmaster RESULT result.
    METHODS beforesave FOR VALIDATE ON SAVE
      IMPORTING keys FOR glvcmaster~beforesave.
    METHODS get_instance_features FOR INSTANCE FEATURES
      IMPORTING keys REQUEST requested_authorizations FOR glvcmaster RESULT result.
ENDCLASS.
CLASS lhc_glmaster IMPLEMENTATION.
  METHOD get_instance_authorizations.
  ENDMETHOD.
  METHOD get_instance_features.
*   결과 행
    DATA result_line LIKE LINE OF result.
*   활성 인스턴스를 조회할 키 테이블 (활성 인스턴스 : 저장된 데이터)
    DATA keys_of_active_instances TYPE TABLE FOR INSTANCE FEATURES KEY zi_glmtvaluationclass_master.
*   입력 파라미터
    LOOP AT keys INTO DATA(key).
      CLEAR keys_of_active_instances.
      APPEND INITIAL LINE TO  keys_of_active_instances.
*     %tky(technical key) 복사
      keys_of_active_instances[ 1 ]-%tky = key-%tky.
*     드래프트가 아닌 (저장된 값)으로 설정
      keys_of_active_instances[ 1 ]-%is_draft = if_abap_behv=>mk-off.
      result_line-%tky = key-%tky.
*     저장된 값을 조회
      READ ENTITIES OF zi_glmtvaluationclass_master IN LOCAL MODE
            ENTITY glvcmaster
*              ALL FIELDS
              FIELDS ( matvaluationclass )
              WITH CORRESPONDING #( keys_of_active_instances )
            RESULT DATA(active_entity).
*     활성 인스턴스가 존재하면 readonly로 바꿈
      IF active_entity IS NOT INITIAL.
        result_line-%features-%field-matvaluationclass =  if_abap_behv=>fc-f-read_only .
      ELSE.
        result_line-%features-%field-matvaluationclass = if_abap_behv=>fc-f-unrestricted.
      ENDIF.
      APPEND result_line TO result.
    ENDLOOP.
  ENDMETHOD.
  METHOD beforesave.
*   메세지 처음에 전부 정리
    APPEND VALUE #(
                      %create = if_abap_behv=>mk-on
                      %element-matvaluationclass = if_abap_behv=>mk-on
                      %is_draft = if_abap_behv=>mk-on
                      id = keys[ 1 ]-id
                      %state_area = if_abap_behv=>state_area_all
                    ) TO reported-glvcmaster.
    DATA : lv_error TYPE abap_boolean.
    READ ENTITIES OF zi_glmtvaluationclass_master IN LOCAL MODE
    ENTITY glvcmaster
    ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_glvcmaster)
    FAILED DATA(lt_failed)
    REPORTED DATA(lt_reported).
*   유효성 체크
    SELECT glaccount, matvaluationclass
      FROM @lt_glvcmaster AS lt_chek
    INTO TABLE @DATA(lt_checktype).
    DATA:
      lr_matcher TYPE REF TO cl_abap_matcher,
      lv_success.
    DATA(lv_pattern) = '[0-9]+'.
    LOOP AT lt_checktype INTO DATA(ls_checktype).

      lr_matcher = cl_abap_matcher=>create_pcre(
                           pattern = lv_pattern
                           text    = ls_checktype-glaccount
                            ).
      lv_success = lr_matcher->match( ).
      IF  lv_success NE 'X'.
        lv_error = abap_true.
        APPEND VALUE #( %is_draft = if_abap_behv=>mk-on
                        %create = if_abap_behv=>mk-on
                        id = keys[ 1 ]-id
                        %element-glaccount = if_abap_behv=>mk-on
                        %state_area = '01'
                        %msg = new_message(
                            id = 'ZMCGSCO0010'
                            number = '005'
                            severity = if_abap_behv_message=>severity-error
                      ) ) TO reported-glvcmaster.
      ENDIF.
*
*      CLEAR lv_success.
*
*      lr_matcher = cl_abap_matcher=>create_pcre(
*                           pattern = lv_pattern
*                           text    = ls_checktype-matvaluationclass
*                            ).
*      lv_success = lr_matcher->match( ).
*
*      IF lv_success NE 'X'.
*        lv_error = abap_true.
*        APPEND VALUE #( %create = if_abap_behv=>mk-on
*                        %is_draft = if_abap_behv=>mk-on
*                        %element-matvaluationclass = if_abap_behv=>mk-on
*                        id = keys[ 1 ]-id
*                        %state_area = '01'
*                        %msg = new_message(
*                            id = 'ZMCGSCO0010'
*                            number = '005'
*                            severity = if_abap_behv_message=>severity-error )
*                      ) TO reported-glvcmaster.
*
*      ENDIF.
    ENDLOOP.
*   평가클래스 중복값 체크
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
                            id = 'ZMCGSCO0010'
                            number = '001'
                            v1 = ls_check-matvaluationclass
                            severity = if_abap_behv_message=>severity-error )
                      ) TO reported-glvcmaster.
      ENDLOOP.
    ENDIF.
    "오류 발생
    IF lv_error = abap_true.
      LOOP AT keys INTO DATA(ls_key).
        APPEND VALUE #( %create = if_abap_behv=>mk-on
                        %fail-cause = if_abap_behv=>cause-conflict
                        id = ls_key-id
                      )  TO failed-glvcmaster.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
ENDCLASS.
CLASS lsc_zi_glmtvaluationclass_mast DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.
ENDCLASS.
CLASS lsc_zi_glmtvaluationclass_mast IMPLEMENTATION.
  METHOD save_modified.
    DATA : ls_ztgsco0010  TYPE ztgsco0010,
           ls_ztgsco0010h TYPE ztgsco0010h.
**********************************************************************
* Create
**********************************************************************
    IF create-glvcmaster IS NOT INITIAL.
      LOOP AT create-glvcmaster REFERENCE INTO DATA(lr_c_glvcmaster).
        ls_ztgsco0010 = VALUE #(  id = lr_c_glvcmaster->id
                                  matvaluationclass = lr_c_glvcmaster->matvaluationclass
                                  matlvaluationclasstext = lr_c_glvcmaster->matlvaluationclasstext
                                  glaccount = lr_c_glvcmaster->glaccount
                                  glaccountname = lr_c_glvcmaster->glaccountname
                                  delete_flag = lr_c_glvcmaster->deleteflag
                                  created_by = lr_c_glvcmaster->createdby
                                  created_at = lr_c_glvcmaster->createdat
                                  last_changed_by = lr_c_glvcmaster->lastchangedby
                                  last_changed_at = lr_c_glvcmaster->lastchangedat
                                ).
        INSERT INTO ztgsco0010 VALUES @ls_ztgsco0010.
        IF sy-subrc = 0.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0010h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_c_glvcmaster->id
                                          action = 'C'
                                          matvaluationclass = lr_c_glvcmaster->matvaluationclass
                                          matlvaluationclasstext = lr_c_glvcmaster->matlvaluationclasstext
                                          glaccount = lr_c_glvcmaster->glaccount
                                          glaccountname = lr_c_glvcmaster->glaccountname
                                          delete_flag = lr_c_glvcmaster->deleteflag
                                          created_by = lr_c_glvcmaster->createdby
                                          created_at = lr_c_glvcmaster->createdat
                                          last_changed_by = lr_c_glvcmaster->lastchangedby
                                          last_changed_at = lr_c_glvcmaster->lastchangedat
                                        ).
              INSERT INTO ztgsco0010h VALUES @ls_ztgsco0010h.
            CATCH cx_uuid_error INTO DATA(exc_c).
              DATA(excc) = exc_c.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
**********************************************************************
* Delete
**********************************************************************
    IF delete-glvcmaster IS NOT INITIAL.
      SELECT *
        FROM ztgsco0010
        WHERE id IN ( SELECT id FROM @delete-glvcmaster AS zglvcmaster )
        INTO TABLE @DATA(lr_r_glvcmaster).
      LOOP AT delete-glvcmaster REFERENCE INTO DATA(lr_d_glvcmaster).
        UPDATE ztgsco0010 SET delete_flag = 'X' WHERE id = @lr_d_glvcmaster->id.
        READ TABLE lr_r_glvcmaster WITH KEY id = lr_d_glvcmaster->id INTO DATA(lr_r_data).
        IF sy-subrc = 0.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0010h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_r_data-id
                                          action = 'D'
                                          matvaluationclass = lr_r_data-matvaluationclass
                                          matlvaluationclasstext = lr_r_data-matlvaluationclasstext
                                          glaccount = lr_r_data-glaccount
                                          glaccountname = lr_r_data-glaccountname
                                          delete_flag = lr_r_data-delete_flag
                                          created_by = lr_r_data-created_by
                                          created_at = lr_r_data-created_at
                                          last_changed_by = lr_r_data-last_changed_by
                                          last_changed_at = lr_r_data-last_changed_at
                                        ).
              INSERT INTO ztgsco0010h VALUES @ls_ztgsco0010h.
            CATCH cx_uuid_error INTO DATA(exc_d).
              DATA(excd) = exc_d.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
**********************************************************************
* Update
**********************************************************************
    IF update-glvcmaster IS NOT INITIAL.
      DATA : updateflag TYPE abap_boolean.
      CLEAR updateflag.
      LOOP AT update-glvcmaster REFERENCE INTO DATA(lr_u_glvcmaster).
        "평가클래스명
        IF lr_u_glvcmaster->%control-matlvaluationclasstext = if_abap_behv=>mk-on.
          updateflag = 'X'.
          UPDATE ztgsco0010 SET matlvaluationclasstext = @lr_u_glvcmaster->matlvaluationclasstext WHERE id = @lr_u_glvcmaster->id.
        ENDIF.
        "GL계정
        IF lr_u_glvcmaster->%control-glaccount = if_abap_behv=>mk-on.
          updateflag = 'X'.
          UPDATE ztgsco0010 SET glaccount = @lr_u_glvcmaster->glaccount WHERE id = @lr_u_glvcmaster->id.
        ENDIF.
        "GL계정명
        IF lr_u_glvcmaster->%control-glaccountname = if_abap_behv=>mk-on.
          updateflag = 'X'.
          UPDATE ztgsco0010 SET glaccountname = @lr_u_glvcmaster->glaccountname WHERE id = @lr_u_glvcmaster->id.
        ENDIF.
        IF sy-subrc = 0 AND updateflag = 'X'.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0010h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_u_glvcmaster->id
                                          action = 'U'
                                          matvaluationclass = lr_u_glvcmaster->matvaluationclass
                                          matlvaluationclasstext = lr_u_glvcmaster->matlvaluationclasstext
                                          glaccount = lr_u_glvcmaster->glaccount
                                          glaccountname = lr_u_glvcmaster->glaccountname
                                          delete_flag = lr_u_glvcmaster->deleteflag
                                          created_by = lr_u_glvcmaster->createdby
                                          created_at = lr_u_glvcmaster->createdat
                                          last_changed_by = lr_u_glvcmaster->lastchangedby
                                          last_changed_at = lr_u_glvcmaster->lastchangedat
                                        ).
              INSERT INTO ztgsco0010h VALUES @ls_ztgsco0010h.
            CATCH cx_uuid_error INTO DATA(exc_u).
              DATA(excu) = exc_u.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
  METHOD cleanup_finalize.
  ENDMETHOD.
ENDCLASS.
################################################################################
CLASS zbp_i_movementtype_master DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF zi_movementtype_master.
protected section.
private section.
ENDCLASS.


CLASS ZBP_I_MOVEMENTTYPE_MASTER IMPLEMENTATION.
ENDCLASS.
########################################
CLASS lhc_mtmaster DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR mtmaster RESULT result.
    METHODS beforesave FOR VALIDATE ON SAVE
      IMPORTING keys FOR mtmaster~beforesave.
    METHODS get_instance_features FOR INSTANCE FEATURES
      IMPORTING keys REQUEST requested_authorizations FOR mtmaster RESULT result.
ENDCLASS.
CLASS lhc_mtmaster IMPLEMENTATION.
  METHOD get_instance_authorizations.
  ENDMETHOD.
  METHOD get_instance_features.
*   결과 행
    DATA result_line LIKE LINE OF result.
*   활성 인스턴스를 조회할 키 테이블 (활성 인스턴스 : 저장된 데이터)
    DATA keys_of_active_instances TYPE TABLE FOR INSTANCE FEATURES KEY zi_movementtype_master.
*   입력 파라미터
    LOOP AT keys INTO DATA(key).
      CLEAR keys_of_active_instances.
      APPEND INITIAL LINE TO  keys_of_active_instances.
*     %tky(technical key) 복사
      keys_of_active_instances[ 1 ]-%tky = key-%tky.
*     드래프트가 아닌 (저장된 값)으로 설정
      keys_of_active_instances[ 1 ]-%is_draft = if_abap_behv=>mk-off.
      result_line-%tky = key-%tky.
*     저장된 값을 조회
      READ ENTITIES OF zi_movementtype_master IN LOCAL MODE
            ENTITY mtmaster
*              ALL FIELDS
              FIELDS ( movementtype )
              WITH CORRESPONDING #( keys_of_active_instances )
            RESULT DATA(active_entity).
*     활성 인스턴스가 존재하면 readonly로 바꿈
      IF active_entity IS NOT INITIAL.
        result_line-%features-%field-movementtype =  if_abap_behv=>fc-f-read_only .
      ELSE.
        result_line-%features-%field-movementtype = if_abap_behv=>fc-f-unrestricted.
      ENDIF.
      APPEND result_line TO result.
    ENDLOOP.
  ENDMETHOD.
  METHOD beforesave.
*   메세지 처음에 전부 정리
    APPEND VALUE #(
                      %create = if_abap_behv=>mk-on
                      %element-movementtype = if_abap_behv=>mk-on
                      %is_draft = if_abap_behv=>mk-on
                      id = keys[ 1 ]-id
                      %state_area = if_abap_behv=>state_area_all
                    ) TO reported-mtmaster.
    DATA : lv_error TYPE abap_boolean.
    READ ENTITIES OF zi_movementtype_master IN LOCAL MODE
    ENTITY mtmaster
    ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_mtmaster)
    FAILED DATA(lt_failed)
    REPORTED DATA(lt_reported).
*   유효성 체크
    SELECT movementtype
      FROM @lt_mtmaster AS lt_chek
    INTO TABLE @DATA(lt_checktype).
    DATA: lr_matcher TYPE REF TO cl_abap_matcher,
          lv_success.

    DATA(lv_pattern) = '[0-9]+'.
    LOOP AT lt_checktype INTO DATA(ls_checktype).
      lr_matcher = cl_abap_matcher=>create_pcre(
                       pattern = lv_pattern
                       text    = ls_checktype-movementtype
                    ).
      lv_success = lr_matcher->match( ).
      IF  lv_success NE 'X'.
        lv_error = abap_true.
        APPEND VALUE #( %is_draft = if_abap_behv=>mk-on
                        %create = if_abap_behv=>mk-on
                        id = keys[ 1 ]-id
                        %element-movementtype = if_abap_behv=>mk-on
                        %state_area = '01'
                        %msg = new_message(
                            id = 'ZMCGSCO0010'
                            number = '005'
                            severity = if_abap_behv_message=>severity-error
                      ) ) TO reported-mtmaster.
      ENDIF.
    ENDLOOP.
*   입출고타입 중복값 체크
    SELECT movementtype
    FROM ztgsco0020
    WHERE movementtype IN ( SELECT movementtype
                              FROM @lt_mtmaster AS lv_checkdata )
      AND delete_flag = ''
     INTO TABLE @DATA(lt_check).
    IF sy-subrc = 0.
      lv_error = abap_true.
      LOOP AT lt_check INTO DATA(ls_check).
        APPEND VALUE #( %create = if_abap_behv=>mk-on
                        %element-movementtype = if_abap_behv=>mk-on
                        %is_draft = if_abap_behv=>mk-on
                        id = keys[ 1 ]-id
                        %state_area = '01'
                        %msg = new_message(
                            id = 'ZMCGSCO0010'
                            number = '002'
                            v1 = ls_check-movementtype
                            severity = if_abap_behv_message=>severity-error )
                      ) TO reported-mtmaster.
      ENDLOOP.
    ENDIF.
    "오류 발생
    IF lv_error = abap_true.
      LOOP AT keys INTO DATA(ls_key).
        APPEND VALUE #(  %create = if_abap_behv=>mk-on
                    %fail-cause = if_abap_behv=>cause-conflict
                    id = ls_key-id
                    )  TO failed-mtmaster.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
ENDCLASS.
CLASS lsc_zi_movementtype_master DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.
ENDCLASS.
CLASS lsc_zi_movementtype_master IMPLEMENTATION.
  METHOD save_modified.
    DATA : ls_ztgsco0020  TYPE ztgsco0020,
           ls_ztgsco0020h TYPE ztgsco0020h.
**********************************************************************
* Create
**********************************************************************
    IF create-mtmaster IS NOT INITIAL.
      LOOP AT create-mtmaster REFERENCE INTO DATA(lr_c_mtmaster).
        ls_ztgsco0020 = VALUE #(  id = lr_c_mtmaster->id
                                  movementtype = lr_c_mtmaster->movementtype
                                  movementtypename = lr_c_mtmaster->movementtypename
                                  delete_flag = lr_c_mtmaster->deleteflag
                                  created_by = lr_c_mtmaster->createdby
                                  created_at = lr_c_mtmaster->createdat
                                  last_changed_by = lr_c_mtmaster->lastchangedby
                                  last_changed_at = lr_c_mtmaster->lastchangedat
                                ).
        INSERT INTO ztgsco0020 VALUES @ls_ztgsco0020.
        IF sy-subrc = 0.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0020h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_c_mtmaster->id
                                          action = 'C'
                                          movementtype = lr_c_mtmaster->movementtype
                                          movementtypename = lr_c_mtmaster->movementtypename
                                          delete_flag = lr_c_mtmaster->deleteflag
                                          created_by = lr_c_mtmaster->createdby
                                          created_at = lr_c_mtmaster->createdat
                                          last_changed_by = lr_c_mtmaster->lastchangedby
                                          last_changed_at = lr_c_mtmaster->lastchangedat
                                        ).
              INSERT INTO ztgsco0020h VALUES @ls_ztgsco0020h.
            CATCH cx_uuid_error INTO DATA(exc_c).
              DATA(excc) = exc_c.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
**********************************************************************
* Delete
**********************************************************************
    IF delete-mtmaster IS NOT INITIAL.
      SELECT *
        FROM ztgsco0020
        WHERE id IN ( SELECT id FROM @delete-mtmaster AS zmtmaster )
        INTO TABLE @DATA(lr_r_mtmaster).
      LOOP AT delete-mtmaster REFERENCE INTO DATA(lr_d_mtmaster).
        UPDATE ztgsco0020 SET delete_flag = 'X' WHERE id = @lr_d_mtmaster->id.
        READ TABLE lr_r_mtmaster WITH KEY id = lr_d_mtmaster->id INTO DATA(lr_r_data).
        IF sy-subrc = 0.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0020h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_r_data-id
                                          action = 'D'
                                          movementtype = lr_r_data-movementtype
                                          movementtypename = lr_r_data-movementtypename
                                          delete_flag = lr_r_data-delete_flag
                                          created_by = lr_r_data-created_by
                                          created_at = lr_r_data-created_at
                                          last_changed_by = lr_r_data-last_changed_by
                                          last_changed_at = lr_r_data-last_changed_at
                                        ).
              INSERT INTO ztgsco0020h VALUES @ls_ztgsco0020h.
            CATCH cx_uuid_error INTO DATA(exc_d).
              DATA(excd) = exc_d.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
**********************************************************************
* Update
**********************************************************************
    IF update-mtmaster IS NOT INITIAL.
      DATA : updateflag TYPE abap_boolean.
      CLEAR updateflag.
      LOOP AT update-mtmaster REFERENCE INTO DATA(lr_u_mtmaster).
        "입출고타입명
        IF lr_u_mtmaster->%control-movementtypename = if_abap_behv=>mk-on.
          updateflag = 'X'.
          UPDATE ztgsco0020 SET movementtypename = @lr_u_mtmaster->movementtypename WHERE id = @lr_u_mtmaster->id.
        ENDIF.
        IF sy-subrc = 0 AND updateflag = 'X'.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0020h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_u_mtmaster->id
                                          action = 'U'
                                          movementtype = lr_u_mtmaster->movementtype
                                          movementtypename = lr_u_mtmaster->movementtypename
                                          delete_flag = lr_u_mtmaster->deleteflag
                                          created_by = lr_u_mtmaster->createdby
                                          created_at = lr_u_mtmaster->createdat
                                          last_changed_by = lr_u_mtmaster->lastchangedby
                                          last_changed_at = lr_u_mtmaster->lastchangedat
                                        ).
              INSERT INTO ztgsco0020h VALUES @ls_ztgsco0020h.
            CATCH cx_uuid_error INTO DATA(exc_u).
              DATA(excu) = exc_u.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
  METHOD cleanup_finalize.
  ENDMETHOD.
ENDCLASS.

################################################################################
CLASS zbp_i_mtledgercategory_master DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF zi_mtledgercategory_master.
protected section.
private section.
ENDCLASS.


CLASS ZBP_I_MTLEDGERCATEGORY_MASTER IMPLEMENTATION.
ENDCLASS.
##########################################
CLASS lhc_mtlcmaster DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_authorizations FOR INSTANCE AUTHORIZATION
      IMPORTING keys REQUEST requested_authorizations FOR mtlcmaster RESULT result.
    METHODS beforesave FOR VALIDATE ON SAVE
      IMPORTING keys FOR mtlcmaster~beforesave.
ENDCLASS.
CLASS lhc_mtlcmaster IMPLEMENTATION.
  METHOD get_instance_authorizations.
  ENDMETHOD.
  METHOD beforesave.
    READ ENTITIES OF zi_mtledgercategory_master IN LOCAL MODE
    ENTITY mtlcmaster
    ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_mtlcmaster)
    FAILED DATA(lt_failed)
    REPORTED DATA(lt_reported).
*   자재원장타입 중복값 체크
    SELECT materialledgercategory
    FROM ztgsco0030
    WHERE materialledgercategory IN ( SELECT materialledgercategory
                                    FROM @lt_mtlcmaster AS lt_checkdata )
      AND delete_flag = ''
     INTO TABLE @DATA(lt_check).

    IF sy-subrc = 0.
      LOOP AT keys INTO DATA(ls_key).
        APPEND VALUE #( %create = if_abap_behv=>mk-on
                        %fail-cause = if_abap_behv=>cause-conflict
                        id = ls_key-id
                      )  TO failed-mtlcmaster.
      ENDLOOP.
      LOOP AT lt_check INTO DATA(ls_check).
        APPEND VALUE #( %create = if_abap_behv=>mk-on
                        %msg = new_message(
                            id = 'ZMCGSCO0010'
                            number = '003'
                            v1 = ls_check-materialledgercategory
                            severity = if_abap_behv_message=>severity-error )
                      ) TO reported-mtlcmaster.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
ENDCLASS.
CLASS lsc_zi_mtledgercategory_master DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.
ENDCLASS.
CLASS lsc_zi_mtledgercategory_master IMPLEMENTATION.
  METHOD save_modified.
    DATA : ls_ztgsco0030  TYPE ztgsco0030,
           ls_ztgsco0030h TYPE ztgsco0030h.
**********************************************************************
* Create
**********************************************************************
    IF create-mtlcmaster IS NOT INITIAL.
      LOOP AT create-mtlcmaster REFERENCE INTO DATA(lr_c_mtlcmaster).
        ls_ztgsco0030 = VALUE #(  id = lr_c_mtlcmaster->id
                                  movementtype = lr_c_mtlcmaster->movementtype
                                  movementtypename = lr_c_mtlcmaster->movementtypename
                                  materialledgercategory = lr_c_mtlcmaster->materialledgercategory
                                  materialledgercategorytext = lr_c_mtlcmaster->materialledgercategorytext
                                  check_detailed = lr_c_mtlcmaster->CheckDetailed
                                  delete_flag = lr_c_mtlcmaster->deleteflag
                                  created_by = lr_c_mtlcmaster->createdby
                                  created_at = lr_c_mtlcmaster->createdat
                                  last_changed_by = lr_c_mtlcmaster->lastchangedby
                                  last_changed_at = lr_c_mtlcmaster->lastchangedat
                                ).
        INSERT INTO ztgsco0030 VALUES @ls_ztgsco0030.
        IF sy-subrc = 0.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0030h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_c_mtlcmaster->id
                                          action = 'C'
                                          movementtype = lr_c_mtlcmaster->movementtype
                                          movementtypename = lr_c_mtlcmaster->movementtypename
                                          materialledgercategory = lr_c_mtlcmaster->materialledgercategory
                                          materialledgercategorytext = lr_c_mtlcmaster->materialledgercategorytext
                                          check_detailed = lr_c_mtlcmaster->CheckDetailed
                                          delete_flag = lr_c_mtlcmaster->deleteflag
                                          created_by = lr_c_mtlcmaster->createdby
                                          created_at = lr_c_mtlcmaster->createdat
                                          last_changed_by = lr_c_mtlcmaster->lastchangedby
                                          last_changed_at = lr_c_mtlcmaster->lastchangedat
                                        ).
              INSERT INTO ztgsco0030h VALUES @ls_ztgsco0030h.
            CATCH cx_uuid_error INTO DATA(exc_c).
              DATA(excc) = exc_c.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
**********************************************************************
* Delete
**********************************************************************
    IF delete-mtlcmaster IS NOT INITIAL.
      SELECT *
        FROM ztgsco0030
        WHERE id IN ( SELECT id FROM @delete-mtlcmaster AS zmtlcmaster )
        INTO TABLE @DATA(lr_r_mtlcmaster).
      LOOP AT delete-mtlcmaster REFERENCE INTO DATA(lr_d_mtlcmaster).
        UPDATE ztgsco0030 SET delete_flag = 'X' WHERE id = @lr_d_mtlcmaster->id.
        READ TABLE lr_r_mtlcmaster WITH KEY id = lr_d_mtlcmaster->id INTO DATA(lr_r_data).
        IF sy-subrc = 0.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0030h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_r_data-id
                                          action = 'D'
                                          movementtype = lr_r_data-movementtype
                                          movementtypename = lr_r_data-movementtypename
                                          materialledgercategory = lr_r_data-materialledgercategory
                                          materialledgercategorytext = lr_r_data-materialledgercategorytext
                                          check_detailed = lr_r_data-check_detailed
                                          delete_flag = lr_r_data-delete_flag
                                          created_by = lr_r_data-created_by
                                          created_at = lr_r_data-created_at
                                          last_changed_by = lr_r_data-last_changed_by
                                          last_changed_at = lr_r_data-last_changed_at
                                        ).
              INSERT INTO ztgsco0030h VALUES @ls_ztgsco0030h.
            CATCH cx_uuid_error INTO DATA(exc_d).
              DATA(excd) = exc_d.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
**********************************************************************
* Update
**********************************************************************
    IF update-mtlcmaster IS NOT INITIAL.
      DATA : updateflag TYPE abap_boolean.
      CLEAR updateflag.
      LOOP AT update-mtlcmaster REFERENCE INTO DATA(lr_u_mtlcmaster).
        "입출고타입
        IF lr_u_mtlcmaster->%control-Movementtype = if_abap_behv=>mk-on.
          updateflag = 'X'.
          UPDATE ztgsco0030 SET Movementtype = @lr_u_mtlcmaster->Movementtype WHERE id = @lr_u_mtlcmaster->id.
        ENDIF.
        "입출고타입명
        IF lr_u_mtlcmaster->%control-Movementtypename = if_abap_behv=>mk-on.
          updateflag = 'X'.
          UPDATE ztgsco0030 SET Movementtypename = @lr_u_mtlcmaster->Movementtypename WHERE id = @lr_u_mtlcmaster->id.
        ENDIF.
        "자재원장타입명
        IF lr_u_mtlcmaster->%control-materialledgercategorytext = if_abap_behv=>mk-on.
          updateflag = 'X'.
          UPDATE ztgsco0030 SET materialledgercategorytext = @lr_u_mtlcmaster->materialledgercategorytext WHERE id = @lr_u_mtlcmaster->id.
        ENDIF.
        "입출고상세화 여부
        IF lr_u_mtlcmaster->%control-CheckDetailed = if_abap_behv=>mk-on.
          updateflag = 'X'.
          UPDATE ztgsco0030 SET check_detailed = @lr_u_mtlcmaster->CheckDetailed WHERE id = @lr_u_mtlcmaster->id.
        ENDIF.
        IF sy-subrc = 0 AND updateflag = 'X'.
          """"""""""""""""""""""""""""""""""""""""""""""
          "" History Table Save
          """"""""""""""""""""""""""""""""""""""""""""""
          TRY.
              ls_ztgsco0030h = VALUE #(  id = cl_system_uuid=>create_uuid_x16_static(  )
                                          refhead = lr_u_mtlcmaster->id
                                          action = 'U'
                                          movementtype = lr_u_mtlcmaster->movementtype
                                          movementtypename = lr_u_mtlcmaster->movementtypename
                                          materialledgercategory = lr_u_mtlcmaster->materialledgercategory
                                          materialledgercategorytext = lr_u_mtlcmaster->materialledgercategorytext
                                          check_detailed = lr_u_mtlcmaster->CheckDetailed
                                          delete_flag = lr_u_mtlcmaster->deleteflag
                                          created_by = lr_u_mtlcmaster->createdby
                                          created_at = lr_u_mtlcmaster->createdat
                                          last_changed_by = lr_u_mtlcmaster->lastchangedby
                                          last_changed_at = lr_u_mtlcmaster->lastchangedat
                                        ).
              INSERT INTO ztgsco0030h VALUES @ls_ztgsco0030h.
            CATCH cx_uuid_error INTO DATA(exc_u).
              DATA(excu) = exc_u.
          ENDTRY.
        ENDIF.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
  METHOD cleanup_finalize.
  ENDMETHOD.
ENDCLASS.
