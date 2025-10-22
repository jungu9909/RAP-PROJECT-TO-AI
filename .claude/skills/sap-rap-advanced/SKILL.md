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
define behavior for ZR_TRAVEL
persistent table ztravel
draft table ztravel_d
early numbering
lock master total etag last_changed_at
{
  create;
  update;
  delete;

  field ( readonly ) TravelID;

  // other definitions
}
```

### Implementation (FOR NUMBERING method in Handler Class)

**Key Implementation Steps from RAP100:**
1. Ensure Travel ID is not set yet (idempotent - must be checked when BO is draft-enabled)
2. Remove entries with existing Travel ID
3. Use Number Range API or manual max selection
4. Handle draft table max values

```abap
CLASS lhc_travel DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS earlynumbering_create FOR NUMBERING
      IMPORTING entities FOR CREATE travel.
ENDCLASS.

CLASS lhc_travel IMPLEMENTATION.
  METHOD earlynumbering_create.
    DATA:
      entity           TYPE STRUCTURE FOR CREATE zr_travel,
      travel_id_max    TYPE /dmo/travel_id,
      " Change to abap_false if you get ABAP Runtime error 'BEHAVIOR_ILLEGAL_STATEMENT'
      use_number_range TYPE abap_bool VALUE abap_true.

    " Ensure Travel ID is not set yet (idempotent) - must be checked when BO is draft-enabled
    LOOP AT entities INTO entity WHERE TravelID IS NOT INITIAL.
      APPEND CORRESPONDING #( entity ) TO mapped-travel.
    ENDLOOP.

    DATA(entities_wo_travelid) = entities.
    " Remove the entries with an existing Travel ID
    DELETE entities_wo_travelid WHERE TravelID IS NOT INITIAL.

    IF use_number_range = abap_true.
      " Get numbers from number range
      TRY.
          cl_numberrange_runtime=>number_get(
            EXPORTING
              nr_range_nr       = '01'
              object            = '/DMO/TRV_M'
              quantity          = CONV #( lines( entities_wo_travelid ) )
            IMPORTING
              number            = DATA(number_range_key)
              returncode        = DATA(number_range_return_code)
              returned_quantity = DATA(number_range_returned_quantity)
          ).
        CATCH cx_number_ranges INTO DATA(lx_number_ranges).
          LOOP AT entities_wo_travelid INTO entity.
            APPEND VALUE #(
              %cid      = entity-%cid
              %key      = entity-%key
              %is_draft = entity-%is_draft
              %msg      = lx_number_ranges
            ) TO reported-travel.
            APPEND VALUE #(
              %cid      = entity-%cid
              %key      = entity-%key
              %is_draft = entity-%is_draft
            ) TO failed-travel.
          ENDLOOP.
          EXIT.
      ENDTRY.

      " Determine the first free travel ID from the number range
      travel_id_max = number_range_key - number_range_returned_quantity.
    ELSE.
      " Determine the first free travel ID without number range
      " Get max travel ID from active table
      SELECT SINGLE FROM ztravel
        FIELDS MAX( travel_id ) AS travelID
        INTO @travel_id_max.

      " Get max travel ID from draft table
      SELECT SINGLE FROM ztravel_d
        FIELDS MAX( travelid )
        INTO @DATA(max_travelid_draft).

      IF max_travelid_draft > travel_id_max.
        travel_id_max = max_travelid_draft.
      ENDIF.
    ENDIF.

    " Set Travel ID for new instances w/o ID
    LOOP AT entities_wo_travelid INTO entity.
      travel_id_max += 1.
      entity-TravelID = travel_id_max.

      APPEND VALUE #(
        %cid      = entity-%cid
        %key      = entity-%key
        %is_draft = entity-%is_draft
      ) TO mapped-travel.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

### Field Control for Early Numbering

```abap
" Make ID readonly - it will be set by early numbering
field ( readonly ) TravelID;

" Or make it readonly only on update (allow external ID on create)
field ( readonly : update ) TravelID;
```

## 3. Side Effects

**Purpose:** Automatically refresh UI fields when data changes in draft-enabled BOs

**Key Concepts (from RAP110 Ex9):**
- Triggers recalculation of data, permissions, or messages
- Works with draft-enabled BOs
- Can be defined in base BO or projection layer
- Projection layer required for virtual elements

