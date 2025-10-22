---
name: SAP EML Operations
description: Use Entity Manipulation Language (EML) to perform CRUD operations on RAP Business Objects. Use when implementing behavior logic that needs to read or modify RAP BO instances, or when user asks to use EML, MODIFY ENTITIES, READ ENTITIES, or work with the transactional buffer.
---

# SAP EML Operations Skill

This skill helps you use ABAP Entity Manipulation Language (EML) to interact with RAP Business Objects.

## When to Use

- User asks to read or modify RAP BO instances
- Implementing Validation, Determination, or Action methods
- User mentions "EML", "MODIFY ENTITIES", "READ ENTITIES"
- Working with the RAP transactional buffer
- Need to perform CRUD operations within behavior pool

## EML Overview

**EML (Entity Manipulation Language)** is a subset of ABAP for accessing RAP Business Object data in the transactional buffer.

### Key Concepts

- **Transactional Buffer**: Storage for RAP BO data during an SAP LUW
- **%cid**: Content ID for CREATE operations (temporary ID)
- **%tky**: Transactional Key for UPDATE/DELETE operations
- **IN LOCAL MODE**: Bypass validations and authorization checks
- **MAPPED**: Contains keys of created instances
- **FAILED**: Contains keys of failed operations
- **REPORTED**: Contains error messages

## EML Operation Patterns

### 1. CREATE Operations

#### Basic CREATE (Short Form)
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    CREATE FIELDS ( field1 field2 field3 )
    WITH VALUE #(
      ( %cid = 'CID1'
        field1 = 'VALUE1'
        field2 = 'VALUE2'
        field3 = 'VALUE3' )
      ( %cid = 'CID2'
        field1 = 'VALUE_A'
        field2 = 'VALUE_B'
        field3 = 'VALUE_C' )
    )
  MAPPED DATA(ls_mapped)
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported).
```

#### CREATE with AUTO FILL CID
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    CREATE AUTO FILL CID
    FIELDS ( field1 field2 )
    WITH VALUE #(
      ( field1 = 'VALUE1' field2 = 'VALUE2' )
      ( field1 = 'VALUE3' field2 = 'VALUE4' )
    )
  MAPPED DATA(ls_mapped).
```

#### CREATE in Behavior Pool (IN LOCAL MODE)
```abap
METHOD create_child_records.
  " Create child entities
  MODIFY ENTITIES OF zr_parent IN LOCAL MODE
    ENTITY parent
      CREATE BY \_child
      FIELDS ( field1 field2 )
      WITH VALUE #(
        FOR key IN keys (
          %cid_ref = key-%cid_ref
          %tky = key-%tky
          %target = VALUE #(
            ( %cid = |CHILD1_{ sy-index }|
              field1 = 'VALUE1'
              field2 = 'VALUE2' )
          )
        )
      )
    MAPPED DATA(ls_mapped).
ENDMETHOD.
```

### 2. UPDATE Operations

#### UPDATE Specific Fields
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    UPDATE FIELDS ( field1 field2 )
    WITH VALUE #(
      ( %tky = ls_entity-%tky
        field1 = 'NEW_VALUE1'
        field2 = 'NEW_VALUE2' )
    )
  MAPPED DATA(ls_mapped)
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported).
```

#### UPDATE in Behavior Pool
```abap
METHOD setDefaultValues.
  " Read current data
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field1 field2 )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Update with default values
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( field1 field2 )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          field1 = COND #( WHEN ls_entity-field1 IS INITIAL
                          THEN 'DEFAULT'
                          ELSE ls_entity-field1 )
          field2 = abap_true
        )
      ).
ENDMETHOD.
```

#### UPDATE with %control
```abap
" Explicit control which fields to update
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    UPDATE FROM VALUE #(
      ( %tky = ls_entity-%tky
        field1 = 'NEW_VALUE'
        field2 = 'ANOTHER_VALUE'
        %control-field1 = if_abap_behv=>mk-on  " Update this field
        %control-field2 = if_abap_behv=>mk-on  " Update this field
        %control-field3 = if_abap_behv=>mk-off " Do NOT update
      )
    ).
```

### 3. DELETE Operations

#### DELETE by Key
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    DELETE FROM VALUE #(
      ( %tky = ls_entity1-%tky )
      ( %tky = ls_entity2-%tky )
    )
  MAPPED DATA(ls_mapped)
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported).
```

#### DELETE in Behavior Pool
```abap
METHOD delete_records.
  " Read entities to verify before delete
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( is_system )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Delete non-system records only
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      DELETE FROM VALUE #(
        FOR ls_entity IN lt_entities
          WHERE ( is_system = abap_false )
          ( %tky = ls_entity-%tky )
      )
    FAILED failed
    REPORTED reported.

  " Report error for system records
  LOOP AT lt_entities INTO DATA(ls_entity)
    WHERE is_system = abap_true.

    APPEND VALUE #(
      %tky = ls_entity-%tky
    ) TO failed-entity.

    APPEND VALUE #(
      %tky = ls_entity-%tky
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text = '시스템 코드는 삭제할 수 없습니다.'
      )
    ) TO reported-entity.
  ENDLOOP.
ENDMETHOD.
```

