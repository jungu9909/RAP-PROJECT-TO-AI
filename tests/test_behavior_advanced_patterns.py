"""
Test behavior definition template with advanced Fiori Feature Showcase patterns.

This test verifies that the behavior_definition.bdef.j2 template correctly generates
all advanced patterns including:
- strict ( 2 ) mode
- features : instance
- default function for create/action/CBA
- determine action with validations
- deep parameter
- result [1] $self
- Child entity validation references (Child ~ validation)
- mapping corresponding
"""

import pytest
from jinja2 import Environment, FileSystemLoader
import os


@pytest.fixture
def jinja_env():
    """Create Jinja2 environment with templates directory."""
    template_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')
    return Environment(loader=FileSystemLoader(template_dir))


@pytest.fixture
def advanced_context():
    """Context data with all advanced patterns."""
    return {
        "behavior": {
            "scenario": "managed",
            "implementation_class": "ZBP_R_TRAVEL",
            "entity_name": "ZR_TRAVEL",
            "alias": "Travel",
            "strict_mode": 2,
            "with_draft": True,
            "persistent_table": "ztravel",
            "draft_table": "ztravel_d",
            "etag_master": "LocalLastChangedAt",
            "lock_master": "total etag LastChangedAt",
            "authorization_master": "instance",
            
            "create_enabled": True,
            "create_default_function": "GetDefaultsForCreate",
            
            "update_enabled": True,
            "update_features": "instance",
            
            "delete_enabled": True,
            "delete_features": "instance",
            
            "draft_actions": True,
            "draft_determine_action_prepare": True,
            "prepare_validations": [
                {"name": "validateDates", "entity_prefix": None},
                {"name": "validateBookingFee", "entity_prefix": "Booking"}
            ],
            
            "readonly_fields": ["TravelID"],
            "mandatory_fields": ["CustomerID"],
            "features_fields": ["BookingFee"],
            
            "actions": [
                {
                    "name": "acceptTravel",
                    "features": "instance",
                    "result": "$self",
                    "result_cardinality": "1"
                },
                {
                    "name": "deductDiscount",
                    "features": "instance",
                    "parameter": "Z_D_DiscountP",
                    "deep_parameter": True,
                    "result": "$self",
                    "result_cardinality": "1"
                },
                {
                    "name": "copyTravel",
                    "factory": True,
                    "features": "instance",
                    "result_cardinality": "1"
                },
                {
                    "name": "selectCustomer",
                    "features": "instance",
                    "parameter": "Z_D_SelectCustomerP",
                    "default_function": "GetDefaultsForSelectCustomer"
                }
            ],
            
            "determine_actions": [
                {
                    "name": "validateDates",
                    "validations": [
                        {"name": "validateBeginDate", "entity_prefix": None},
                        {"name": "validateEndDate", "entity_prefix": None}
                    ],
                    "determinations": []
                },
                {
                    "name": "validateBookings",
                    "validations": [
                        {"name": "validateFlightPrice", "entity_prefix": "Booking"}
                    ],
                    "determinations": []
                },
                {
                    "name": "recalculateTotals",
                    "validations": [],
                    "determinations": [
                        {"name": "calculateTotalPrice", "always": True}
                    ]
                }
            ],
            
            "validations": [
                {
                    "name": "validateCustomer",
                    "create": True,
                    "update": True,
                    "fields": ["CustomerID"]
                }
            ],
            
            "determinations": [
                {
                    "name": "calculateTotalPrice",
                    "modify": True,
                    "fields": ["BookingFee", "TotalPrice"]
                }
            ],
            
            "side_effects": [
                {
                    "type": "field_affects_field",
                    "source_field": "BeginDate",
                    "target_fields": ["TravelDays"]
                },
                {
                    "type": "action_affects_field",
                    "action": "acceptTravel",
                    "target_fields": ["OverallStatus"]
                },
                {
                    "type": "determine_action_affects_messages",
                    "action": "validateDates",
                    "fields": ["BeginDate", "EndDate"]
                }
            ],
            
            "associations": [
                {
                    "alias": "_Booking",
                    "create": True,
                    "features": "instance",
                    "default_function": "GetDefaultsForBooking",
                    "external_function": "GetDefaultsForCreateByAssociation"
                }
            ],
            
            "mapping": True,
            "corresponding": True,
            "field_mappings": [
                {"cds_field": "TravelID", "db_field": "travel_id"},
                {"cds_field": "CustomerID", "db_field": "customer_id"}
            ]
        }
    }


def test_strict_mode(jinja_env, advanced_context):
    """Test strict ( 2 ) mode generation."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    assert "strict ( 2 );" in result


def test_features_instance(jinja_env, advanced_context):
    """Test features : instance for operations, fields, and actions."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    # Operations
    assert "update ( features : instance );" in result
    assert "delete ( features : instance );" in result
    
    # Fields
    assert "field ( features : instance )" in result
    assert "BookingFee" in result
    
    # Actions
    assert "action ( features : instance ) acceptTravel" in result