### Base BO Layer: Side Effects for Database Fields

#### Pattern 1: Field → Field (Same Entity)
```abap
define behavior for ZR_TRAVEL
{
  side effects
  {
    field BookingFee affects field TotalPrice;
    field CurrencyCode affects field TotalPrice;
  }
}
```

#### Pattern 2: Field → Target Entity Field
```abap
define behavior for ZR_BOOKING
{
  // Child entity affecting parent entity field
  side effects
  {
    field FlightPrice affects field _Travel.TotalPrice;
    field CurrencyCode affects field _Travel.TotalPrice;
  }
}
```

#### Pattern 3: Determine Action → Messages
```abap
define behavior for ZR_TRAVEL
{
  side effects
  {
    // Execute validation when dates change, reload messages
    determine action checkDates executed on field BeginDate, field EndDate affects messages;
  }
}
```

**Explanation:**
- `determine action checkDates`: Defined action that performs validation
- `executed on field BeginDate, field EndDate`: Trigger fields
- `affects messages`: Reload messages after execution

### Projection Layer: Side Effects for Virtual Elements

**Important:** Side effects for virtual elements MUST be defined in projection layer!

#### Step 1: Expose Base Side Effects in Projection
```abap
projection;
strict ( 2 );

define behavior for ZC_TRAVEL
{
  use create;
  use update;
  use delete;

  use draft;
  use side effects;  // <-- Expose base side effects
}
```

#### Step 2: Define Side Effects for Virtual Elements
```abap
define behavior for ZC_BOOKING
{
  use create;
  use update;
  use delete;

  // Side effects for virtual elements (projection layer only)
  side effects
  {
    field BookingDate affects field DaysToFlightIndicator,
                                field InitialDaysToFlight,
                                field RemainingDaysToFlight;

    field FlightDate affects field DaysToFlightIndicator,
                               field InitialDaysToFlight,
                               field RemainingDaysToFlight;

    field ConnectionID affects field DaysToFlightIndicator,
                                 field InitialDaysToFlight,
                                 field RemainingDaysToFlight;

    field CarrierID affects field DaysToFlightIndicator,
                              field InitialDaysToFlight,
                              field RemainingDaysToFlight;
  }
}
```

### Complete Example (RAP110 Pattern)

#### Base Behavior Definition (ZR_TRAVEL)
```abap
managed implementation in class zbp_r_travel unique;
strict ( 2 );
with draft;

define behavior for ZR_TRAVEL alias Travel
{
  create;
  update;
  delete;

  association _Booking { create; with draft; }

  // Side effects in base layer
  side effects
  {
    // Recalculate total price when fee or currency changes
    field BookingFee affects field TotalPrice;
    field CurrencyCode affects field TotalPrice;

    // Validate dates and reload messages
    determine action checkDates executed on field BeginDate, field EndDate affects messages;
  }
}

define behavior for ZR_BOOKING alias Booking
{
  update;
  delete;

  association _Travel;

  // Child affecting parent
  side effects
  {
    field FlightPrice affects field _Travel.TotalPrice;
    field CurrencyCode affects field _Travel.TotalPrice;
  }
}
```

#### Behavior Projection (ZC_TRAVEL)
```abap
projection;
strict ( 2 );

define behavior for ZC_TRAVEL alias Travel
{
  use create;
  use update;
  use delete;

  use association _Booking { create; with draft; }

  use draft;
  use side effects;  // Expose base side effects
}

define behavior for ZC_BOOKING alias Booking
{
  use update;
  use delete;

  use association _Travel;

  // Side effects for virtual elements (projection layer only!)
  side effects
  {
    field BookingDate affects field DaysToFlightIndicator,
                                field InitialDaysToFlight,
                                field RemainingDaysToFlight;

    field FlightDate affects field DaysToFlightIndicator,
                               field InitialDaysToFlight,
                               field RemainingDaysToFlight;

    field ConnectionID affects field DaysToFlightIndicator,
                                 field InitialDaysToFlight,
                                 field RemainingDaysToFlight;

    field CarrierID affects field DaysToFlightIndicator,
                              field InitialDaysToFlight,
                              field RemainingDaysToFlight;
  }
}
```

### All Side Effects Patterns

