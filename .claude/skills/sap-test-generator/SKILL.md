---
name: SAP Test Generator
description: Generate ABAP unit tests for SAP RAP behavior implementations including test data, validations, determinations, and actions. Use when user asks to write tests or needs to verify behavior logic.
---

# SAP Test Generator Skill

This skill helps generate ABAP unit tests for SAP RAP behavior implementations.

## When to Use

- User asks to write unit tests for RAP entities
- User needs to test Validations, Determinations, or Actions
- User wants to verify behavior logic
- User asks for test coverage

## Test Class Structure

### Basic Structure
```abap
CLASS ltc_entity DEFINITION FINAL FOR TESTING
  DURATION SHORT
  RISK LEVEL HARMLESS.

  PRIVATE SECTION.
    CLASS-DATA:
      environment TYPE REF TO if_cds_test_environment.

    CLASS-METHODS:
      class_setup RAISING cx_static_check,
      class_teardown.

    METHODS:
      setup RAISING cx_static_check,
      teardown,

      " Test methods
      test_create_success FOR TESTING RAISING cx_static_check,
      test_validate_required FOR TESTING RAISING cx_static_check,
      test_determine_defaults FOR TESTING RAISING cx_static_check,
      test_action_execute FOR TESTING RAISING cx_static_check.
ENDCLASS.

CLASS ltc_entity IMPLEMENTATION.

  METHOD class_setup.
    " Create test environment
    environment = cl_cds_test_environment=>create(
      i_for_entity = 'ZR_ENTITY'
    ).
  ENDMETHOD.

  METHOD class_teardown.
    " Destroy test environment
    environment->destroy( ).
  ENDMETHOD.

  METHOD setup.
    " Clear test data before each test
    environment->clear_doubles( ).
  ENDMETHOD.

  METHOD teardown.
    " Rollback after each test
    ROLLBACK ENTITIES.
  ENDMETHOD.

  " Test method implementations
  METHOD test_create_success.
    " Test logic here
  ENDMETHOD.

ENDCLASS.
```

## Test Patterns

### 1. Test Create Operation

```abap
METHOD test_create_success.
  " Given: Test data
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1'
      field2 = 'VALUE2' )
  ).

  " When: Create entity
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  " Then: Verify success
  cl_abap_unit_assert=>assert_initial(
    act = ls_failed
    msg = 'Create should succeed'
  ).

  cl_abap_unit_assert=>assert_not_initial(
    act = ls_mapped-entity
    msg = 'Entity should be created'
  ).

  " Commit and verify persistence
  COMMIT ENTITIES.

  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH VALUE #( ( %cid = 'CID1' ) )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_equals(
    act = lt_result[ 1 ]-field1
    exp = 'VALUE1'
    msg = 'Field1 should be saved'
  ).
ENDMETHOD.
```

### 2. Test Required Field Validation

```abap
METHOD test_validate_required.
  " Given: Entity with empty required field
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = ''  " Empty required field
      field2 = 'VALUE2' )
  ).

  " When: Create entity
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  " Then: Verify validation error
  cl_abap_unit_assert=>assert_not_initial(
    act = ls_failed-entity
    msg = 'Validation should fail for empty required field'
  ).

  cl_abap_unit_assert=>assert_not_initial(
    act = ls_reported-entity
    msg = 'Error message should be reported'
  ).

  " Verify specific error message
  READ TABLE ls_reported-entity INTO DATA(ls_error)
    INDEX 1.

  cl_abap_unit_assert=>assert_bound(
    act = ls_error-%msg
    msg = 'Error message should exist'
  ).
ENDMETHOD.
```

### 3. Test Duplicate Validation

```abap
METHOD test_validate_duplicate.
  " Given: Existing entity
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1'
      field2 = 'VALUE2' )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed_1)
    REPORTED DATA(ls_reported_1).

  COMMIT ENTITIES.

  " When: Create duplicate entity
  lt_create = VALUE #(
    ( %cid = 'CID2'
      field1 = 'VALUE1'  " Duplicate
      field2 = 'VALUE2' )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped_2)
    FAILED DATA(ls_failed_2)
    REPORTED DATA(ls_reported_2).

  " Then: Verify duplicate error
  cl_abap_unit_assert=>assert_not_initial(
    act = ls_failed_2-entity
    msg = 'Duplicate validation should fail'
  ).
ENDMETHOD.
```

### 4. Test Determination (Default Values)

