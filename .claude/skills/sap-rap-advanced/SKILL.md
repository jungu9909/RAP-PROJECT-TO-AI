---
name: SAP RAP Advanced Features
description: Implement advanced RAP features including Late Numbering, Early Numbering, Side Effects, Business Events, Dynamic Feature Control, and Virtual Elements. Use when implementing complex RAP scenarios beyond basic CRUD operations.
---

# SAP RAP Advanced Features Skill

This skill covers advanced RAP implementation patterns for complex business scenarios.

## When to Use

- User asks about Late or Early Numbering
- User wants to implement Side Effects
- User mentions Business Events
- Need Dynamic Feature Control
- Working with Virtual Elements
- Implementing Additional Save

## 1. Late Numbering

**When to use:** Primary keys assigned during SAVE sequence (after point of no return)

### BDEF Definition
```abap
define behavior for ZR_ENTITY
persistent table ztable
with late numbering
{
  // other definitions
}
```

### Implementation (adjust_numbers in Saver Class)
```abap
CLASS lsc_entity DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS adjust_numbers REDEFINITION.
ENDCLASS.

CLASS lsc_entity IMPLEMENTATION.
  METHOD adjust_numbers.
    DATA travel_id_max TYPE /dmo/travel_id.

    " Generate numbers for root entity
    IF mapped-entity IS NOT INITIAL.
      TRY.
          " Get numbers from number range
          cl_numberrange_runtime=>number_get(
            EXPORTING
              nr_range_nr       = '01'
              object            = 'ZOBJECT'
              quantity          = CONV #( lines( mapped-entity ) )
            IMPORTING
              number            = DATA(number_range_key)
              returncode        = DATA(number_range_return_code)
              returned_quantity = DATA(number_range_returned_quantity)
          ).
        CATCH cx_number_ranges INTO DATA(lx_number_ranges).
          RAISE SHORTDUMP TYPE cx_number_ranges
            EXPORTING previous = lx_number_ranges.
      ENDTRY.

      " Assign keys
      ASSERT number_range_returned_quantity = lines( mapped-entity ).
      travel_id_max = number_range_key - number_range_returned_quantity.

      LOOP AT mapped-entity ASSIGNING FIELD-SYMBOL(<entity>).
        travel_id_max += 1.
        <entity>-EntityId = travel_id_max.
      ENDLOOP.
    ENDIF.

    " Generate numbers for child entities (created by association)
    IF mapped-child IS NOT INITIAL.
      " Read parent keys
      READ ENTITIES OF zr_entity IN LOCAL MODE
        ENTITY child BY \_parent
          FROM VALUE #( FOR child IN mapped-child WHERE ( %tmp-ParentId IS INITIAL )
                                                       ( %pid = child-%pid
                                                         %key = child-%tmp ) )
        LINK DATA(child_to_parent_links).

      " Assign parent keys
      LOOP AT mapped-child ASSIGNING FIELD-SYMBOL(<child>).
        <child>-ParentId =
          COND #( WHEN <child>-%tmp-ParentId IS INITIAL
                  THEN mapped-entity[ %pid = child_to_parent_links[ source-%pid = <child>-%pid ]-target-%pid ]-EntityId
                  ELSE <child>-%tmp-ParentId ).
      ENDLOOP.

      " Assign child keys
      LOOP AT mapped-child INTO DATA(mapped_child) GROUP BY mapped_child-ParentId.
        SELECT MAX( child_id ) FROM ztable_child
          WHERE parent_id = @mapped_child-ParentId
          INTO @DATA(max_child_id).

        LOOP AT GROUP mapped_child ASSIGNING <child>.
          max_child_id += 10.
          <child>-ChildId = max_child_id.
        ENDLOOP.
      ENDLOOP.
    ENDIF.
  ENDMETHOD.
ENDCLASS.
```

## 2. Early Numbering

**When to use:** Primary keys assigned immediately after CREATE request

