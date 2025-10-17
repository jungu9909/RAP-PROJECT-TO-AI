"""
MCP Tool: generate_full_rap_program

This tool generates a complete SAP RAP program from business requirements.
It orchestrates the entire generation process from table design through service binding,
creating all necessary artifacts in the correct sequence.
"""

from typing import Optional, Dict, List, Any
import structlog
from pydantic import BaseModel, Field, field_validator

logger = structlog.get_logger(__name__)


class GenerateFullRAPProgramInput(BaseModel):
    """Input parameters for generate_full_rap_program tool."""

    requirements: str = Field(
        ...,
        description="Business requirements in natural language describing the complete system",
        examples=[
            "Create a product management system with products, categories, and inventory tracking",
            "Build a sales order management system with customers, orders, and order items"
        ]
    )

    naming_prefix: str = Field(
        default="Z_",
        description="Prefix for all generated artifacts (default: Z_ for customer namespace)",
        examples=["Z_", "Y_", "ZZ_"]
    )

    scenario: str = Field(
        default="managed",
        description="Behavior scenario: 'managed' or 'unmanaged' (default: managed)",
        pattern="^(managed|unmanaged)$"
    )

    binding_type: str = Field(
        default="odata_v4_ui",
        description="Service binding type: odata_v2_ui, odata_v4_ui, odata_v2_web_api, odata_v4_web_api",
        pattern="^(odata_v2_ui|odata_v4_ui|odata_v2_web_api|odata_v4_web_api)$"
    )

    include_validations: bool = Field(
        default=True,
        description="Include validation definitions in behavior (default: True)"
    )

    include_actions: List[str] = Field(
        default_factory=list,
        description="List of custom actions to include (e.g., ['approve', 'reject'])",
        examples=[["approve", "reject"], ["activate", "deactivate"]]
    )

    app_type: str = Field(
        default="list_report",
        description="Fiori app type for UI bindings: list_report, object_page, freestyle",
        pattern="^(list_report|object_page|freestyle)$"
    )

    include_audit_fields: bool = Field(
        default=True,
        description="Include standard audit fields in tables (default: True)"
    )

    include_uuid_key: bool = Field(
        default=False,
        description="Include UUID as primary key for managed scenarios (default: False)"
    )

    @field_validator("requirements")
    @classmethod
    def validate_requirements(cls, v: str) -> str:
        """Validate that requirements are not empty."""
        if not v or not v.strip():
            raise ValueError("requirements cannot be empty")

        if len(v.strip()) < 20:
            raise ValueError("requirements must be at least 20 characters long for full program generation")

        return v.strip()

    @field_validator("naming_prefix")
    @classmethod
    def validate_naming_prefix(cls, v: str) -> str:
        """Validate naming prefix follows SAP conventions."""
        if not v or not v.strip():
            raise ValueError("naming_prefix cannot be empty")

        v = v.strip().upper()

        # Must start with Z or Y (customer namespace)
        if not v.startswith(('Z', 'Y')):
            raise ValueError("naming_prefix must start with Z or Y for customer namespace")

        # Must end with underscore for proper formatting
        if not v.endswith('_'):
            v = v + '_'

        return v

    @field_validator("scenario")
    @classmethod
    def validate_scenario(cls, v: str) -> str:
        """Validate scenario type."""
        valid_scenarios = ["managed", "unmanaged"]
        if v.lower() not in valid_scenarios:
            raise ValueError(f"scenario must be one of {valid_scenarios}")
        return v.lower()

    @field_validator("binding_type")
    @classmethod
    def validate_binding_type(cls, v: str) -> str:
        """Validate binding type."""
        valid_types = ["odata_v2_ui", "odata_v4_ui", "odata_v2_web_api", "odata_v4_web_api"]
        if v.lower() not in valid_types:
            raise ValueError(f"binding_type must be one of {valid_types}")
        return v.lower()

    @field_validator("app_type")
    @classmethod
    def validate_app_type(cls, v: str) -> str:
        """Validate app type."""
        valid_app_types = ["list_report", "object_page", "freestyle"]
        if v.lower() not in valid_app_types:
            raise ValueError(f"app_type must be one of {valid_app_types}")
        return v.lower()

    @field_validator("include_actions")
    @classmethod
    def validate_include_actions(cls, v: List[str]) -> List[str]:
        """Validate action names."""
        if not v:
            return []

        # Validate each action name
        for action in v:
            if not action or not action.strip():
                raise ValueError("action names cannot be empty")

            # Action names should be alphanumeric and lowercase
            if not action.replace('_', '').isalnum():
                raise ValueError(f"action name '{action}' must be alphanumeric (underscores allowed)")

        return [a.strip().lower() for a in v]


