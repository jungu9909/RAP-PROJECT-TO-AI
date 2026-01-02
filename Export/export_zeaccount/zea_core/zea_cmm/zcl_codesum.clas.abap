CLASS zcl_codesum DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_amdp_marker_hdb.
    CLASS-METHODS get_cnt FOR TABLE FUNCTION ztf_code.
ENDCLASS.


CLASS zcl_codesum IMPLEMENTATION.
  METHOD get_cnt
    BY DATABASE FUNCTION
    FOR HDB
    LANGUAGE SQLSCRIPT
    OPTIONS READ-ONLY
    USING ZI_EACODE.

    lt_numerator =
      SELECT ziea.codevalue AS code_value
      FROM ZI_EACODE AS ziea
      WHERE ziea.isactive = true;

    lt_denominator =
      SELECT COUNT(code_value) AS cnt_code_value
      FROM :lt_numerator;

    lt_result =
      SELECT a.cnt_code_value AS cnt_code_value
      FROM :lt_denominator AS a;

    RETURN SELECT
        session_context('CLIENT') AS client,
        cnt_code_value
      FROM :lt_result;

  ENDMETHOD.
ENDCLASS.

