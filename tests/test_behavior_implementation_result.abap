CLASS ZBP_I_PRODUCT DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF ZI_PRODUCT.
ENDCLASS.

CLASS ZBP_I_PRODUCT IMPLEMENTATION.

  METHOD validate_product_name.
    " Validate that product_name is provided
    " TODO: Implement validation
  ENDMETHOD.
  METHOD validate_product_type.
    " Validate that product_type is provided
    " TODO: Implement validation
  ENDMETHOD.
  METHOD validate_price.
    " Validate that price is provided
    " TODO: Implement validation
  ENDMETHOD.

  METHOD set_default_values.
    " Set default values for new entries
    " TODO: Implement determination
  ENDMETHOD.

  METHOD approve.
    " Approve product for sale
    " TODO: Implement action
  ENDMETHOD.

ENDCLASS.
