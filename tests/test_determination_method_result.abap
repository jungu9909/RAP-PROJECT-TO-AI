  METHOD set_default_currency.
    " Determination: Set default currency to USD

    " Read entities
    READ ENTITIES OF ZI_PRODUCT IN LOCAL MODE
      ENTITY Product
        FIELDS ( Currency ) WITH CORRESPONDING #( keys )
      RESULT DATA(lt_entities).

    " Modify entities with determined values
    MODIFY ENTITIES OF ZI_PRODUCT IN LOCAL MODE
      ENTITY Product
        UPDATE FIELDS ( Currency )
        WITH VALUE #(
          FOR ls_entity IN lt_entities (
            %tky = ls_entity-%tky
            " TODO: Set determined values for Currency
          )
        ).

  ENDMETHOD.