class GenerateFullRAPProgramOutput(BaseModel):
    """Output structure for generate_full_rap_program tool."""

    status: str = Field(
        description="Status of the generation: 'success' or 'error'"
    )

    rap_program: Dict[str, Any] = Field(
        default_factory=dict,
        description="Complete RAP program with all artifacts"
    )

    summary: Dict[str, Any] = Field(
        default_factory=dict,
        description="Summary of the generated RAP program"
    )

    deployment_guide: str = Field(
        default="",
        description="Step-by-step deployment guide"
    )

    test_guide: str = Field(
        default="",
        description="Testing guide with test scenarios"
    )

    error: Optional[str] = Field(
        default=None,
        description="Error message if generation failed"
    )


async def generate_full_rap_program(
    requirements: str,
    naming_prefix: str = "Z_",
    scenario: str = "managed",
    binding_type: str = "odata_v4_ui",
    include_validations: bool = True,
    include_actions: List[str] = None,
    app_type: str = "list_report",
    include_audit_fields: bool = True,
    include_uuid_key: bool = False
) -> dict:
    """
    Generate a complete SAP RAP program from business requirements.

    This tool orchestrates the entire RAP program generation process, creating all
    necessary artifacts in the correct sequence:
    1. Parse requirements
    2. Design tables
    3. Generate CDS views (Interface and Consumption)
    4. Generate Behavior Definition
    5. Generate Behavior Implementation
    6. Generate Service Definition
    7. Generate Service Binding

    Each step is validated before proceeding to the next, and the complete program
    structure is returned with deployment and testing guides.

    Args:
        requirements: Business requirements describing the complete system
        naming_prefix: Prefix for all generated artifacts (default: "Z_")
        scenario: Behavior scenario ('managed' or 'unmanaged', default: 'managed')
        binding_type: Service binding type (default: 'odata_v4_ui')
        include_validations: Include validation definitions (default: True)
        include_actions: List of custom actions to include (default: [])
        app_type: Fiori app type for UI bindings (default: 'list_report')
        include_audit_fields: Include standard audit fields (default: True)
        include_uuid_key: Include UUID as primary key (default: False)

    Returns:
        Dictionary containing:
            - status: "success" or "error"
            - rap_program: Complete RAP program with all artifacts
            - summary: Generation summary with statistics
            - deployment_guide: Step-by-step deployment guide
            - test_guide: Testing guide with test scenarios
            - error: Error message if failed (optional)

    Example:
        >>> result = await generate_full_rap_program(
        ...     requirements="Create a product management system with products and categories",
        ...     naming_prefix="Z_",
        ...     scenario="managed",
        ...     binding_type="odata_v4_ui"
        ... )
        >>> print(result['rap_program']['project_name'])
        Z_PRODUCT_MANAGEMENT
    """
    logger.info(
        "generate_full_rap_program_started",
        requirements_length=len(requirements),
        naming_prefix=naming_prefix,
        scenario=scenario,
        binding_type=binding_type
    )

    try:
        # Validate input parameters
        input_params = GenerateFullRAPProgramInput(
            requirements=requirements,
            naming_prefix=naming_prefix,
            scenario=scenario,
            binding_type=binding_type,
            include_validations=include_validations,
            include_actions=include_actions or [],
            app_type=app_type,
            include_audit_fields=include_audit_fields,
            include_uuid_key=include_uuid_key
        )

        logger.debug(
            "input_parameters_validated",
            requirements_length=len(input_params.requirements),
            naming_prefix=input_params.naming_prefix,
            scenario=input_params.scenario
        )

        # Import tool functions for orchestration
        from .generate_table import generate_table_design
        from .generate_cds import generate_cds_views
        from .generate_behavior import generate_behavior_definition, generate_behavior_implementation
        from .generate_service import generate_service_definition, generate_service_binding

        # Track generation progress
        generation_steps = []
        artifacts = {}

        # Step 1: Generate Table Design
        logger.info("step_1_generating_table_design")
        generation_steps.append("Parsing requirements and designing tables")

        table_result = await generate_table_design(
            requirements=input_params.requirements,
            naming_prefix=input_params.naming_prefix,
            include_audit_fields=input_params.include_audit_fields,
            include_uuid_key=input_params.include_uuid_key
        )

        if table_result["status"] != "success":
            raise Exception(f"Table design generation failed: {table_result.get('error', 'Unknown error')}")

        artifacts["table_design"] = table_result["table_design"]
        artifacts["ddl_code"] = table_result["ddl_code"]

        logger.info(
            "step_1_completed",
            table_name=table_result["table_name"],
            field_count=len(table_result["fields"])
        )

        # Step 2: Generate CDS Views (both Interface and Consumption)
        logger.info("step_2_generating_cds_views")
        generation_steps.append("Generating CDS Interface and Consumption views")

        cds_result = await generate_cds_views(
            table_design=table_result["table_design"],
            view_type="both",
            include_ui_annotations=True,
            include_value_help=True,
            associations=[]
        )

        if cds_result["status"] != "success":
            raise Exception(f"CDS views generation failed: {cds_result.get('error', 'Unknown error')}")

        artifacts["interface_view"] = cds_result["views"].get("interface_view", {})
        artifacts["consumption_view"] = cds_result["views"].get("consumption_view", {})

        logger.info(
            "step_2_completed",
            interface_view=artifacts["interface_view"].get("view_name", ""),
            consumption_view=artifacts["consumption_view"].get("view_name", "")
        )

        # Step 3: Generate Behavior Definition
        logger.info("step_3_generating_behavior_definition")
        generation_steps.append("Generating Behavior Definition")

        # Prepare requirements for behavior generation
        behavior_requirements = {
            "enable_draft": True if input_params.scenario == "managed" else False,
            "enable_etag": True,
            "actions": input_params.include_actions
        }

        behavior_def_result = await generate_behavior_definition(
            cds_view=artifacts["interface_view"],
            scenario=input_params.scenario,
            include_validations=input_params.include_validations,
            include_determinations=True,
            include_actions=len(input_params.include_actions) > 0,
            requirements=behavior_requirements
        )

        if behavior_def_result["status"] != "success":
            raise Exception(f"Behavior definition generation failed: {behavior_def_result.get('error', 'Unknown error')}")

        artifacts["behavior_definition"] = behavior_def_result["behavior_definition"]

        logger.info(
            "step_3_completed",
            entity_name=artifacts["behavior_definition"].get("entity_name", ""),
            implementation_class=artifacts["behavior_definition"].get("implementation_class", "")
        )

        # Step 4: Generate Behavior Implementation
        logger.info("step_4_generating_behavior_implementation")
        generation_steps.append("Generating Behavior Implementation class")

        behavior_impl_result = await generate_behavior_implementation(
            behavior_definition=artifacts["behavior_definition"],
            include_method_implementations=True
        )

        if behavior_impl_result["status"] != "success":
            raise Exception(f"Behavior implementation generation failed: {behavior_impl_result.get('error', 'Unknown error')}")

        artifacts["behavior_implementation"] = behavior_impl_result["implementation"]

        logger.info(
            "step_4_completed",
            class_name=artifacts["behavior_implementation"].get("class_name", ""),
            method_count=len(artifacts["behavior_implementation"].get("methods", []))
        )

        # Step 5: Generate Service Definition
        logger.info("step_5_generating_service_definition")
        generation_steps.append("Generating Service Definition")

        service_def_result = await generate_service_definition(
            cds_views=[artifacts["consumption_view"]],
            service_name=None,  # Auto-generate
            expose_associations=True,
            description=f"Service for {table_result['table_name']}"
        )

        if service_def_result["status"] != "success":
            raise Exception(f"Service definition generation failed: {service_def_result.get('error', 'Unknown error')}")

        artifacts["service_definition"] = service_def_result["service_definition"]

        logger.info(
            "step_5_completed",
            service_name=artifacts["service_definition"].get("name", "")
        )

        # Step 6: Generate Service Binding
        logger.info("step_6_generating_service_binding")
        generation_steps.append("Generating Service Binding")

        service_binding_result = await generate_service_binding(
            service_definition=artifacts["service_definition"],
            binding_type=input_params.binding_type,
            app_type=input_params.app_type if "ui" in input_params.binding_type else None,
            binding_name=None,  # Auto-generate
            description=f"Binding for {artifacts['service_definition'].get('name', '')}"
        )

        if service_binding_result["status"] != "success":
            raise Exception(f"Service binding generation failed: {service_binding_result.get('error', 'Unknown error')}")

        artifacts["service_binding"] = service_binding_result["service_binding"]

        logger.info(
            "step_6_completed",
            binding_name=artifacts["service_binding"].get("name", "")
        )

        # Generate project name from table name
        project_name = table_result["table_name"].replace("_", " ").title().replace(" ", "_")

        # Build complete RAP program structure
        rap_program = {
            "project_name": project_name,
            "naming_prefix": input_params.naming_prefix,
            "scenario": input_params.scenario,
            "artifacts": {
                "table": {
                    "name": table_result["table_name"],
                    "ddl_code": artifacts["ddl_code"],
                    "fields": table_result["fields"]
                },
                "interface_view": artifacts["interface_view"],
                "consumption_view": artifacts["consumption_view"],
                "behavior_definition": artifacts["behavior_definition"],
                "behavior_implementation": artifacts["behavior_implementation"],
                "service_definition": artifacts["service_definition"],
                "service_binding": artifacts["service_binding"]
            },
            "generation_steps": generation_steps
        }

        # Generate deployment guide
        deployment_guide = _generate_deployment_guide(rap_program)

        # Generate test guide
        test_guide = _generate_test_guide(rap_program)

        # Calculate summary statistics
        summary = {
            "project_name": project_name,
            "total_artifacts": 7,  # table, 2 views, bdef, impl, srvd, srvb
            "table_name": table_result["table_name"],
            "interface_view": artifacts["interface_view"].get("view_name", ""),
            "consumption_view": artifacts["consumption_view"].get("view_name", ""),
            "behavior_class": artifacts["behavior_implementation"].get("class_name", ""),
            "service_name": artifacts["service_definition"].get("name", ""),
            "binding_name": artifacts["service_binding"].get("name", ""),
            "binding_type": input_params.binding_type,
            "app_type": input_params.app_type,
            "scenario": input_params.scenario,
            "total_fields": len(table_result["fields"]),
            "total_validations": len(artifacts["behavior_definition"].get("validations", [])),
            "total_determinations": len(artifacts["behavior_definition"].get("determinations", [])),
            "total_actions": len(artifacts["behavior_definition"].get("actions", [])),
            "generation_steps_completed": len(generation_steps)
        }

        logger.info(
            "generate_full_rap_program_completed",
            project_name=project_name,
            total_artifacts=summary["total_artifacts"]
        )

        # Build output
        output = GenerateFullRAPProgramOutput(
            status="success",
            rap_program=rap_program,
            summary=summary,
            deployment_guide=deployment_guide,
            test_guide=test_guide
        )

        return output.model_dump()

    except ValueError as e:
        # Validation error
        logger.error("validation_error", error=str(e))
        return {
            "status": "error",
            "rap_program": {},
            "summary": {},
            "deployment_guide": "",
            "test_guide": "",
            "error": f"Validation error: {str(e)}"
        }

    except Exception as e:
        # General error
        logger.error(
            "generate_full_rap_program_failed",
            requirements=requirements[:100],  # Log first 100 chars only
            error=str(e),
            error_type=type(e).__name__
        )

        return {
            "status": "error",
            "rap_program": {},
            "summary": {},
            "deployment_guide": "",
            "test_guide": "",
            "error": f"Full RAP program generation failed: {str(e)}"
        }