### 4. READ Operations

#### READ All Fields
```abap
READ ENTITIES OF zr_entity
  ENTITY entity
    ALL FIELDS
    WITH VALUE #(
      ( %tky = ls_entity-%tky )
    )
  RESULT DATA(lt_result)
  FAILED DATA(ls_failed).
```

#### READ Specific Fields
```abap
READ ENTITIES OF zr_entity
  ENTITY entity
    FIELDS ( field1 field2 field3 )
    WITH VALUE #(
      ( %tky = ls_entity1-%tky )
      ( %tky = ls_entity2-%tky )
    )
  RESULT DATA(lt_result).
```

#### READ in Behavior Pool (IN LOCAL MODE)
```abap
METHOD validateField.
  " Read entities
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field1 field2 )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Validate and report errors
  LOOP AT lt_entities INTO DATA(ls_entity).
    IF ls_entity-field1 IS INITIAL.
      APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '필드는 필수입니다.'
        )
        %element-field1 = if_abap_behv=>mk-on
      ) TO reported-entity.
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

### 5. READ BY ASSOCIATION

#### Read Associated Entities
```abap
READ ENTITIES OF zr_parent
  ENTITY parent
    BY \_child
    ALL FIELDS
    WITH VALUE #(
      ( %tky = ls_parent-%tky )
    )
  RESULT DATA(lt_children).
```

#### Read with Association Filter
```abap
READ ENTITIES OF zr_parent
  ENTITY parent
    BY \_child
    FIELDS ( field1 field2 )
    WITH VALUE #(
      ( %tky = ls_parent-%tky
        %control-field1 = if_abap_behv=>mk-on )
    )
  RESULT DATA(lt_children)
  LINK DATA(lt_links).
```

### 6. EXECUTE Actions

#### Execute Action (No Parameters)
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    EXECUTE setActive
    FROM VALUE #(
      ( %tky = ls_entity-%tky )
    )
  MAPPED DATA(ls_mapped)
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported)
  RESULT DATA(lt_result).
```

#### Execute Action (With Parameters)
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    EXECUTE calculateTotal
    FROM VALUE #(
      ( %tky = ls_entity-%tky
        %param-discount = 10
        %param-tax_rate = 7 )
    )
  RESULT DATA(lt_result).
```

#### Action Implementation in Behavior Pool
```abap
METHOD setActive.
  " Read current data
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Update is_active flag
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( is_active )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          is_active = abap_true
        )
      ).

  " Return updated data
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_result).

  result = VALUE #(
    FOR ls_result IN lt_result (
      %tky = ls_result-%tky
      %param = ls_result
    )
  ).
ENDMETHOD.
```

### 7. COMMIT and ROLLBACK

#### COMMIT ENTITIES (Persist to Database)
```abap
" Perform modifications
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    CREATE FIELDS ( field1 field2 )
    WITH VALUE #( ( %cid = 'CID1' field1 = 'VALUE1' field2 = 'VALUE2' ) ).

" Commit to database
COMMIT ENTITIES
  RESPONSE OF zr_entity
  FAILED DATA(ls_commit_failed)
  REPORTED DATA(ls_commit_reported).

IF ls_commit_failed IS INITIAL.
  " Success
  MESSAGE 'Data saved successfully' TYPE 'S'.
ELSE.
  " Handle commit failure
  MESSAGE 'Save failed' TYPE 'E'.
ENDIF.
```

#### ROLLBACK ENTITIES
```abap
" In case of error, rollback transaction
ROLLBACK ENTITIES.
```

## Combining Multiple Operations

### Multiple Operations in One Request
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    " Create new records
    CREATE FIELDS ( field1 field2 )
    WITH VALUE #(
      ( %cid = 'CID1' field1 = 'NEW1' field2 = 'VALUE1' )
    )
    " Update existing records
    UPDATE FIELDS ( field2 )
    WITH VALUE #(
      ( %tky = ls_existing-%tky field2 = 'UPDATED' )
    )
    " Delete records
    DELETE FROM VALUE #(
      ( %tky = ls_todelete-%tky )
    )
  MAPPED DATA(ls_mapped)
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported).
```

## Deep Create (Parent + Child)

```abap
MODIFY ENTITIES OF zr_parent
  ENTITY parent
    CREATE FIELDS ( parent_field1 parent_field2 )
    WITH VALUE #(
      ( %cid = 'PARENT1'
        parent_field1 = 'VALUE1'
        parent_field2 = 'VALUE2' )
    )
    " Create child entities via composition
    CREATE BY \_child
    FIELDS ( child_field1 child_field2 )
    WITH VALUE #(
      ( %cid_ref = 'PARENT1'
        %target = VALUE #(
          ( %cid = 'CHILD1'
            child_field1 = 'CHILD_VALUE1'
            child_field2 = 'CHILD_VALUE2' )
          ( %cid = 'CHILD2'
            child_field1 = 'CHILD_VALUE3'
            child_field2 = 'CHILD_VALUE4' )
        )
      )
    )
  MAPPED DATA(ls_mapped).
```

## IN LOCAL MODE Addition

