---
name: SAP Behavior Implementation
description: Generate SAP RAP Behavior Definitions and implementations with Validations, Determinations, and Actions. Use when implementing business logic for RAP entities or when user asks to add validations, determinations, or actions.
---

# SAP Behavior Implementation Skill

This skill helps generate SAP RAP Behavior Definitions and their implementations following SAP best practices.

## When to Use

- User asks to create Behavior Definition for an entity
- User wants to add Validations, Determinations, or Actions
- User needs to implement business logic in RAP
- User asks for managed or unmanaged behavior implementation

## Behavior Definition Structure

### Managed Implementation (with Draft)
```abap
managed implementation in class zbp_r_[entity] unique;
strict ( 2 );
with draft;

define behavior for ZR_[ENTITY] alias [Entity]
persistent table [TABLE_NAME]
draft table [DRAFT_TABLE]
lock master total etag last_changed_at
authorization master ( instance )
etag master local_last_changed_at
{
  // Standard operations
  create;
  update;
  delete;

  // Draft operations
  draft action Edit;
  draft action Activate;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  // Field properties
  field ( readonly )
    created_by,
    created_at,
    last_changed_by,
    last_changed_at,
    local_last_changed_at;

  field ( mandatory )
    field1,
    field2;

  // Validations
  validation validateField1 on save
  {
    field field1;
    create;
    update;
  }

  // Determinations
  determination setDefaultValues on modify
  {
    create;
  }

  // Actions
  action ( features : instance ) setActive result [1] $self;

  // Associations
  association _Child { create; with draft; }

  // Mapping
  mapping for [TABLE_NAME]
  {
    field1 = field1;
    field2 = field2;
  }
}
```

## Implementation Components

### 1. Validations

**Definition in BDEF:**
```abap
validation validateFieldName on save
{
  field field_name;
  create;
  update;
}
```

**Implementation in Behavior Pool:**
```abap
METHOD validateFieldName.
  " Read entities
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field_name )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  LOOP AT lt_entities INTO DATA(ls_entity).
    " Validation logic
    IF ls_entity-field_name IS INITIAL.
      " Report error
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %state_area = 'VALIDATE_FIELD'
      ) TO reported-entity.

      APPEND VALUE #(
        %tky = ls_entity-%tky
        %state_area = 'VALIDATE_FIELD'
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '필드명은 필수입니다.'
        )
        %element-field_name = if_abap_behv=>mk-on
      ) TO reported-entity.

      APPEND VALUE #(
        %tky = ls_entity-%tky
        %state_area = 'VALIDATE_FIELD'
      ) TO failed-entity.
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

### 2. Determinations

**Definition in BDEF:**
```abap
determination setDefaultValues on modify
{
  create;
}
```

**Implementation in Behavior Pool:**
```abap
METHOD setDefaultValues.
  " Read entities
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field1 field2 )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Remove entities where values are already set
  DELETE lt_entities WHERE field1 IS NOT INITIAL.
  CHECK lt_entities IS NOT INITIAL.

  " Set default values
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( field1 field2 )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          field1 = 'DEFAULT_VALUE'
          field2 = abap_true
        )
      )
    REPORTED DATA(update_reported).

  " Set the changing parameter
  reported = CORRESPONDING #( DEEP update_reported ).
ENDMETHOD.
```

### Draft Determine Action Prepare
When using draft, validations and determinations must be executed before activation:

**Definition in BDEF:**
```abap
draft determine action Prepare
{
  validation validateField1;
  validation validateField2;
  determination setDefaultValues;
}
```

### 3. Actions

#### A. Simple Action (No Parameter)
**Definition in BDEF:**
```abap
action setActive result [1] $self;
```

**Implementation in Behavior Pool:**
```abap
METHOD setActive.
  " Modify entities
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( is_active )
      WITH VALUE #(
        FOR key IN keys (
          %tky = key-%tky
          is_active = abap_true
        )
      )
    FAILED failed
    REPORTED reported.

  " Read changed data for action result
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      ALL FIELDS WITH
      CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Set the action result parameter
  result = VALUE #(
    FOR ls_entity IN lt_entities (
      %tky = ls_entity-%tky
      %param = ls_entity
    )
  ).
