  METHOD approve.
    " Action: Approve product for sale

    " Read entities
    READ ENTITIES OF ZI_PRODUCT IN LOCAL MODE
      ENTITY Product
        ALL FIELDS WITH CORRESPONDING #( keys )
      RESULT DATA(lt_entities).

    LOOP AT lt_entities INTO DATA(ls_entity).
      " TODO: Implement action logic for approve

      " Update entity
      MODIFY ENTITIES OF ZI_PRODUCT IN LOCAL MODE
        ENTITY Product
          UPDATE FIELDS ( Status ApprovedBy ApprovedAt )
          WITH VALUE #( (
            %tky = ls_entity-%tky
            " Add updated fields here
          ) ).

      " Set result
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %param = ls_entity
      ) TO result.
    ENDLOOP.

  ENDMETHOD.