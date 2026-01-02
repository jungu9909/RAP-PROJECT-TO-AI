CLASS lhc_zr_eacode DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS:
      get_global_authorizations FOR GLOBAL AUTHORIZATION
        IMPORTING
           request requested_authorizations FOR zreacode
        RESULT result,

      " Instance Features
      get_instance_features FOR INSTANCE FEATURES
        IMPORTING keys REQUEST requested_features FOR zreacode RESULT result,

      " Validation Methods
      validatecodegroup FOR VALIDATE ON SAVE
        IMPORTING keys FOR zreacode~validatecodegroup,

      validatecodevalue FOR VALIDATE ON SAVE
        IMPORTING keys FOR zreacode~validatecodevalue,

      validateparentcode FOR VALIDATE ON SAVE
        IMPORTING keys FOR zreacode~validateparentcode,

      validatesystemcode FOR VALIDATE ON SAVE
        IMPORTING keys FOR zreacode~validatesystemcode,

      checkduplicatecode FOR VALIDATE ON SAVE
        IMPORTING keys FOR zreacode~checkduplicatecode,

      " Determination Methods
      setdefaultvalues FOR DETERMINE ON MODIFY
        IMPORTING keys FOR zreacode~setdefaultvalues,

      " Action Methods
      setactive FOR MODIFY
        IMPORTING keys FOR ACTION zreacode~setactive RESULT result,

      setinactive FOR MODIFY
        IMPORTING keys FOR ACTION zreacode~setinactive RESULT result,

      " Factory Action
      copycode FOR MODIFY
        IMPORTING keys FOR ACTION zreacode~copyCode  RESULT result,

      " Helper Methods
      log_action_history
        IMPORTING
          it_codes       TYPE ANY TABLE
          iv_action_type TYPE string.

      " Action with Parameter
      "batchsetstatus FOR MODIFY
       " IMPORTING keys FOR ACTION zreacode~batchsetstatus RESULT result,

      " Static Functions
      "getcodehierarchy FOR READ
        "IMPORTING keys FOR FUNCTION zreacode~getcodehierarchy RESULT result,

      "calculatestatistics FOR READ
       " IMPORTING keys FOR FUNCTION zreacode~calculatestatistics RESULT result.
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

  METHOD validatecodevalue.
    " 코드 값 필수 검증
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        FIELDS ( codevalue )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    LOOP AT lt_codes INTO DATA(ls_code)
      WHERE codevalue IS INITIAL.

      APPEND VALUE #( %tky = ls_code-%tky ) TO failed-zreacode.
      APPEND VALUE #(
        %tky = ls_code-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '코드 값은 필수입니다.'
        )
        %element-codevalue = if_abap_behv=>mk-on
      ) TO reported-zreacode.
    ENDLOOP.
  ENDMETHOD.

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

ENDCLASS.

CLASS lsc_zr_eacode IMPLEMENTATION.

  METHOD save_modified.
    DATA: lt_history TYPE STANDARD TABLE OF zea_code_hist WITH EMPTY KEY.

    DATA(lv_timestamp) = cl_abap_tstmp=>utclong2tstmp( utclong_current( ) ).
    DATA(lv_user) = sy-uname.

    " ========================================
    " 1. CREATE 이력 기록
    " ========================================
    IF create-zreacode IS NOT INITIAL.
      " READ ENTITIES로 생성될 데이터 가져오기
      READ ENTITIES OF zr_eacode IN LOCAL MODE
        ENTITY zreacode
          ALL FIELDS
          WITH CORRESPONDING #( create-zreacode )
        RESULT DATA(lt_create_codes).

      " 히스토리 기록만 수행 (CREATE는 framework가 자동 처리)
      LOOP AT lt_create_codes INTO DATA(ls_create_code).
        APPEND VALUE #(
          history_uuid    = cl_system_uuid=>create_uuid_x16_static( )
          code_id         = ls_create_code-codeid
          change_type     = 'C'  " Create
          code_group      = ls_create_code-codegroup
          code_value      = ls_create_code-codevalue
          code_name_ko    = ls_create_code-codenameko
          code_name_en    = ls_create_code-codenameen
          code_desc       = ls_create_code-codedesc
          parent_code_id  = ls_create_code-parentcodeid
          sort_order      = ls_create_code-sortorder
          is_system       = ls_create_code-issystem
          is_active       = ls_create_code-isactive
          created_at      = lv_timestamp
          created_by      = lv_user
        ) TO lt_history.
      ENDLOOP.
    ENDIF.

    " ========================================
    " 2. UPDATE 이력 기록
    " ========================================
    IF update-zreacode IS NOT INITIAL.
      " READ ENTITIES로 수정될 데이터 가져오기
      READ ENTITIES OF zr_eacode IN LOCAL MODE
        ENTITY zreacode
          ALL FIELDS
          WITH CORRESPONDING #( update-zreacode )
        RESULT DATA(lt_update_codes).

      " 히스토리 기록만 수행 (UPDATE는 framework가 자동 처리)
      LOOP AT lt_update_codes INTO DATA(ls_update_code).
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
          created_at      = lv_timestamp
          created_by      = lv_user
        ) TO lt_history.
      ENDLOOP.
    ENDIF.

    " ========================================
    " 3. DELETE 이력 기록
    " ========================================
    IF delete-zreacode IS NOT INITIAL.
      " 삭제 전 현재 데이터 조회 (히스토리 기록용)
      SELECT FROM zea_code
        FIELDS *
        FOR ALL ENTRIES IN @delete-zreacode
        WHERE code_id = @delete-zreacode-codeid
        INTO TABLE @DATA(lt_code_delete).

      " 히스토리 기록만 수행 (DELETE는 framework가 자동 처리)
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
          created_at      = lv_timestamp
          created_by      = lv_user
        ) TO lt_history.
      ENDLOOP.
    ENDIF.

    " ========================================
    " 4. 히스토리 테이블에 INSERT
    " ========================================
    IF lt_history IS NOT INITIAL.
      INSERT zea_code_hist FROM TABLE @lt_history.
    ENDIF.

  ENDMETHOD.

ENDCLASS.