ENDMETHOD.
```

#### B. Action with Parameter
**Abstract Entity for Parameter:**
```cds
@EndUserText.label: 'Discount Parameters'
define abstract entity ZD_DiscountParams
{
  discount_percent : abap.int1;
}
```

**Definition in BDEF:**
```abap
action deductDiscount parameter ZD_DiscountParams result [1] $self;
```

**Implementation in Behavior Pool:**
```abap
METHOD deductDiscount.
  DATA travels_for_update TYPE TABLE FOR UPDATE zr_travel.
  DATA(keys_with_valid_discount) = keys.

  " Check and handle invalid discount values
  LOOP AT keys_with_valid_discount ASSIGNING FIELD-SYMBOL(<key>)
    WHERE %param-discount_percent IS INITIAL
       OR %param-discount_percent > 100
       OR %param-discount_percent <= 0.

    " Report invalid discount value
    APPEND VALUE #( %tky = <key>-%tky ) TO failed-travel.
    APPEND VALUE #(
      %tky = <key>-%tky
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text = '할인율은 0보다 크고 100 이하여야 합니다.'
      )
      %element-TotalPrice = if_abap_behv=>mk-on
      %op-%action-deductDiscount = if_abap_behv=>mk-on
    ) TO reported-travel.

    " Remove invalid entry
    DELETE keys_with_valid_discount.
  ENDLOOP.

  " Check valid discount values exist
  CHECK keys_with_valid_discount IS NOT INITIAL.

  " Read relevant travel instance data
  READ ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      FIELDS ( BookingFee )
      WITH CORRESPONDING #( keys_with_valid_discount )
    RESULT DATA(lt_travels).

  LOOP AT lt_travels ASSIGNING FIELD-SYMBOL(<travel>).
    DATA(discount_percent) =
      keys_with_valid_discount[ KEY draft %tky = <travel>-%tky ]-%param-discount_percent.
    DATA(percentage) = discount_percent / 100.
    DATA(reduced_fee) = <travel>-BookingFee * ( 1 - percentage ).

    APPEND VALUE #(
      %tky = <travel>-%tky
      BookingFee = reduced_fee
    ) TO travels_for_update.
  ENDLOOP.

  " Update data with reduced fee
  MODIFY ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      UPDATE FIELDS ( BookingFee )
      WITH travels_for_update.

  " Read changed data for action result
  READ ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      ALL FIELDS WITH CORRESPONDING #( lt_travels )
    RESULT DATA(lt_travels_with_discount).

  " Set action result
  result = VALUE #(
    FOR travel IN lt_travels_with_discount (
      %tky = travel-%tky
      %param = travel
    )
  ).
ENDMETHOD.
```

#### C. Factory Action (Copy Instance)
**Definition in BDEF:**
```abap
factory action copyTravel [1];
```

**Implementation in Behavior Pool:**
```abap
METHOD copyTravel.
  DATA travels TYPE TABLE FOR CREATE zr_travel\\travel.

  " Remove travel instances with initial %cid
  READ TABLE keys WITH KEY %cid = '' INTO DATA(key_with_initial_cid).
  ASSERT key_with_initial_cid IS INITIAL.

  " Read the data from the travel instances to be copied
  READ ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_travel_read)
    FAILED failed.

  LOOP AT lt_travel_read ASSIGNING FIELD-SYMBOL(<travel>).
    " Fill in travel container for creating new travel instance
    APPEND VALUE #(
      %cid = keys[ KEY entity %key = <travel>-%key ]-%cid
      %is_draft = keys[ KEY entity %key = <travel>-%key ]-%param-%is_draft
      %data = CORRESPONDING #( <travel> EXCEPT TravelID )
    ) TO travels ASSIGNING FIELD-SYMBOL(<new_travel>).

    " Adjust the copied travel instance data
    <new_travel>-BeginDate = cl_abap_context_info=>get_system_date( ).
    <new_travel>-EndDate = cl_abap_context_info=>get_system_date( ) + 30.
    <new_travel>-OverallStatus = 'O'. "Open
  ENDLOOP.

  " Create new BO instance
  MODIFY ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY travel
      CREATE FIELDS ( AgencyID CustomerID BeginDate EndDate
                      BookingFee TotalPrice CurrencyCode
                      OverallStatus Description )
        WITH travels
    MAPPED DATA(mapped_create).

  " Set the new BO instances
  mapped-travel = mapped_create-travel.