### BDEF Definition
```abap
define behavior for ZR_ENTITY
persistent table ztable
early numbering
{
  // other definitions
}
```

### Implementation (FOR NUMBERING method in Handler Class)
```abap
CLASS lhc_entity DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS earlynumbering_create FOR NUMBERING
      IMPORTING entities FOR CREATE entity.
ENDCLASS.

CLASS lhc_entity IMPLEMENTATION.
  METHOD earlynumbering_create.
    DATA entity_id_max TYPE entity_id_type.

    " Get number range
    TRY.
        cl_numberrange_runtime=>number_get(
          EXPORTING
            nr_range_nr = '01'
            object = 'ZOBJECT'
            quantity = CONV #( lines( entities ) )
          IMPORTING
            number = DATA(number_range_key)
            returned_quantity = DATA(returned_quantity)
        ).
      CATCH cx_number_ranges.
        " Handle error
    ENDTRY.

    " Assign numbers immediately
    entity_id_max = number_range_key - returned_quantity.

    LOOP AT entities ASSIGNING FIELD-SYMBOL(<entity>).
      entity_id_max += 1.

      APPEND VALUE #(
        %cid = <entity>-%cid
        entity_id = entity_id_max
      ) TO mapped-entity.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

## 3. Side Effects

**Purpose:** Automatically refresh UI fields when data changes

### BDEF Definition
```abap
define behavior for ZR_ENTITY
{
  // Refresh fields when specific field changes
  side effects
  {
    field Quantity affects field TotalAmount;
    field Price affects field TotalAmount;

    // Refresh all fields of association
    field CustomerId affects entity _Customer;

    // Refresh specific associated field
    field StatusCode affects field $self.StatusText;

    // Multiple source fields
    field ( StartDate, EndDate ) affects field Duration;
  }
}
```

### Common Patterns

```abap
side effects
{
  // Field → Field
  field Discount affects field FinalPrice;

  // Field → Multiple Fields
  field Currency affects field ( Amount, TaxAmount, TotalAmount );

  // Field → Self (calculated field)
  field Amount affects field $self.AmountWithTax;

  // Field → Association
  field PartnerId affects entity _Partner;

  // Determination → Fields
  determine action setDefaults executed affects field ( Status, Priority );

  // Action → All fields
  action approve affects entity _self;
}
```

## 4. Business Events

**Purpose:** Publish events when business state changes

### BDEF Definition
```abap
define behavior for ZR_ENTITY
{
  event TravelAccepted parameter ZD_TravelAcceptedParams;
  event TravelRejected parameter ZD_TravelRejectedParams;
}
```

### Event Parameter Structure (Abstract Entity)
```cds
@EndUserText.label: 'Travel Accepted Event Parameters'
define abstract entity ZD_TravelAcceptedParams
{
  TravelId : /dmo/travel_id;
  AcceptedBy : abp_creation_user;
  AcceptedAt : abp_creation_tstmpl;
}
```

### Raise Event in Behavior Pool
```abap
METHOD acceptTravel.
  " Read entities
  READ ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      ALL FIELDS
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_travels).

  " Update status
  MODIFY ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      UPDATE FIELDS ( status )
      WITH VALUE #(
        FOR ls_travel IN lt_travels (
          %tky = ls_travel-%tky
          status = 'A' "Accepted
        )
      ).

  " Raise business event
  RAISE ENTITY EVENT zr_travel~TravelAccepted
    FROM VALUE #(
      FOR ls_travel IN lt_travels (
        %key = ls_travel-%key
        %param = VALUE #(
          TravelId = ls_travel-TravelId
          AcceptedBy = sy-uname
          AcceptedAt = cl_abap_context_info=>get_system_time( )
        )
      )
    ).

  " Return result
  result = VALUE #(
    FOR ls_travel IN lt_travels (
      %tky = ls_travel-%tky
      %param = ls_travel
    )
  ).
