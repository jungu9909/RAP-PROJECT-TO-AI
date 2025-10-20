  METHOD earlynumbering_create.
    " Early Numbering: Assign unique IDs during create

    DATA(lv_number_range) = '01'.

    LOOP AT entities INTO DATA(ls_entity).
      TRY.
          cl_numberrange_runtime=>number_get(
            EXPORTING
              nr_range_nr = lv_number_range
              object      = 'ZPROD'
              quantity    = 1
            IMPORTING
              number      = DATA(lv_number)
          ).

          APPEND VALUE #(
            %cid = ls_entity-%cid
            ProductId = lv_number
          ) TO mapped-product.

        CATCH cx_number_ranges INTO DATA(lx_number_range).
          APPEND VALUE #(
            %cid = ls_entity-%cid
            %msg = new_message_with_text(
              severity = if_abap_behv_message=>severity-error
              text     = lx_number_range->get_text( )
            )
          ) TO reported-product.

          APPEND VALUE #( %cid = ls_entity-%cid ) TO failed-product.
      ENDTRY.
    ENDLOOP.

  ENDMETHOD.