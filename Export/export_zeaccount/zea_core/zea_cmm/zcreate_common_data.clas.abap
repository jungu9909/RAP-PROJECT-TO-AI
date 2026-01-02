CLASS zcreate_common_data DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.

  PRIVATE SECTION.
    METHODS:
      insert_common_codes
        RAISING
          cx_uuid_error,
      insert_system_settings
        RAISING
          cx_uuid_error,
      insert_fiscal_years
        RAISING
          cx_uuid_error,
      get_uuid
        RETURNING
          VALUE(rv_uuid) TYPE sysuuid_x16
        RAISING
          cx_uuid_error.

ENDCLASS.



CLASS ZCREATE_COMMON_DATA IMPLEMENTATION.


  METHOD if_oo_adt_classrun~main.
    TRY.
        out->write( |공통 모듈 기초 데이터 생성 시작...| ).

        " 1. 공통코드 데이터 생성
        insert_common_codes( ).
        out->write( |✓ 공통코드 데이터 생성 완료| ).

        " 2. 시스템 설정 데이터 생성
        insert_system_settings( ).
        out->write( |✓ 시스템 설정 데이터 생성 완료| ).

        " 3. 회계연도 데이터 생성
        insert_fiscal_years( ).
        out->write( |✓ 회계연도 데이터 생성 완료| ).

        out->write( |공통 모듈 기초 데이터 생성 완료!| ).

      CATCH cx_uuid_error INTO DATA(lx_uuid).
        out->write( |UUID 생성 오류: { lx_uuid->get_text( ) }| ).
      CATCH cx_root INTO DATA(lx_error).
        out->write( |오류 발생: { lx_error->get_text( ) }| ).
    ENDTRY.
  ENDMETHOD.


  METHOD get_uuid.
    TRY.
        rv_uuid = cl_system_uuid=>create_uuid_x16_static( ).
      CATCH cx_uuid_error.
        RAISE EXCEPTION TYPE cx_uuid_error.
    ENDTRY.
  ENDMETHOD.


  METHOD insert_common_codes.
    DATA:
      lt_codes     TYPE TABLE OF zea_code,
      ls_code      TYPE zea_code,
      lv_timestamp TYPE timestamp,
      lv_sort      TYPE ze_disp_ord VALUE '001'.

    GET TIME STAMP FIELD lv_timestamp.

    " 기존 데이터 삭제
    DELETE FROM zea_code.

    " ========================================
    " 1. FILE_TYPE (파일 타입)
    " ========================================
    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FILE_TYPE'
      code_value = 'PDF'
      code_name_ko = 'PDF 문서'
      code_name_en = 'PDF Document'
      code_desc = 'Portable Document Format'
      sort_order = '010'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FILE_TYPE'
      code_value = 'DOC'
      code_name_ko = 'Word 문서'
      code_name_en = 'Word Document'
      code_desc = 'Microsoft Word Document'
      sort_order = '020'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FILE_TYPE'
      code_value = 'DOCX'
      code_name_ko = 'Word 문서 (DOCX)'
      code_name_en = 'Word Document (DOCX)'
      code_desc = 'Microsoft Word Document (DOCX)'
      sort_order = '030'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FILE_TYPE'
      code_value = 'XLS'
      code_name_ko = 'Excel 문서'
      code_name_en = 'Excel Document'
      code_desc = 'Microsoft Excel Document'
      sort_order = '040'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FILE_TYPE'
      code_value = 'XLSX'
      code_name_ko = 'Excel 문서 (XLSX)'
      code_name_en = 'Excel Document (XLSX)'
      code_desc = 'Microsoft Excel Document (XLSX)'
      sort_order = '050'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FILE_TYPE'
      code_value = 'JPG'
      code_name_ko = 'JPEG 이미지'
      code_name_en = 'JPEG Image'
      code_desc = 'JPEG Image Format'
      sort_order = '060'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FILE_TYPE'
      code_value = 'PNG'
      code_name_ko = 'PNG 이미지'
      code_name_en = 'PNG Image'
      code_desc = 'PNG Image Format'
      sort_order = '070'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    " ========================================
    " 2. SETTING_TYPE (설정 타입)
    " ========================================
    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'SETTING_TYPE'
      code_value = 'STRING'
      code_name_ko = '문자열'
      code_name_en = 'String'
      code_desc = 'String Type'
      sort_order = '010'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'SETTING_TYPE'
      code_value = 'NUMBER'
      code_name_ko = '숫자'
      code_name_en = 'Number'
      code_desc = 'Number Type'
      sort_order = '020'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'SETTING_TYPE'
      code_value = 'BOOLEAN'
      code_name_ko = '불린'
      code_name_en = 'Boolean'
      code_desc = 'Boolean Type (true/false)'
      sort_order = '030'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'SETTING_TYPE'
      code_value = 'JSON'
      code_name_ko = 'JSON'
      code_name_en = 'JSON'
      code_desc = 'JSON Object Type'
      sort_order = '040'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    " ========================================
    " 3. SETTING_CATEGORY (설정 카테고리)
    " ========================================
    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'SETTING_CATEGORY'
      code_value = 'SYSTEM'
      code_name_ko = '시스템 설정'
      code_name_en = 'System Settings'
      code_desc = 'System Configuration'
      sort_order = '010'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'SETTING_CATEGORY'
      code_value = 'DATABASE'
      code_name_ko = '데이터베이스 설정'
      code_name_en = 'Database Settings'
      code_desc = 'Database Configuration'
      sort_order = '020'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'SETTING_CATEGORY'
      code_value = 'UI'
      code_name_ko = 'UI 설정'
      code_name_en = 'UI Settings'
      code_desc = 'User Interface Configuration'
      sort_order = '030'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'SETTING_CATEGORY'
      code_value = 'SECURITY'
      code_name_ko = '보안 설정'
      code_name_en = 'Security Settings'
      code_desc = 'Security Configuration'
      sort_order = '040'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'SETTING_CATEGORY'
      code_value = 'INTEGRATION'
      code_name_ko = '통합 설정'
      code_name_en = 'Integration Settings'
      code_desc = 'Integration Configuration'
      sort_order = '050'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    " ========================================
    " 4. LOG_LEVEL (로그 레벨)
    " ========================================
    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'LOG_LEVEL'
      code_value = 'ERROR'
      code_name_ko = '오류'
      code_name_en = 'Error'
      code_desc = 'Error Level'
      sort_order = '010'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'LOG_LEVEL'
      code_value = 'WARN'
      code_name_ko = '경고'
      code_name_en = 'Warning'
      code_desc = 'Warning Level'
      sort_order = '020'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'LOG_LEVEL'
      code_value = 'INFO'
      code_name_ko = '정보'
      code_name_en = 'Information'
      code_desc = 'Information Level'
      sort_order = '030'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'LOG_LEVEL'
      code_value = 'DEBUG'
      code_name_ko = '디버그'
      code_name_en = 'Debug'
      code_desc = 'Debug Level'
      sort_order = '040'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'LOG_LEVEL'
      code_value = 'TRACE'
      code_name_ko = '추적'
      code_name_en = 'Trace'
      code_desc = 'Trace Level'
      sort_order = '050'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    " ========================================
    " 5. FISCAL_STATUS (회계연도 상태)
    " ========================================
    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FISCAL_STATUS'
      code_value = 'OPEN'
      code_name_ko = '개방'
      code_name_en = 'Open'
      code_desc = 'Fiscal Year Open'
      sort_order = '010'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FISCAL_STATUS'
      code_value = 'CLOSED'
      code_name_ko = '마감'
      code_name_en = 'Closed'
      code_desc = 'Fiscal Year Closed'
      sort_order = '020'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FISCAL_STATUS'
      code_value = 'CURRENT'
      code_name_ko = '현재'
      code_name_en = 'Current'
      code_desc = 'Current Fiscal Year'
      sort_order = '030'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    ls_code = VALUE #(
      code_id = get_uuid( )
      code_group = 'FISCAL_STATUS'
      code_value = 'PLANNING'
      code_name_ko = '계획'
      code_name_en = 'Planning'
      code_desc = 'Fiscal Year Planning'
      sort_order = '040'
      is_system = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_code TO lt_codes.

    " 데이터 삽입
    INSERT zea_code FROM TABLE @lt_codes.

    IF sy-subrc = 0.
      COMMIT WORK.
    ENDIF.
  ENDMETHOD.


  METHOD insert_system_settings.
    DATA:
      lt_settings  TYPE TABLE OF zea_setting,
      ls_setting   TYPE zea_setting,
      lv_timestamp TYPE timestamp,
      lv_type_id   TYPE sysuuid_x16,
      lv_cat_id    TYPE sysuuid_x16.

    GET TIME STAMP FIELD lv_timestamp.

    " 기존 데이터 삭제
    DELETE FROM zea_setting.

    " SETTING_TYPE과 SETTING_CATEGORY 코드 ID 조회
    SELECT SINGLE code_id FROM zea_code
      WHERE code_group = 'SETTING_TYPE' AND code_value = 'STRING'
      INTO @lv_type_id.

    SELECT SINGLE code_id FROM zea_code
      WHERE code_group = 'SETTING_CATEGORY' AND code_value = 'SYSTEM'
      INTO @lv_cat_id.

    " 시스템 설정 데이터 생성
    ls_setting = VALUE #(
      setting_id = get_uuid( )
      setting_key = 'SYSTEM_INITIALIZED'
      setting_value = 'true'
      setting_type_code_id = lv_type_id
      setting_category_code_id = lv_cat_id
      setting_desc = '시스템 초기화 여부'
      is_editable = ''
      is_public = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_setting TO lt_settings.

    SELECT SINGLE code_id FROM zea_code
      WHERE code_group = 'SETTING_TYPE' AND code_value = 'STRING'
      INTO @lv_type_id.

    ls_setting = VALUE #(
      setting_id = get_uuid( )
      setting_key = 'DEFAULT_LANGUAGE'
      setting_value = 'KO'
      setting_type_code_id = lv_type_id
      setting_category_code_id = lv_cat_id
      setting_desc = '기본 언어 설정'
      is_editable = 'X'
      is_public = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_setting TO lt_settings.

    SELECT SINGLE code_id FROM zea_code
      WHERE code_group = 'SETTING_TYPE' AND code_value = 'STRING'
      INTO @lv_type_id.

    ls_setting = VALUE #(
      setting_id = get_uuid( )
      setting_key = 'DEFAULT_CURRENCY'
      setting_value = 'KRW'
      setting_type_code_id = lv_type_id
      setting_category_code_id = lv_cat_id
      setting_desc = '기본 통화 설정'
      is_editable = 'X'
      is_public = 'X'
      is_active = 'Y'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_setting TO lt_settings.

    " 데이터 삽입
    INSERT zea_setting FROM TABLE @lt_settings.

    IF sy-subrc = 0.
      COMMIT WORK.
    ENDIF.
  ENDMETHOD.


  METHOD insert_fiscal_years.
    DATA:
      lt_fiscal_years TYPE TABLE OF zea_fiscal_year,
      ls_fiscal_year  TYPE zea_fiscal_year,
      lv_timestamp    TYPE timestamp,
      lv_status_id    TYPE sysuuid_x16.

    GET TIME STAMP FIELD lv_timestamp.

    " 기존 데이터 삭제
    DELETE FROM zea_fiscal_year.

    " FISCAL_STATUS 코드 ID 조회 (CURRENT)
    SELECT SINGLE code_id FROM zea_code
      WHERE code_group = 'FISCAL_STATUS' AND code_value = 'CURRENT'
      INTO @lv_status_id.

    " 2024 회계연도 (현재)
    ls_fiscal_year = VALUE #(
      fiscal_year_id = get_uuid( )
      fiscal_year = '2024'
      start_date = '20240101'
      end_date = '20241231'
      fiscal_status_code_id = lv_status_id
      is_current = 'X'
      description = '2024 회계연도'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_fiscal_year TO lt_fiscal_years.

    " FISCAL_STATUS 코드 ID 조회 (PLANNING)
    SELECT SINGLE code_id FROM zea_code
      WHERE code_group = 'FISCAL_STATUS' AND code_value = 'PLANNING'
      INTO @lv_status_id.

    " 2025 회계연도 (계획)
    ls_fiscal_year = VALUE #(
      fiscal_year_id = get_uuid( )
      fiscal_year = '2025'
      start_date = '20250101'
      end_date = '20251231'
      fiscal_status_code_id = lv_status_id
      is_current = ''
      description = '2025 회계연도'
      created_by = sy-uname
      created_at = lv_timestamp
      last_changed_by = sy-uname
      last_changed_at = lv_timestamp
      local_last_changed_at = lv_timestamp
    ).
    APPEND ls_fiscal_year TO lt_fiscal_years.

    " 데이터 삽입
    INSERT zea_fiscal_year FROM TABLE @lt_fiscal_years.

    IF sy-subrc = 0.
      COMMIT WORK.
    ENDIF.
  ENDMETHOD.
ENDCLASS.
