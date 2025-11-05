CLASS lhc_zc_eacode DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS:
      " Instance Features
      get_instance_features FOR INSTANCE FEATURES
        IMPORTING keys REQUEST requested_features FOR zceacode RESULT result.
ENDCLASS.

CLASS lhc_zc_eacode IMPLEMENTATION.

  METHOD get_instance_features.
    " 인스턴스별 기능 제어 (Projection)
    READ ENTITIES OF zc_eacode IN LOCAL MODE
      ENTITY zceacode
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

ENDCLASS.
