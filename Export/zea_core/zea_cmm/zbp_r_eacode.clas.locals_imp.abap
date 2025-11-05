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
        IMPORTING keys FOR ACTION zreacode~copycode,

      " Action with Parameter
      batchsetstatus FOR MODIFY
        IMPORTING keys FOR ACTION zreacode~batchsetstatus RESULT result,

      " Static Functions
      getcodehierarchy FOR READ
        IMPORTING keys FOR FUNCTION zreacode~getcodehierarchy RESULT result,

      calculatestatistics FOR READ
        IMPORTING keys FOR FUNCTION zreacode~calculatestatistics RESULT result.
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
          %delete = COND #( WHEN ls_code-issystem = abap_true
                           THEN if_abap_behv=>fc-o-disabled
                           ELSE if_abap_behv=>fc-o-enabled )
          %update = COND #( WHEN ls_code-issystem = abap_true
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

    " 성공 메시지 추가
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
    ENDIF.
  ENDMETHOD.

  METHOD batchsetstatus.
    " 배치 상태 변경 Action with Parameter (RAP110 패턴)
    " 파라미터: target_status (목표 상태), reason (변경 사유)

    " 파라미터 데이터 읽기
    DATA lt_params TYPE TABLE FOR ACTION IMPORT zr_eacode~batchsetstatus.
    lt_params = VALUE #( FOR key IN keys (
      %tky = key-%tky
      %param = key-%param
    ) ).

    " 파라미터 검증: reason 필수
    LOOP AT lt_params INTO DATA(ls_param).
      IF ls_param-%param-reason IS INITIAL.
        APPEND VALUE #( %tky = ls_param-%tky ) TO failed-zreacode.
        APPEND VALUE #(
          %tky = ls_param-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = '변경 사유는 필수입니다.'
          )
        ) TO reported-zreacode.
      ENDIF.
    ENDLOOP.

    " 대상 코드 읽기 (시스템 코드 필터링)
    READ ENTITIES OF zr_eacode IN LOCAL MODE
      ENTITY zreacode
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_codes).

    " 시스템 코드는 상태 변경 불가
    DATA lt_updatable_codes TYPE TABLE FOR UPDATE zr_eacode.
    LOOP AT lt_codes INTO DATA(ls_code).
      IF ls_code-issystem = abap_true.
        APPEND VALUE #( %tky = ls_code-%tky ) TO failed-zreacode.
        APPEND VALUE #(
          %tky = ls_code-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = |시스템 코드는 상태를 변경할 수 없습니다: { ls_code-codevalue }|
          )
        ) TO reported-zreacode.
      ELSE.
        " target_status 읽기
        READ TABLE lt_params WITH KEY %tky = ls_code-%tky INTO DATA(ls_param_data).
        IF sy-subrc = 0.
          APPEND VALUE #(
            %tky = ls_code-%tky
            isactive = ls_param_data-%param-target_status
          ) TO lt_updatable_codes.
        ENDIF.
      ENDIF.
    ENDLOOP.

    " 상태 업데이트
    IF lt_updatable_codes IS NOT INITIAL.
      MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
        ENTITY zreacode
          UPDATE FIELDS ( isactive )
          WITH lt_updatable_codes.

      " 결과 읽기
      READ ENTITIES OF zr_eacode IN LOCAL MODE
        ENTITY zreacode
          ALL FIELDS
          WITH CORRESPONDING #( lt_updatable_codes )
        RESULT DATA(lt_updated).

      result = VALUE #(
        FOR ls_updated IN lt_updated (
          %tky = ls_updated-%tky
          %param = ls_updated
        )
      ).

      " 성공 메시지
      LOOP AT lt_updated INTO DATA(ls_updated_code).
        APPEND VALUE #(
          %tky = ls_updated_code-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-success
            text = |코드 상태가 변경되었습니다: { ls_updated_code-codevalue }|
          )
        ) TO reported-zreacode.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.

  METHOD getcodehierarchy.
    " 코드 계층 구조 조회 Function (RAP110 패턴)
    " 재귀 로직을 통해 계층 구조를 반환

    " 모든 코드 데이터 조회
    SELECT FROM zea_code
      FIELDS code_id, code_group, code_value, code_name_ko, code_name_en,
             parent_code_id, sort_order, is_active
      INTO TABLE @DATA(lt_all_codes).

    " 계층 구조 계산
    DATA: lt_hierarchy TYPE STANDARD TABLE OF zd_codehierarchy,
          lv_level     TYPE i,
          lv_path      TYPE string.

    " Root 코드들 (parent_code_id가 없는 것)
    LOOP AT lt_all_codes INTO DATA(ls_code) WHERE parent_code_id IS INITIAL.
      lv_level = 1.
      lv_path = ls_code-code_value.

      APPEND VALUE #(
        code_id = ls_code-code_id
        code_group = ls_code-code_group
        code_value = ls_code-code_value
        code_name_ko = ls_code-code_name_ko
        code_name_en = ls_code-code_name_en
        parent_code_id = ls_code-parent_code_id
        hierarchy_level = lv_level
        hierarchy_path = lv_path
        sort_order = ls_code-sort_order
        is_active = ls_code-is_active
      ) TO lt_hierarchy.

      " 하위 코드들 재귀 조회
      DATA(lt_children) = VALUE tt_zea_code( ).
      LOOP AT lt_all_codes INTO DATA(ls_child) WHERE parent_code_id = ls_code-code_id.
        APPEND ls_child TO lt_children.
      ENDLOOP.

      IF lt_children IS NOT INITIAL.
        " 재귀 함수 호출 (간단한 구현을 위해 1레벨만 구현)
        LOOP AT lt_children INTO ls_child.
          lv_level = 2.
          lv_path = |{ lv_path } / { ls_child-code_value }|.

          APPEND VALUE #(
            code_id = ls_child-code_id
            code_group = ls_child-code_group
            code_value = ls_child-code_value
            code_name_ko = ls_child-code_name_ko
            code_name_en = ls_child-code_name_en
            parent_code_id = ls_child-parent_code_id
            hierarchy_level = lv_level
            hierarchy_path = lv_path
            sort_order = ls_child-sort_order
            is_active = ls_child-is_active
          ) TO lt_hierarchy.
        ENDLOOP.
      ENDIF.
    ENDLOOP.

    " 정렬 순서대로 정렬
    SORT lt_hierarchy BY hierarchy_level code_group sort_order.

    result = CORRESPONDING #( lt_hierarchy ).
  ENDMETHOD.

  METHOD calculatestatistics.
    " 코드 그룹별 통계 계산 Function (RAP110 패턴)

    " 코드 그룹별 통계 조회
    SELECT FROM zea_code
      FIELDS code_group,
             COUNT( * ) AS total_count,
             SUM( CASE WHEN is_active = 'Y' THEN 1 ELSE 0 END ) AS active_count,
             SUM( CASE WHEN is_active = 'N' THEN 1 ELSE 0 END ) AS inactive_count,
             SUM( CASE WHEN is_system = abap_true THEN 1 ELSE 0 END ) AS system_count,
             SUM( CASE WHEN is_system = abap_false THEN 1 ELSE 0 END ) AS user_count
      GROUP BY code_group
      INTO TABLE @DATA(lt_stats).

    " 결과 테이블 생성
    DATA lt_result TYPE STANDARD TABLE OF zd_codestatistics.

    LOOP AT lt_stats INTO DATA(ls_stat).
      DATA(lv_active_percent) = COND #(
        WHEN ls_stat-total_count > 0
        THEN CONV abap.dec( ls_stat-active_count * 100 / ls_stat-total_count )
        ELSE 0
      ).

      APPEND VALUE #(
        code_group = ls_stat-code_group
        total_count = ls_stat-total_count
        active_count = ls_stat-active_count
        inactive_count = ls_stat-inactive_count
        system_count = ls_stat-system_count
        user_count = ls_stat-user_count
        active_percent = lv_active_percent
      ) TO lt_result.
    ENDLOOP.

    result = CORRESPONDING #( lt_result ).
  ENDMETHOD.

ENDCLASS.