ENDMETHOD.
```

## Common Validation Patterns

### 1. Required Field Validation
```abap
IF ls_entity-field_name IS INITIAL.
  APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text = '필드는 필수입니다.'
    )
    %element-field_name = if_abap_behv=>mk-on
  ) TO reported-entity.
ENDIF.
```

### 2. Duplicate Check Validation
```abap
SELECT FROM ztable
  FIELDS field1, field2
  WHERE field1 = @ls_entity-field1
    AND field2 = @ls_entity-field2
  INTO @DATA(ls_duplicate).
ENDSELECT.

IF sy-subrc = 0.
  " Duplicate found
  APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text = '중복된 값이 존재합니다.'
    )
  ) TO reported-entity.
ENDIF.
```

### 3. System Code Protection
```abap
IF ls_entity-is_system = abap_true.
  APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text = '시스템 코드는 삭제할 수 없습니다.'
    )
  ) TO reported-entity.
ENDIF.
```

### 4. Foreign Key Validation
```abap
SELECT SINGLE FROM zi_parent
  FIELDS id
  WHERE id = @ls_entity-parent_id
  INTO @DATA(lv_parent_id).

IF sy-subrc <> 0.
  APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-error
      text = '존재하지 않는 상위 코드입니다.'
    )
    %element-parent_id = if_abap_behv=>mk-on
  ) TO reported-entity.
ENDIF.
```

## Common Determination Patterns

### 1. Set Default Values on Create
```abap
field1 = COND #( WHEN ls_entity-field1 IS INITIAL
                THEN 'DEFAULT'
                ELSE ls_entity-field1 )
```

### 2. Auto-numbering
```abap
TRY.
    cl_numberrange_runtime=>number_get(
      EXPORTING
        nr_range_nr = '01'
        object = 'Z_ENTITY'
      IMPORTING
        number = DATA(lv_number)
    ).
    field_id = lv_number.
  CATCH cx_number_ranges INTO DATA(lx_error).
    " Handle error
ENDTRY.
```

### 3. Calculate Derived Fields
```abap
total_amount = line_amount * quantity.
```

### 4. Update Current Flag
```abap
" Reset all other records
UPDATE ztable
  SET is_current = abap_false
  WHERE is_current = abap_true.

" Set current record
is_current = abap_true.
```

## Behavior Implementation Class Structure

```abap
CLASS lhc_entity DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    " Validations
    METHODS validateField1 FOR VALIDATE ON SAVE
      IMPORTING keys FOR entity~validateField1.

    " Determinations
    METHODS setDefaultValues FOR DETERMINE ON MODIFY
      IMPORTING keys FOR entity~setDefaultValues.

    " Actions
    METHODS setActive FOR MODIFY
      IMPORTING keys FOR ACTION entity~setActive RESULT result.
ENDCLASS.

CLASS lhc_entity IMPLEMENTATION.
  " Method implementations here
ENDCLASS.
```

## Error Message Best Practices

### 1. Use Korean Messages
```abap
text = '필드는 필수입니다.'
text = '중복된 값이 존재합니다.'
text = '시스템 코드는 삭제할 수 없습니다.'
```

### 2. Mark Specific Fields
```abap
%element-field_name = if_abap_behv=>mk-on
```

### 3. Use Appropriate Severity
```abap
severity = if_abap_behv_message=>severity-error    " Error (blocks save)
severity = if_abap_behv_message=>severity-warning  " Warning (allows save)
severity = if_abap_behv_message=>severity-information  " Info
```

## Output Format

When generating behavior implementation:
1. Create `.bdef` file for Behavior Definition
2. Create `.clas.locals_imp.abap` for implementation
3. Organize methods by type: Validations, Determinations, Actions
4. Add Korean comments and messages
5. Follow SAP naming conventions

## Example Usage

User: "Add validation to check if CodeGroup is not empty for ZR_EACODE"

Assistant should:
1. Add validation definition to zr_eacode.bdef
2. Implement validateCodeGroup method in zbp_r_eacode.clas.locals_imp.abap
3. Use Korean error messages
4. Mark the CodeGroup field in error

## Important Notes

- Always use `IN LOCAL MODE` for READ/MODIFY ENTITIES
- Report errors to both `failed` and `reported` tables
- Use `%tky` for entity keys in operations
- Use Korean for all user-facing messages
- Follow strict(2) syntax rules
- Handle draft operations for managed scenarios