```abap
side effects
{
  // 1. Field → Field (same entity)
  field Discount affects field FinalPrice;

  // 2. Field → Multiple Fields
  field Currency affects field ( Amount, TaxAmount, TotalPrice );

  // 3. Field → Self (calculated field)
  field Amount affects field $self.AmountWithTax;

  // 4. Field → Association (all fields)
  field PartnerId affects entity _Partner;

  // 5. Field → Target Entity Field (child → parent)
  field LineAmount affects field _Order.TotalAmount;

  // 6. Multiple Fields → Field
  field ( StartDate, EndDate ) affects field Duration;

  // 7. Determine Action → Fields
  determine action setDefaults executed on field Type affects field ( Status, Priority );

  // 8. Determine Action → Messages
  determine action validateData executed on field Field1, field Field2 affects messages;

  // 9. Action → All fields
  action approve affects entity _self;

  // 10. Action → Specific fields
  action calculate affects field Amount, field Total;
}
```

### Best Practices

✅ **Do:**
- Define side effects for calculated fields
- Use determine actions for validations
- Define virtual element side effects in projection
- Use `use side effects;` in projection to expose base

⚠️ **Don't:**
- Over-use side effects (performance impact)
- Define virtual element side effects in base layer
- Forget `use side effects;` in projection
- Create circular dependencies

### Performance Considerations

- Each side effect triggers a backend round-trip
- Minimize number of side effects
- Group related field changes
- Use determine actions for complex logic

## 4. Business Events

**Purpose:** Publish events when business state changes for event-driven architecture

**Key Concepts (from RAP110 Ex11):**
- RAP BO can act as **event provider** or **event consumer**
- Events can be consumed **locally** (same system) or **remotely** (via SAP Event Mesh)
- Events are raised in **save sequence** (additional save required)
- Events enable **loose coupling** between systems

### Step 1: Define Event Parameter (Abstract Entity)

**With Parameter:**
```cds
@EndUserText.label: 'Travel Accepted Event Parameters'
define abstract entity ZD_TravelAcceptedParams
{
  travel_id      : /dmo/travel_id;
  agency_id      : /dmo/agency_id;
  customer_id    : /dmo/customer_id;
  overall_status : /dmo/overall_status;
  description    : /dmo/description;
  total_price    : /dmo/total_price;
  currency_code  : /dmo/currency_code;
  begin_date     : /dmo/begin_date;
  end_date       : /dmo/end_date;
  email_address  : /dmo/email_address;
}
```

**Without Parameter:** No abstract entity needed

### Step 2: Define Events in BDEF

```abap
managed implementation in class zbp_r_travel unique;
strict ( 2 );
with draft;
late numbering;
with additional save with full data  // Required for events!

define behavior for ZR_TRAVEL alias Travel
persistent table ztravel
draft table ztravel_d
lock master total etag last_changed_at
{
  create;
  update;
  delete;

  // Business events
  event travel_accepted parameter ZD_TravelAcceptedParams;  // With parameter
  event travel_rejected;                                     // Without parameter
}
```

**Important:**
- Use `with additional save` to enable event raising in save sequence
- Use `with full data` to access all entity data without reading

### Step 3: Raise Events in save_modified (Saver Class)

```abap
CLASS lsc_travel DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    CONSTANTS:
      BEGIN OF travel_status,
        open     TYPE c LENGTH 1 VALUE 'O',
        accepted TYPE c LENGTH 1 VALUE 'A',
        rejected TYPE c LENGTH 1 VALUE 'X',
      END OF travel_status.

    METHODS save_modified REDEFINITION.
ENDCLASS.

CLASS lsc_travel IMPLEMENTATION.
  METHOD save_modified.
    " Raise events only for accepted/rejected travels
    IF update IS NOT INITIAL.

      " Event WITH parameter
      RAISE ENTITY EVENT zr_travel~travel_accepted
        FROM VALUE #(
          FOR travel IN update-travel
          WHERE ( %control-OverallStatus EQ if_abap_behv=>mk-on AND
                  OverallStatus          EQ travel_status-accepted )
            " Transfer information via parameter
            ( %key           = travel-%key
              travel_id      = travel-TravelID
              agency_id      = travel-AgencyID
              customer_id    = travel-CustomerID
              overall_status = travel-OverallStatus
              description    = travel-Description
              total_price    = travel-TotalPrice
              currency_code  = travel-CurrencyCode
              begin_date     = travel-BeginDate
              end_date       = travel-EndDate
            )
        ).

      " Event WITHOUT parameter
      RAISE ENTITY EVENT zr_travel~travel_rejected
        FROM VALUE #(
          FOR travel IN update-travel
          WHERE ( %control-OverallStatus EQ if_abap_behv=>mk-on AND
                  OverallStatus          EQ travel_status-rejected )
            " Only key information
            ( %key = travel-%key )
        ).

    ENDIF.
  ENDMETHOD.
ENDCLASS.
```