```abap
METHOD test_determine_defaults.
  " Given: Entity without optional fields
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1' )
    " field2 not provided
  ).

  " When: Create entity
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.

  " Then: Verify default value set
  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( ls_mapped-entity )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_equals(
    act = lt_result[ 1 ]-field2
    exp = 'DEFAULT_VALUE'
    msg = 'Default value should be set by determination'
  ).
ENDMETHOD.
```

### 5. Test Action Execution

```abap
METHOD test_action_execute.
  " Given: Existing entity
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1'
      is_active = abap_false )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 is_active )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.

  " When: Execute action
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      EXECUTE setActive
      FROM CORRESPONDING #( ls_mapped-entity )
    MAPPED DATA(ls_mapped_action)
    FAILED DATA(ls_failed_action)
    REPORTED DATA(ls_reported_action)
    RESULT DATA(lt_action_result).

  COMMIT ENTITIES.

  " Then: Verify action result
  cl_abap_unit_assert=>assert_initial(
    act = ls_failed_action
    msg = 'Action should succeed'
  ).

  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( ls_mapped-entity )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_equals(
    act = lt_result[ 1 ]-is_active
    exp = abap_true
    msg = 'Action should set is_active to true'
  ).
ENDMETHOD.
```

### 6. Test Update Operation

```abap
METHOD test_update_success.
  " Given: Existing entity
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1'
      field2 = 'VALUE2' )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.

  " When: Update entity
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      UPDATE FIELDS ( field2 )
      WITH VALUE #(
        ( %tky = ls_mapped-entity[ 1 ]-%tky
          field2 = 'UPDATED_VALUE' )
      )
    MAPPED DATA(ls_mapped_update)
    FAILED DATA(ls_failed_update)
    REPORTED DATA(ls_reported_update).

  COMMIT ENTITIES.

  " Then: Verify update
  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( ls_mapped-entity )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_equals(
    act = lt_result[ 1 ]-field2
    exp = 'UPDATED_VALUE'
    msg = 'Field should be updated'
  ).
ENDMETHOD.
```

### 7. Test Delete Operation

```abap
METHOD test_delete_success.
  " Given: Existing entity
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'VALUE1' )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.

  " When: Delete entity
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      DELETE FROM CORRESPONDING #( ls_mapped-entity )
    MAPPED DATA(ls_mapped_delete)
    FAILED DATA(ls_failed_delete)
    REPORTED DATA(ls_reported_delete).

  COMMIT ENTITIES.

  " Then: Verify deletion
  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH CORRESPONDING #( ls_mapped-entity )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_initial(
    act = lt_result
    msg = 'Entity should be deleted'
  ).
ENDMETHOD.
```

### 8. Test System Code Protection

```abap
METHOD test_delete_system_code.
  " Given: System code
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.
  lt_create = VALUE #(
    ( %cid = 'CID1'
      field1 = 'SYSTEM_CODE'
      is_system = abap_true )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 is_system )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.

  " When: Attempt to delete system code
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      DELETE FROM CORRESPONDING #( ls_mapped-entity )
    MAPPED DATA(ls_mapped_delete)
    FAILED DATA(ls_failed_delete)
    REPORTED DATA(ls_reported_delete).

  " Then: Verify deletion prevented
  cl_abap_unit_assert=>assert_not_initial(
    act = ls_failed_delete-entity
    msg = 'System code deletion should be prevented'
  ).

  cl_abap_unit_assert=>assert_not_initial(
    act = ls_reported_delete-entity
    msg = 'Error message should be reported'
  ).
ENDMETHOD.
```

## Test Data Helpers

### Create Test Data
```abap
METHOD create_test_data.
  DATA lt_create TYPE TABLE FOR CREATE zr_entity.

  lt_create = VALUE #(
    ( %cid = 'CID1' field1 = 'TEST1' field2 = 'VALUE1' )
    ( %cid = 'CID2' field1 = 'TEST2' field2 = 'VALUE2' )
    ( %cid = 'CID3' field1 = 'TEST3' field2 = 'VALUE3' )
  ).

  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH lt_create
    MAPPED DATA(ls_mapped)
    FAILED DATA(ls_failed)
    REPORTED DATA(ls_reported).

  COMMIT ENTITIES.
ENDMETHOD.
```

## Assertion Methods