def test_default_function_create(jinja_env, advanced_context):
    """Test default function for create operation."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    assert "create { default function GetDefaultsForCreate; }" in result


def test_default_function_action(jinja_env, advanced_context):
    """Test default function for action."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    assert "action ( features : instance ) selectCustomer parameter Z_D_SelectCustomerP { default function GetDefaultsForSelectCustomer; }" in result


def test_default_function_cba_external(jinja_env, advanced_context):
    """Test default function for CBA with external keyword."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    assert "association _Booking { create ( features : instance ) { default function GetDefaultsForBooking external 'GetDefaultsForCreateByAssociation'; }; with draft; };" in result


def test_deep_parameter(jinja_env, advanced_context):
    """Test deep parameter support."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    assert "action ( features : instance ) deductDiscount deep parameter Z_D_DiscountP result [1] $self;" in result


def test_result_self(jinja_env, advanced_context):
    """Test result [1] $self pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    assert "action ( features : instance ) acceptTravel result [1] $self;" in result


def test_factory_action(jinja_env, advanced_context):
    """Test factory action pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    assert "factory action ( features : instance ) copyTravel [1];" in result


def test_child_entity_validation_reference(jinja_env, advanced_context):
    """Test child entity validation references with ~ operator."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    # In draft determine action Prepare
    assert "validation Booking ~ validateBookingFee;" in result
    
    # In determine action
    assert "validation Booking ~ validateFlightPrice;" in result


def test_determination_always(jinja_env, advanced_context):
    """Test determination ( always ) in determine actions."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    assert "determination ( always ) calculateTotalPrice;" in result


def test_determine_action_with_validations(jinja_env, advanced_context):
    """Test determine action with multiple validations."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    assert "determine action validateDates" in result
    assert "validation validateBeginDate;" in result
    assert "validation validateEndDate;" in result


def test_mapping_corresponding(jinja_env, advanced_context):
    """Test mapping with corresponding keyword."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    assert "mapping for ztravel corresponding" in result
    assert "TravelID = travel_id;" in result


def test_side_effects_patterns(jinja_env, advanced_context):
    """Test various side effects patterns."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    # Field affects field
    assert "field BeginDate affects field TravelDays;" in result
    
    # Action affects field
    assert "action acceptTravel affects field OverallStatus;" in result
    
    # Determine action affects messages
    assert "determine action validateDates executed on field BeginDate, field EndDate affects messages;" in result


def test_complete_structure(jinja_env, advanced_context):
    """Test complete behavior definition structure."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(advanced_context)
    
    # Header
    assert "managed implementation in class ZBP_R_TRAVEL unique;" in result
    assert "strict ( 2 );" in result
    assert "with draft;" in result
    
    # Entity definition
    assert "define behavior for ZR_TRAVEL alias Travel" in result
    assert "persistent table ztravel" in result
    assert "draft table ztravel_d" in result
    
    # CRUD operations
    assert "create { default function GetDefaultsForCreate; }" in result
    assert "update ( features : instance );" in result
    assert "delete ( features : instance );" in result
    
    # Draft actions
    assert "draft determine action Prepare" in result
    assert "draft action Edit;" in result
    
    # Field controls
    assert "field ( readonly )" in result
    assert "field ( mandatory )" in result
    assert "field ( features : instance )" in result
    
    # Actions
    assert "action ( features : instance ) acceptTravel result [1] $self;" in result
    assert "action ( features : instance ) deductDiscount deep parameter Z_D_DiscountP result [1] $self;" in result
    assert "factory action ( features : instance ) copyTravel [1];" in result
    
    # Determine actions
    assert "determine action validateDates" in result
    assert "determine action recalculateTotals" in result
    
    # Side effects
    assert "side effects" in result
    
    # Associations
    assert "association _Booking" in result
    
    # Mapping
    assert "mapping for ztravel corresponding" in result


def test_corresponding_only_mode(jinja_env):
    """Test mapping with corresponding keyword only (no explicit mappings)."""
    context = {
        "behavior": {
            "scenario": "managed",
            "implementation_class": "ZBP_R_ENTITY",
            "entity_name": "ZR_ENTITY",
            "alias": "Entity",
            "persistent_table": "zentity",
            "mapping": True,
            "corresponding": True,
            "corresponding_only": True,
            "field_mappings": []
        }
    }
    
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    result = template.render(context)
    
    # Should have corresponding but no explicit mappings
    assert "mapping for zentity corresponding" in result
    # Should not have opening brace for mappings
    assert "mapping for zentity corresponding\n  {" not in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