def _generate_deployment_guide(rap_program: Dict[str, Any]) -> str:
    """
    Generate deployment guide for the RAP program.
    
    Args:
        rap_program: Complete RAP program structure
        
    Returns:
        Markdown formatted deployment guide
    """
    artifacts = rap_program["artifacts"]
    
    guide = f"""# Deployment Guide: {rap_program['project_name']}

## Overview

This guide provides step-by-step instructions for deploying the generated RAP program
to your SAP BTP ABAP Environment or SAP S/4HANA system.

## Prerequisites

- Access to SAP BTP ABAP Environment or SAP S/4HANA system
- ABAP Development Tools (ADT) in Eclipse
- Appropriate authorization for creating database tables and CDS objects

## Deployment Steps

### Step 1: Create Database Table

1. Open ABAP Development Tools (ADT)
2. Create a new Database Table object
3. Name: `{artifacts['table']['name']}`
4. Copy and paste the following DDL code:

```sql
{artifacts['table']['ddl_code']}
```

5. Activate the table (Ctrl+F3)

### Step 2: Create Interface View

1. Create a new Data Definition (CDS View)
2. Name: `{artifacts['interface_view'].get('view_name', 'ZI_VIEW')}`
3. Copy and paste the generated CDS code
4. Activate the view (Ctrl+F3)

### Step 3: Create Consumption View

1. Create a new Data Definition (CDS View)
2. Name: `{artifacts['consumption_view'].get('view_name', 'ZC_VIEW')}`
3. Copy and paste the generated CDS code
4. Activate the view (Ctrl+F3)

### Step 4: Create Behavior Definition

1. Create a new Behavior Definition
2. Name: `{artifacts['behavior_definition'].get('entity_name', 'ZI_VIEW')}`
3. Copy and paste the generated behavior definition code
4. Activate the behavior definition (Ctrl+F3)

### Step 5: Create Behavior Implementation Class

1. Create a new ABAP Class
2. Name: `{artifacts['behavior_implementation'].get('class_name', 'ZBP_CLASS')}`
3. Copy and paste the generated implementation code
4. Implement the TODO sections with your business logic
5. Activate the class (Ctrl+F3)

### Step 6: Create Service Definition

1. Create a new Service Definition
2. Name: `{artifacts['service_definition'].get('name', 'Z_SERVICE')}`
3. Copy and paste the generated service definition code
4. Activate the service definition (Ctrl+F3)

### Step 7: Create Service Binding

1. Create a new Service Binding
2. Name: `{artifacts['service_binding'].get('name', 'Z_BINDING')}`
3. Binding Type: `{artifacts['service_binding'].get('binding_type', 'odata_v4_ui')}`
4. Service Definition: `{artifacts['service_definition'].get('name', 'Z_SERVICE')}`
5. Activate and publish the service binding

### Step 8: Test the Service

1. In the Service Binding, click "Preview" to open the Fiori Elements app
2. Test CRUD operations (Create, Read, Update, Delete)
3. Verify validations and determinations are working correctly
4. Test any custom actions defined in the behavior

## Troubleshooting

### Common Issues

1. **Activation Errors**: Check syntax and ensure all dependencies are activated
2. **Authorization Issues**: Verify you have the necessary authorizations
3. **Service Not Visible**: Ensure the service binding is published
4. **Validation Errors**: Check the behavior implementation for correct logic

## Next Steps

- Customize the UI annotations in the Consumption View
- Implement business logic in the Behavior Implementation class
- Add additional validations and determinations as needed
- Configure authorization controls
- Create automated tests

## Support

For issues or questions, refer to the SAP RAP documentation:
- https://help.sap.com/docs/btp/sap-abap-restful-application-programming-model
"""
    
    return guide