ENDMETHOD.
```

## 5. Dynamic Feature Control

**Purpose:** Control field properties and operation availability at runtime

### BDEF Definition
```abap
define behavior for ZR_ENTITY
{
  field ( readonly : update ) EntityId, CreatedAt, CreatedBy;
  field ( mandatory : create ) Name, Type;

  // Dynamic control
  field ( features : instance ) Amount, Currency;

  update ( features : instance );
  delete ( features : instance );

  action accept ( features : instance );
}
```

### Implementation (FOR FEATURES method)
```abap
CLASS lhc_entity DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS get_instance_features FOR INSTANCE FEATURES
      IMPORTING keys REQUEST requested_features FOR entity RESULT result.
ENDCLASS.

CLASS lhc_entity IMPLEMENTATION.
  METHOD get_instance_features.
    " Read entities
    READ ENTITIES OF zr_entity IN LOCAL MODE
      ENTITY entity
        FIELDS ( Status IsSystemRecord )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_entities).

    result = VALUE #(
      FOR ls_entity IN lt_entities (
        %tky = ls_entity-%tky

        " Control UPDATE operation
        %update = COND #(
          WHEN ls_entity-Status = 'X' " Cancelled
            THEN if_abap_behv=>fc-o-disabled
          WHEN ls_entity-IsSystemRecord = abap_true
            THEN if_abap_behv=>fc-o-disabled
          ELSE if_abap_behv=>fc-o-enabled
        )

        " Control DELETE operation
        %delete = COND #(
          WHEN ls_entity-IsSystemRecord = abap_true
            THEN if_abap_behv=>fc-o-disabled
          ELSE if_abap_behv=>fc-o-enabled
        )

        " Control fields
        %field-Amount = COND #(
          WHEN ls_entity-Status = 'A' " Approved
            THEN if_abap_behv=>fc-f-read_only
          ELSE if_abap_behv=>fc-f-unrestricted
        )

        " Control actions
        %action-accept = COND #(
          WHEN ls_entity-Status = 'A' " Already approved
            THEN if_abap_behv=>fc-o-disabled
          WHEN ls_entity-Status = 'X' " Cancelled
            THEN if_abap_behv=>fc-o-disabled
          ELSE if_abap_behv=>fc-o-enabled
        )
      )
    ).
  ENDMETHOD.
ENDCLASS.
```

### Feature Control Constants
```abap
" Operations
if_abap_behv=>fc-o-enabled    " Operation enabled
if_abap_behv=>fc-o-disabled   " Operation disabled (hidden)

" Fields
if_abap_behv=>fc-f-unrestricted  " Field editable
if_abap_behv=>fc-f-read_only     " Field read-only
if_abap_behv=>fc-f-mandatory     " Field mandatory
```

## 6. Virtual Elements

**Purpose:** Display calculated fields without database persistence

### CDS View with Virtual Element
```cds
define view entity ZR_ENTITY
  as select from ztable
{
  key entity_id as EntityId,
      amount as Amount,
      currency as Currency,

      // Virtual element (not in database)
      @ObjectModel.virtualElement: true
      @ObjectModel.virtualElementCalculatedBy: 'ABAP:ZCL_VIRTUAL_CALC'
      cast( 0 as abap.dec(15,2) ) as AmountInEur,

      @ObjectModel.virtualElement: true
      @ObjectModel.virtualElementCalculatedBy: 'ABAP:ZCL_VIRTUAL_CALC'
      cast( '' as abap.char(10) ) as ExchangeRate
}
```

### Virtual Element Calculator Class
```abap
CLASS zcl_virtual_calc DEFINITION PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_sadl_exit_calc_element_read.
ENDCLASS.