**When to use IN LOCAL MODE:**
- Inside Behavior Pool methods
- Skip authorization checks
- Skip feature control
- Skip validations (except current method)

```abap
" Without IN LOCAL MODE (normal mode)
" - Authorization checks executed
" - Feature control applied
" - All validations triggered
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    CREATE FIELDS ( field1 )
    WITH VALUE #( ( %cid = 'CID1' field1 = 'VALUE' ) ).

" With IN LOCAL MODE
" - NO authorization checks
" - NO feature control
" - NO validations
MODIFY ENTITIES OF zr_entity IN LOCAL MODE
  ENTITY entity
    CREATE FIELDS ( field1 )
    WITH VALUE #( ( %cid = 'CID1' field1 = 'VALUE' ) ).
```

## Error Handling Patterns

### Check FAILED Table
```abap
MODIFY ENTITIES OF zr_entity
  ENTITY entity
    UPDATE FIELDS ( field1 )
    WITH VALUE #( ( %tky = ls_entity-%tky field1 = 'VALUE' ) )
  FAILED DATA(ls_failed)
  REPORTED DATA(ls_reported).

IF ls_failed-entity IS NOT INITIAL.
  " Operation failed
  LOOP AT ls_reported-entity INTO DATA(ls_error).
    " Handle error message
    DATA(lv_message) = ls_error-%msg->if_message~get_text( ).
  ENDLOOP.
ENDIF.
```

### Report Custom Errors
```abap
" Add to failed table
APPEND VALUE #(
  %tky = ls_entity-%tky
  %fail-cause = if_abap_behv=>cause-unauthorized
) TO failed-entity.

" Add to reported table
APPEND VALUE #(
  %tky = ls_entity-%tky
  %msg = new_message_with_text(
    severity = if_abap_behv_message=>severity-error
    text = '권한이 없습니다.'
  )
  %element-field_name = if_abap_behv=>mk-on
) TO reported-entity.
```

## BDEF Derived Types

### Declare Variables with BDEF Types
```abap
" Type for CREATE
DATA lt_create TYPE TABLE FOR CREATE zr_entity.

" Type for UPDATE
DATA lt_update TYPE TABLE FOR UPDATE zr_entity.

" Type for DELETE
DATA lt_delete TYPE TABLE FOR DELETE zr_entity.

" Type for READ result
DATA lt_result TYPE TABLE FOR READ RESULT zr_entity.

" Type for action parameters
DATA lt_action_param TYPE TABLE FOR ACTION IMPORT zr_entity~actionName.
```

## Common EML Patterns in Behavior Pool

### Pattern 1: Read → Validate → Report
```abap
METHOD validateField.
  " 1. Read
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field_to_validate )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " 2. Validate
  LOOP AT lt_entities INTO DATA(ls_entity)
    WHERE field_to_validate IS INITIAL.

    " 3. Report Error
    APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
    APPEND VALUE #(
      %tky = ls_entity-%tky
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text = '필드는 필수입니다.'
      )
      %element-field_to_validate = if_abap_behv=>mk-on
    ) TO reported-entity.
  ENDLOOP.
ENDMETHOD.
```

### Pattern 2: Read → Calculate → Update
```abap
METHOD calculateTotal.
  " 1. Read
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( quantity price )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " 2. Calculate & Update
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( total )
      WITH VALUE #(
        FOR ls_entity IN lt_entities (
          %tky = ls_entity-%tky
          total = ls_entity-quantity * ls_entity-price
        )
      ).
ENDMETHOD.
```

### Pattern 3: Read → Check → Modify → Report
```abap
METHOD setActive.
  " 1. Read
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " 2. Check permissions
  LOOP AT lt_entities INTO DATA(ls_entity).
    IF ls_entity-is_system = abap_true.
      " 4. Report Error
      APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '시스템 코드는 수정할 수 없습니다.'
        )
      ) TO reported-entity.
      DELETE lt_entities WHERE %tky = ls_entity-%tky.
    ENDIF.
  ENDLOOP.

  " 3. Modify allowed entities
  MODIFY ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      UPDATE FIELDS ( is_active )
      WITH VALUE #(
        FOR ls_ent IN lt_entities (
          %tky = ls_ent-%tky
          is_active = abap_true
        )
      ).
ENDMETHOD.
```

## Important Notes

- **Always use IN LOCAL MODE inside Behavior Pool methods**
- **Use %cid for CREATE operations**
- **Use %tky for UPDATE/DELETE operations**
- **Check FAILED table after operations**
- **Report errors to REPORTED table**
- **Mark specific fields with %element-[field] = if_abap_behv=>mk-on**
- **Use CORRESPONDING #( keys ) when keys are passed as parameters**
- **COMMIT ENTITIES only in external API calls, not inside Behavior Pool**
- **ROLLBACK ENTITIES to cancel transaction**

## When NOT to Use EML

- Don't use EML for direct database access (use SELECT instead)
- Don't use COMMIT ENTITIES inside Behavior Pool (framework handles it)
- Don't mix EML with database modifications in same LUW

## Reference

Based on: `abap-cheat-sheets/08_EML_ABAP_for_RAP.md`