def _generate_test_guide(rap_program: Dict[str, Any]) -> str:
    """
    Generate test guide for the RAP program.
    
    Args:
        rap_program: Complete RAP program structure
        
    Returns:
        Markdown formatted test guide
    """
    artifacts = rap_program["artifacts"]
    
    guide = f"""# Test Guide: {rap_program['project_name']}

## Overview

This guide provides test scenarios and procedures for validating the generated RAP program.

## Test Environment Setup

1. Ensure the RAP program is fully deployed (see Deployment Guide)
2. Open the Service Binding: `{artifacts['service_binding'].get('name', 'Z_BINDING')}`
3. Click "Preview" to launch the Fiori Elements application

## Test Scenarios

### Scenario 1: Create Operation

**Objective**: Verify that new records can be created

**Steps**:
1. Click the "Create" button in the Fiori app
2. Fill in all required fields
3. Click "Save"

**Expected Result**:
- Record is created successfully
- All determinations are executed (default values set)
- All validations pass
- Success message is displayed

### Scenario 2: Read Operation

**Objective**: Verify that records can be read and displayed

**Steps**:
1. View the list of records in the Fiori app
2. Click on a record to view details

**Expected Result**:
- All fields are displayed correctly
- UI annotations are rendered properly
- Associations are visible and navigable

### Scenario 3: Update Operation

**Objective**: Verify that existing records can be updated

**Steps**:
1. Select a record and click "Edit"
2. Modify one or more fields
3. Click "Save"

**Expected Result**:
- Record is updated successfully
- Validations are executed
- Changed fields are persisted
- Audit fields (Changed By/At) are updated

### Scenario 4: Delete Operation

**Objective**: Verify that records can be deleted

**Steps**:
1. Select a record
2. Click "Delete"
3. Confirm the deletion

**Expected Result**:
- Record is deleted successfully
- Confirmation message is displayed
- Record is removed from the list

### Scenario 5: Validation Testing

**Objective**: Verify that validations work correctly

**Steps**:
1. Try to create/update a record with invalid data
2. Observe validation messages

**Expected Result**:
- Validation errors are displayed
- Record is not saved until validation passes
- Error messages are clear and helpful

### Scenario 6: Draft Handling (if enabled)

**Objective**: Verify draft functionality

**Steps**:
1. Create a new record but don't save
2. Navigate away and return
3. Verify draft is preserved

**Expected Result**:
- Draft is saved automatically
- Draft can be resumed
- Draft can be discarded

### Scenario 7: Custom Actions (if defined)

**Objective**: Verify custom actions work correctly

**Steps**:
1. Select a record
2. Execute each custom action
3. Verify the action result

**Expected Result**:
- Actions execute successfully
- Business logic is applied
- Status messages are displayed

## Automated Testing

### Unit Tests

Create ABAP Unit tests for:
- Behavior implementation methods
- Validation logic
- Determination logic
- Action implementations

### Integration Tests

Test the complete flow:
1. Create → Read → Update → Delete
2. Validation scenarios
3. Action execution
4. Association navigation

## Performance Testing

1. Create multiple records (100+)
2. Measure response times
3. Test with concurrent users
4. Monitor system resources

## Security Testing

1. Test with different user roles
2. Verify authorization checks
3. Test field-level security
4. Verify audit trail

## Test Data

### Valid Test Data

```
{artifacts['table']['name']}:
- Use realistic data for all fields
- Ensure key fields are unique
- Respect field lengths and types
```

### Invalid Test Data

Test with:
- Empty required fields
- Invalid data types
- Duplicate keys
- Out-of-range values

## Test Checklist

- [ ] Create operation works
- [ ] Read operation works
- [ ] Update operation works
- [ ] Delete operation works
- [ ] All validations work correctly
- [ ] All determinations work correctly
- [ ] All actions work correctly
- [ ] Draft handling works (if enabled)
- [ ] UI annotations render correctly
- [ ] Associations are navigable
- [ ] Authorization checks work
- [ ] Audit fields are populated
- [ ] Performance is acceptable

## Reporting Issues

Document any issues found with:
- Test scenario name
- Steps to reproduce
- Expected vs actual result
- Screenshots if applicable
- System information

## Sign-Off

Test completed by: _______________
Date: _______________
Status: [ ] Passed [ ] Failed [ ] Passed with issues
"""
    
    return guide
