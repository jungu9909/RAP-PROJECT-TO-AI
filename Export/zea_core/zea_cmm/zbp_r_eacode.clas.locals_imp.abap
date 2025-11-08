CLASS lhc_zr_eacode DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS:
      get_global_authorizations FOR GLOBAL AUTHORIZATION
        IMPORTING
          REQUEST requested_authorizations FOR ZrEacode
        RESULT result,

      " Instance Features
      get_instance_features FOR INSTANCE FEATURES
        IMPORTING keys REQUEST requested_features FOR ZrEacode RESULT result,

      " Validation Methods
      validatecodegroup FOR VALIDATE ON SAVE
        IMPORTING keys FOR ZrEacode~validatecodegroup,

      validatecodevalue FOR VALIDATE ON SAVE
        IMPORTING keys FOR ZrEacode~validatecodevalue,

      validateparentcode FOR VALIDATE ON SAVE
        IMPORTING keys FOR ZrEacode~validateparentcode,

      validatesystemcode FOR VALIDATE ON SAVE
        IMPORTING keys FOR ZrEacode~validatesystemcode,

      checkduplicatecode FOR VALIDATE ON SAVE
        IMPORTING keys FOR ZrEacode~checkduplicatecode,

      " Determination Methods
      setdefaultvalues FOR DETERMINE ON MODIFY
        IMPORTING keys FOR ZrEacode~setdefaultvalues,

      " Action Methods
      setactive FOR MODIFY
        IMPORTING keys FOR ACTION ZrEacode~setactive RESULT result,

      setinactive FOR MODIFY
        IMPORTING keys FOR ACTION ZrEacode~setinactive RESULT result,

      copycode FOR MODIFY
        IMPORTING keys FOR ACTION ZrEacode~copycode RESULT result.
ENDCLASS.

CLASS lsc_zr_eacode DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
ENDCLASS.