### Step 4: Local Event Consumption (Same System)

#### 4.1 Create Database Table for Event Data
```abap
@EndUserText.label : 'Travel Event Data'
@AbapCatalog.tableCategory : #TRANSPARENT
define table zrap110_etrav### {
  key client     : abap.clnt not null;
  key uuid       : sysuuid_x16 not null;
  travel_id      : /dmo/travel_id not null;
  agency_id      : /dmo/agency_id;
  customer_id    : /dmo/customer_id;
  event_name     : /dmo/description;
  overall_status : /dmo/overall_status;
  created_at     : abap.utclong;
}
```

#### 4.2 Create Event Handler Class
```abap
CLASS zcl_travel_event_handler DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC
  FOR EVENTS OF zr_travel.  " <-- Event handler designation

  PUBLIC SECTION.
  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.

CLASS zcl_travel_event_handler IMPLEMENTATION.
ENDCLASS.
```

#### 4.3 Implement Local Event Handler (Local Types)
```abap
CLASS lhe_travel DEFINITION INHERITING FROM cl_abap_behavior_event_handler.
  PRIVATE SECTION.
    CONSTANTS: event_travel_accepted TYPE string VALUE 'TRAVEL_ACCEPTED',
               event_travel_rejected TYPE string VALUE 'TRAVEL_REJECTED'.

    " Event handler methods
    METHODS on_travel_accepted FOR ENTITY EVENT
      IMPORTING travel FOR zr_travel~travel_accepted.

    METHODS on_travel_rejected FOR ENTITY EVENT
      IMPORTING travel FOR zr_travel~travel_rejected.

    " Helper method
    METHODS get_uuid RETURNING VALUE(uuid) TYPE sysuuid_x16.
ENDCLASS.

CLASS lhe_travel IMPLEMENTATION.
  METHOD on_travel_accepted.
    " Close active modify phase before database insert
    cl_abap_tx=>save( ).

    " Process each event instance
    LOOP AT travel ASSIGNING FIELD-SYMBOL(<travel>).
      " Insert event data to database
      INSERT zrap110_etrav###
        FROM @( VALUE #(
          uuid           = get_uuid( )
          travel_id      = <travel>-%param-travel_id
          agency_id      = <travel>-%param-agency_id
          customer_id    = <travel>-%param-customer_id
          event_name     = event_travel_accepted
          overall_status = <travel>-%param-overall_status
          created_at     = cl_abap_context_info=>get_system_time( )
        ) ).
    ENDLOOP.
  ENDMETHOD.

  METHOD on_travel_rejected.
    cl_abap_tx=>save( ).

    " Without parameter - only key information available
    LOOP AT travel ASSIGNING FIELD-SYMBOL(<travel>).
      INSERT zrap110_etrav###
        FROM @( VALUE #(
          uuid       = get_uuid( )
          travel_id  = <travel>-%key-TravelID
          event_name = event_travel_rejected
          created_at = cl_abap_context_info=>get_system_time( )
        ) ).
    ENDLOOP.
  ENDMETHOD.

  METHOD get_uuid.
    TRY.
        uuid = cl_system_uuid=>create_uuid_x16_static( ).
      CATCH cx_uuid_error.
        " Handle error
    ENDTRY.
  ENDMETHOD.
ENDCLASS.
```

### Event Handler Key Points

1. **Inherit from `cl_abap_behavior_event_handler`**
2. **Method signature:** `FOR ENTITY EVENT`
3. **One event per handler method** (but multiple handler classes allowed)
4. **Close modify phase:** Call `cl_abap_tx=>save()` before database operations
5. **Access parameter:** `<travel>-%param-field_name` (with parameter)
6. **Access key only:** `<travel>-%key-KeyField` (without parameter)

### When to Use Business Events

✅ **Use Events for:**
- Cross-system notifications
- Loose coupling between modules
- Asynchronous processing
- Audit trail requirements
- Workflow triggers
- Email notifications

