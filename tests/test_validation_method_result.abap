  METHOD validate_price.
    " Validation: Validate that price is positive

    " Read entities to validate
    READ ENTITIES OF ZI_PRODUCT IN LOCAL MODE
      ENTITY Product
        FIELDS ( Price ) WITH CORRESPONDING #( keys )
      RESULT DATA(lt_entities).

    LOOP AT lt_entities INTO DATA(ls_entity).
      " TODO: Implement validation logic for Price
      IF ls_entity-Price IS INITIAL.
        APPEND VALUE #(
          %tky = ls_entity-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text     = 'Price must be greater than zero'
          )
          %element-Price = if_abap_behv=>mk-on
        ) TO reported-product.

        APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-product.
      ENDIF.
    ENDLOOP.

  ENDMETHOD.