CLASS lhc_zr_eacode IMPLEMENTATION.

  METHOD get_global_authorizations.
  ENDMETHOD.

  METHOD get_instance_features.
    " 인스턴스별 기능 제어
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        FIELDS ( codeid isactive issystem )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    result = VALUE #(
      FOR ls_code IN lt_codes
        ( %tky = ls_code-%tky
          %features-%action-setactive = COND #( WHEN ls_code-isactive = 'Y'
                                                 THEN if_abap_behv=>fc-o-disabled
                                                 ELSE if_abap_behv=>fc-o-enabled )
          %features-%action-setinactive = COND #( WHEN ls_code-isactive = 'N'
                                                   THEN if_abap_behv=>fc-o-disabled
                                                   ELSE if_abap_behv=>fc-o-enabled )
          " 복사는 항상 허용 (복사본은 일반 코드로 생성됨)
          " %features-%action-copycode = if_abap_behv=>fc-o-enabled
        )
    ).
  ENDMETHOD.

  METHOD validatecodegroup.
    " 코드 그룹 필수 검증
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        FIELDS ( codegroup )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    LOOP AT lt_codes INTO DATA(ls_code)
      WHERE codegroup IS INITIAL.

      APPEND VALUE #( %tky = ls_code-%tky ) TO failed-ZrEacode.
      APPEND VALUE #(
        %tky = ls_code-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '코드 그룹은 필수입니다.'
        )
        %element-codegroup = if_abap_behv=>mk-on
      ) TO reported-ZrEacode.
    ENDLOOP.
  ENDMETHOD.

  METHOD validatecodevalue.
    " 코드 값 필수 검증
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        FIELDS ( codevalue )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    LOOP AT lt_codes INTO DATA(ls_code)
      WHERE codevalue IS INITIAL.

      APPEND VALUE #( %tky = ls_code-%tky ) TO failed-ZrEacode.
      APPEND VALUE #(
        %tky = ls_code-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '코드 값은 필수입니다.'
        )
        %element-codevalue = if_abap_behv=>mk-on
      ) TO reported-ZrEacode.
    ENDLOOP.
  ENDMETHOD.

  METHOD validateparentcode.
    " 상위 코드 존재 여부 검증
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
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
          APPEND VALUE #( %tky = ls_code-%tky ) TO failed-ZrEacode.
          APPEND VALUE #(
            %tky = ls_code-%tky
            %msg = new_message_with_text(
              severity = if_abap_behv_message=>severity-error
              text = '존재하지 않는 상위 코드입니다.'
            )
            %element-parentcodeid = if_abap_behv=>mk-on
          ) TO reported-ZrEacode.
        ENDIF.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.

  METHOD validatesystemcode.
    " 시스템 코드 수정/삭제 방지
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        FIELDS ( issystem )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    LOOP AT lt_codes INTO DATA(ls_code)
      WHERE issystem = abap_true.

      APPEND VALUE #( %tky = ls_code-%tky ) TO failed-ZrEacode.
      APPEND VALUE #(
        %tky = ls_code-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '시스템 코드는 수정하거나 삭제할 수 없습니다.'
        )
      ) TO reported-ZrEacode.
    ENDLOOP.
  ENDMETHOD.

  METHOD checkduplicatecode.
    " 중복 코드 검증 (코드 그룹 + 코드 값)
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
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
        APPEND VALUE #( %tky = ls_code-%tky ) TO failed-ZrEacode.
        APPEND VALUE #(
          %tky = ls_code-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = |코드 그룹 '{ ls_code-codegroup }'에 코드 값 '{ ls_code-codevalue }'이(가) 이미 존재합니다.|
          )
          %element-codegroup = if_abap_behv=>mk-on
          %element-codevalue = if_abap_behv=>mk-on
        ) TO reported-ZrEacode.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD setdefaultvalues.
    " 기본값 설정
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        FIELDS ( sortorder isactive )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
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

  METHOD setactive.
    " 활성화 액션
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        UPDATE FIELDS ( isactive )
        WITH VALUE #(
          FOR ls_code IN lt_codes (
            %tky = ls_code-%tky
            isactive = 'Y'
          )
        ).

    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_result).

    result = VALUE #(
      FOR ls_result IN lt_result (
        %tky = ls_result-%tky
        %param = ls_result
      )
    ).
  ENDMETHOD.

  METHOD setinactive.
    " 비활성화 액션
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        UPDATE FIELDS ( isactive )
        WITH VALUE #(
          FOR ls_code IN lt_codes (
            %tky = ls_code-%tky
            isactive = 'N'
          )
        ).

    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_result).

    result = VALUE #(
      FOR ls_result IN lt_result (
        %tky = ls_result-%tky
        %param = ls_result
      )
    ).
  ENDMETHOD.

  METHOD copycode.
    " 코드 복사 (Factory Action)
    " 시스템 코드도 복사 가능하지만, 복사본은 항상 일반 코드(IsSystem=false)로 생성됨
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    " 새 코드 생성 (Draft 모드로)
    MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY ZrEacode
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
        WITH VALUE #(
          FOR ls_code IN lt_codes INDEX INTO idx (
            %cid = |copycode_{ idx }|
            %is_draft = if_abap_behv=>mk-on
            codegroup = ls_code-codegroup
            codevalue = |{ ls_code-codevalue }_COPY|
            codenameko = |{ ls_code-codenameko } (복사)|
            codenameen = |{ ls_code-codenameen } (Copy)|
            codedesc = ls_code-codedesc
            parentcodeid = ls_code-parentcodeid
            sortorder = ls_code-sortorder
            issystem = abap_false  " 복사본은 항상 일반 코드
            isactive = 'Y'
          )
        )
        MAPPED DATA(ls_mapped)
        FAILED failed
        REPORTED reported.

    " Factory action은 새로 생성된 인스턴스의 키를 result로 반환
    LOOP AT keys ASSIGNING FIELD-SYMBOL(<ls_key>).
      DATA(lv_idx) = sy-tabix.
      DATA(lv_cid) = |copycode_{ lv_idx }|.

      TRY.
          APPEND VALUE #(
            %cid = lv_cid
            %tky = ls_mapped-zreacode[ %cid = lv_cid ]-%tky
          ) TO result.
        CATCH cx_sy_itab_line_not_found.
          " MAPPED에서 CID를 찾지 못한 경우 - 생성 실패
          APPEND VALUE #( %tky = <ls_key>-%tky ) TO failed-zreacode.
      ENDTRY.
    ENDLOOP.
  ENDMETHOD.

ENDCLASS.