❌ **Don't Use Events for:**
- Synchronous validations
- Direct response needed
- Tight coupling scenarios
- Real-time data exchange

### Local vs Remote Consumption

| Aspect | Local Consumption | Remote Consumption |
|--------|-------------------|-------------------|
| System | Same system | Different system |
| Communication | Direct | SAP Event Mesh |
| Latency | Low | Higher |
| Setup | Simple | Complex (Event Mesh) |
| Use Case | Internal events | Cross-system integration |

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

**Purpose:** Functions are read-only operations that calculate and return values without modifying data.

**Difference from Actions:**
- ✅ Functions: Read-only, no data modification, no commit
- ✅ Actions: Can modify data, participates in transactional context

### BDEF Definition
```abap
define behavior for ZR_BOOKING
{
  // Function - read-only operation
  function calculateFlightPrice result [1] $self;

  // With parameter
  function calculateDiscount result [1] $self parameter ZD_DiscountParams;
}
```

### Function Handler Method Signature
```abap
CLASS lhc_booking DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS calculateFlightPrice FOR READ
      IMPORTING keys FOR FUNCTION booking~calculateFlightPrice RESULT result.
ENDCLASS.
```

### Implementation Example 1: Simple Calculation (RAP110 Ex10)
```abap
METHOD calculateFlightPrice.
  DATA: connection_details TYPE /dmo/connection,
        carrier_attributes TYPE /dmo/carrier.

  " Read booking instances
  READ ENTITIES OF zr_travel IN LOCAL MODE
    ENTITY booking
      FIELDS ( BookingID CarrierID ConnectionID FlightDate )
      WITH CORRESPONDING #( keys )
    RESULT DATA(bookings).

  LOOP AT bookings INTO DATA(booking).
    " Read flight connection details
    SELECT SINGLE FROM /dmo/connection
      FIELDS *
      WHERE carrier_id    = @booking-CarrierID
        AND connection_id = @booking-ConnectionID
      INTO @connection_details.

    " Read carrier attributes
    SELECT SINGLE FROM /dmo/carrier
      FIELDS *
      WHERE carrier_id = @booking-CarrierID
      INTO @carrier_attributes.

    " Calculate flight price (simplified)
    DATA(flight_price) = connection_details-distance * carrier_attributes-currency_code.

    " Return result
    APPEND VALUE #(
      %tky = booking-%tky
      %param = CORRESPONDING #( booking EXCEPT FlightPrice )
    ) TO result.
    result[ lines( result ) ]-%param-FlightPrice = flight_price.
  ENDLOOP.
ENDMETHOD.
```

### Implementation Example 2: With Parameter
```abap
" Abstract entity for parameter
@EndUserText.label: 'Discount Parameters'
define abstract entity ZD_DiscountParams
{
  discount_rate : abap.int1;
}
```

```abap
METHOD calculateDiscount.
  " Read entities
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( Amount CurrencyCode )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Calculate and return (no data modification!)
  result = VALUE #(
    FOR ls_entity IN lt_entities (
      %tky = ls_entity-%tky
      %param = VALUE #(
        Amount = ls_entity-Amount
        CurrencyCode = ls_entity-CurrencyCode
        DiscountRate = keys[ %tky = ls_entity-%tky ]-%param-discount_rate
        Discount = ls_entity-Amount * keys[ %tky = ls_entity-%tky ]-%param-discount_rate / 100
        FinalAmount = ls_entity-Amount * ( 1 - keys[ %tky = ls_entity-%tky ]-%param-discount_rate / 100 )
      )
    )
  ).
ENDMETHOD.
```

### Key Differences: Function vs Action

| Aspect | Function | Action |
|--------|----------|--------|
| Data Modification | ❌ No | ✅ Yes |
| Handler Type | `FOR READ` | `FOR MODIFY` |
| Transaction | Read-only | Transactional |
| Use Case | Calculations, Queries | Updates, State Changes |
| Commit | ❌ No commit | ✅ Commits with SAVE |

### When to Use Functions

✅ **Use Functions for:**
- Price calculations
- Availability checks
- Data preview/simulation
- Read-only queries
- Report generation

❌ **Don't Use Functions for:**
- Updating data
- State changes
- Status updates
- Data creation/deletion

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