### Common Assertions
```abap
" Assert initial (empty)
cl_abap_unit_assert=>assert_initial(
  act = ls_failed
  msg = 'Should be initial'
).

" Assert not initial (not empty)
cl_abap_unit_assert=>assert_not_initial(
  act = ls_mapped-entity
  msg = 'Should not be initial'
).

" Assert equals
cl_abap_unit_assert=>assert_equals(
  act = lv_actual
  exp = lv_expected
  msg = 'Values should be equal'
).

" Assert bound (reference exists)
cl_abap_unit_assert=>assert_bound(
  act = lr_object
  msg = 'Object should be bound'
).

" Assert not bound (reference doesn't exist)
cl_abap_unit_assert=>assert_not_bound(
  act = lr_object
  msg = 'Object should not be bound'
).

" Assert true
cl_abap_unit_assert=>assert_true(
  act = lv_condition
  msg = 'Condition should be true'
).

" Assert false
cl_abap_unit_assert=>assert_false(
  act = lv_condition
  msg = 'Condition should be false'
).
```

## Test Organization

### Group Tests by Feature
```
test_create_success
test_create_validation_required
test_create_validation_duplicate

test_update_success
test_update_readonly_field

test_delete_success
test_delete_system_code
test_delete_with_children

test_action_setActive
test_action_setInactive

test_determination_defaults
test_determination_calculate
```

## Output Format

When generating tests:
1. Create test class in `.clas.testclasses.abap` file
2. Organize tests by operation (create, update, delete, action)
3. Use descriptive method names
4. Include setup/teardown methods
5. Use clear Given-When-Then structure
6. Add Korean comments for clarity
7. Include both positive and negative test cases

## Example Usage

User: "Write unit tests for ZBP_R_EACODE validation methods"

Assistant should:
1. Create test class ltc_eacode
2. Add test methods for each validation
3. Test required field validation
4. Test duplicate validation
5. Test system code protection
6. Include test data setup
7. Use proper assertions

## Test Doubles and Mocking

### Inject Test Data with Test Double
```abap
METHOD class_setup.
  " Create test environment
  environment = cl_cds_test_environment=>create(
    i_for_entity = 'ZR_ENTITY'
  ).

  " Insert test double data
  environment->insert_test_data(
    i_data = VALUE ztable_type(
      ( entity_id = '001' field1 = 'TEST1' field2 = 'VALUE1' )
      ( entity_id = '002' field1 = 'TEST2' field2 = 'VALUE2' )
    )
  ).
ENDMETHOD.
```

### Mock Associated Entities
```abap
" Create test environment for parent
environment = cl_cds_test_environment=>create_for_multiple_cds(
  i_for_entities = VALUE #(
    ( i_for_entity = 'ZR_PARENT' )
    ( i_for_entity = 'ZR_CHILD' )
  )
).

" Insert parent test data
environment->insert_test_data(
  i_data = VALUE zparent_table(
    ( parent_id = 'P001' name = 'Parent 1' )
  )
).

" Insert child test data
environment->insert_test_data(
  i_data = VALUE zchild_table(
    ( parent_id = 'P001' child_id = 'C001' name = 'Child 1' )
  )
).
```

## RAP Transaction Behavior Testing

### Test Draft Behavior
```abap
METHOD test_draft_save.
  " Create draft
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      CREATE FIELDS ( field1 field2 )
      WITH VALUE #( ( %cid = 'CID1' field1 = 'DRAFT' field2 = 'VALUE' ) ).

  COMMIT ENTITIES.

  " Activate draft
  MODIFY ENTITIES OF zr_entity
    ENTITY entity
      EXECUTE Edit
      FROM VALUE #( ( %key-entity_id = 'generated_id' ) ).

  COMMIT ENTITIES.

  " Verify activation
  READ ENTITIES OF zr_entity
    ENTITY entity
      ALL FIELDS
      WITH VALUE #( ( %key-entity_id = 'generated_id' ) )
    RESULT DATA(lt_result).

  cl_abap_unit_assert=>assert_not_initial( lt_result ).
ENDMETHOD.
```

## Important Notes

- Use `cl_cds_test_environment` for isolated testing
- Always `ROLLBACK ENTITIES` in teardown
- Test both success and failure scenarios
- Use descriptive test method names
- Add clear assertion messages
- Test one thing per test method
- Use `%cid` for create operations
- Use `%tky` for update/delete operations
- Commit before reading back data
- Clear test doubles between tests
- Use `cl_cds_test_environment=>create_for_multiple_cds` for testing associations
- Test draft behavior separately if draft-enabled
- Mock external dependencies with test doubles

## Reference

Based on: `abap-cheat-sheets/14_ABAP_Unit_Tests.md`