CLASS zcl_virtual_calc IMPLEMENTATION.
  METHOD if_sadl_exit_calc_element_read~calculate.
    DATA lt_original_data TYPE STANDARD TABLE OF zr_entity WITH DEFAULT KEY.

    " Get original data
    lt_original_data = CORRESPONDING #( it_original_data ).

    LOOP AT lt_original_data ASSIGNING FIELD-SYMBOL(<data>).
      " Calculate virtual elements
      IF <data>-Currency <> 'EUR'.
        " Get exchange rate
        DATA(lv_rate) = get_exchange_rate(
          from_currency = <data>-Currency
          to_currency = 'EUR'
        ).

        <data>-AmountInEur = <data>-Amount * lv_rate.
        <data>-ExchangeRate = lv_rate.
      ELSE.
        <data>-AmountInEur = <data>-Amount.
        <data>-ExchangeRate = 1.
      ENDIF.
    ENDLOOP.

    " Return calculated data
    ct_calculated_data = CORRESPONDING #( lt_original_data ).
  ENDMETHOD.
ENDCLASS.
```

## 7. Additional Save

**Purpose:** Add custom logic during SAVE sequence

### BDEF Definition
```abap
managed with additional save implementation in class zbp_entity unique;

define behavior for ZR_ENTITY
{
  // behavior definition
}
```

### Implementation (Saver Methods)
```abap
CLASS lsc_entity DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
    METHODS cleanup_finalize REDEFINITION.
ENDCLASS.

CLASS lsc_entity IMPLEMENTATION.
  METHOD save_modified.
    " Additional save logic
    IF create-entity IS NOT INITIAL.
      " Handle created entities
      " e.g., send notification, update external system
    ENDIF.

    IF update-entity IS NOT INITIAL.
      " Handle updated entities
    ENDIF.

    IF delete-entity IS NOT INITIAL.
      " Handle deleted entities
    ENDIF.

    " Call custom save logic
    DATA(lv_result) = call_external_system( ).

    IF lv_result-is_success = abap_false.
      " Report error
      reported-entity = VALUE #(
        FOR key IN create-entity (
          %tky = key-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = '외부 시스템 저장 실패'
          )
        )
      ).
    ENDIF.
  ENDMETHOD.

  METHOD cleanup_finalize.
    " Cleanup after save (success or failure)
    " e.g., close connections, clear buffers
  ENDMETHOD.
ENDCLASS.
```

## 8. Determinations with Timing

### On Modify (Before Save)
```abap
determination setDefaultValues on modify
{
  create;
}
```

### On Save (During Save Sequence)
```abap
determination checkDuplicates on save
{
  create;
  update;
}
```

## 9. Validations with Timing

### On Save (Before Commit)
```abap
validation validateRequired on save
{
  field Field1;
  create;
  update;
}
```

## 10. Functions (Read-Only Operations)

### BDEF Definition
```abap
function calculateDiscount result [1] $self parameter ZD_DiscountParams;
```

### Implementation
```abap
METHOD calculateDiscount.
  " Read entities
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( Amount )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Calculate and return
  result = VALUE #(
    FOR ls_entity IN lt_entities (
      %tky = ls_entity-%tky
      %param = VALUE #(
        Amount = ls_entity-Amount
        Discount = ls_entity-Amount * keys[ %tky = ls_entity-%tky ]-%param-DiscountRate / 100
        FinalAmount = ls_entity-Amount * ( 1 - keys[ %tky = ls_entity-%tky ]-%param-DiscountRate / 100 )
      )
    )
  ).
ENDMETHOD.
```

## Important Notes

- **Late Numbering**: Use for most greenfield scenarios, keys assigned at save
- **Early Numbering**: Use when consumer needs key immediately
- **Side Effects**: Minimize to avoid performance issues
- **Business Events**: Use for loose coupling between systems
- **Dynamic Feature Control**: Control access based on instance state
- **Virtual Elements**: For calculated fields, avoid database persistence
- **Additional Save**: Use sparingly, can impact performance

## Reference

Based on:
- `abap-platform-rap110/exercises/ex04` (Late Numbering)
- `abap-platform-rap110/exercises/ex09` (Side Effects)
- `abap-platform-rap110/exercises/ex11` (Business Events)
- `abap-platform-rap110/exercises/ex12` (Dynamic Feature Control)