CLASS lsc_zr_eacode IMPLEMENTATION.

  METHOD save_modified.
    DATA: lt_code_create TYPE TABLE FOR CREATE zea_code,
          lt_code_update TYPE TABLE FOR UPDATE zea_code,
          lt_code_delete TYPE TABLE OF zea_code,
          lt_history     TYPE TABLE OF zea_code_h.

    DATA(lv_timestamp) = cl_abap_tstmp=>utclong2tstmp( utclong_current( ) ).
    DATA(lv_user) = sy-uname.

    " ========================================
    " 1. CREATE 처리
    " ========================================
    IF create-zreacode IS NOT INITIAL.
      " READ ENTITIES로 생성될 데이터 가져오기
      READ ENTITIES OF zr_eacode IN LOCAL MODE
        ENTITY ZrEacode
          ALL FIELDS
          WITH CORRESPONDING #( create-zreacode )
        RESULT DATA(lt_create_codes).

      " ZEA_CODE 테이블에 INSERT
      lt_code_create = CORRESPONDING #( lt_create_codes MAPPING FROM ENTITY ).
      IF lt_code_create IS NOT INITIAL.
        INSERT zea_code FROM TABLE @lt_code_create.
        IF sy-subrc = 0.
          " 히스토리 기록 (CREATE)
          lt_history = VALUE #( FOR ls_code IN lt_create_codes
            ( history_uuid    = cl_system_uuid=>create_uuid_x16_static( )
              code_id         = ls_code-codeid
              change_type     = 'C'  " Create
              code_group      = ls_code-codegroup
              code_value      = ls_code-codevalue
              code_name_ko    = ls_code-codenameko
              code_name_en    = ls_code-codenameen
              code_desc       = ls_code-codedesc
              parent_code_id  = ls_code-parentcodeid
              sort_order      = ls_code-sortorder
              is_system       = ls_code-issystem
              is_active       = ls_code-isactive
              changed_at      = lv_timestamp
              changed_by      = lv_user ) ).
        ENDIF.
      ENDIF.
    ENDIF.

    " ========================================
    " 2. UPDATE 처리
    " ========================================
    IF update-zreacode IS NOT INITIAL.
      " READ ENTITIES로 수정될 데이터 가져오기
      READ ENTITIES OF zr_eacode IN LOCAL MODE
        ENTITY ZrEacode
          ALL FIELDS
          WITH CORRESPONDING #( update-zreacode )
        RESULT DATA(lt_update_codes).

      " ZEA_CODE 테이블 UPDATE
      LOOP AT lt_update_codes INTO DATA(ls_update_code).
        UPDATE zea_code FROM @( CORRESPONDING #( ls_update_code MAPPING FROM ENTITY ) ).
        IF sy-subrc = 0.
          " 히스토리 기록 (UPDATE)
          APPEND VALUE #(
            history_uuid    = cl_system_uuid=>create_uuid_x16_static( )
            code_id         = ls_update_code-codeid
            change_type     = 'U'  " Update
            code_group      = ls_update_code-codegroup
            code_value      = ls_update_code-codevalue
            code_name_ko    = ls_update_code-codenameko
            code_name_en    = ls_update_code-codenameen
            code_desc       = ls_update_code-codedesc
            parent_code_id  = ls_update_code-parentcodeid
            sort_order      = ls_update_code-sortorder
            is_system       = ls_update_code-issystem
            is_active       = ls_update_code-isactive
            changed_at      = lv_timestamp
            changed_by      = lv_user
          ) TO lt_history.
        ENDIF.
      ENDLOOP.
    ENDIF.

    " ========================================
    " 3. DELETE 처리
    " ========================================
    IF delete-zreacode IS NOT INITIAL.
      " 삭제 전 현재 데이터 조회 (히스토리 기록용)
      SELECT FROM zea_code
        FIELDS *
        FOR ALL ENTRIES IN @delete-zreacode
        WHERE code_id = @delete-zreacode-codeid
        INTO TABLE @lt_code_delete.

      IF lt_code_delete IS NOT INITIAL.
        " 히스토리 기록 (DELETE)
        LOOP AT lt_code_delete INTO DATA(ls_delete_code).
          APPEND VALUE #(
            history_uuid    = cl_system_uuid=>create_uuid_x16_static( )
            code_id         = ls_delete_code-code_id
            change_type     = 'D'  " Delete
            code_group      = ls_delete_code-code_group
            code_value      = ls_delete_code-code_value
            code_name_ko    = ls_delete_code-code_name_ko
            code_name_en    = ls_delete_code-code_name_en
            code_desc       = ls_delete_code-code_desc
            parent_code_id  = ls_delete_code-parent_code_id
            sort_order      = ls_delete_code-sort_order
            is_system       = ls_delete_code-is_system
            is_active       = ls_delete_code-is_active
            changed_at      = lv_timestamp
            changed_by      = lv_user
          ) TO lt_history.
        ENDLOOP.

        " ZEA_CODE 테이블에서 DELETE
        DELETE zea_code FROM TABLE @lt_code_delete.
      ENDIF.
    ENDIF.

    " ========================================
    " 4. 히스토리 테이블에 INSERT
    " ========================================
    IF lt_history IS NOT INITIAL.
      INSERT zea_code_h FROM TABLE @lt_history.
    ENDIF.

  ENDMETHOD.

ENDCLASS.
