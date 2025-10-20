"""
Test enhanced side effects patterns in behavior definition template.

This test verifies all side effects patterns from task 24.7:
- Field affects field
- Field affects entity
- Action affects field
- Action affects permissions
- Determine action affects messages
- $self affects permissions
"""

import pytest
from jinja2 import Environment, FileSystemLoader
import os


@pytest.fixture
def jinja_env():
    """Create Jinja2 environment with templates directory."""
    template_dir = os.path.join(os.path.dirname(__file__), '..', 'templates')
    return Environment(loader=FileSystemLoader(template_dir))


def test_field_affects_field(jinja_env):
    """Test field affects field pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'field_affects_field',
                    'source_field': 'IntegerValue',
                    'target_fields': ['ProgressIntegerValue', 'RadialIntegerValue']
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'side effects' in result
    assert 'field IntegerValue affects field ProgressIntegerValue, field RadialIntegerValue;' in result


def test_field_affects_entity(jinja_env):
    """Test field affects entity pattern with multiple entities."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'field_affects_entity',
                    'source_field': 'Country',
                    'target_entity': '_Region',
                    'target_entities': ['_Region', '_City']
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'field Country affects entity _Region, entity _City;' in result


def test_field_affects_permissions(jinja_env):
    """Test field affects permissions pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'field_affects_permissions',
                    'source_field': 'Status',
                    'permissions_type': 'update',
                    'permissions_target': '_Child'
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'field Status affects permissions ( update _Child );' in result


def test_action_affects_field_with_permissions(jinja_env):
    """Test action affects field with permissions pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'action_affects_field',
                    'action': 'resetTimesChildCreated',
                    'target_fields': ['TimesChildCreated'],
                    'affects_permissions': True,
                    'permissions_type': 'action',
                    'permissions_target': 'resetTimesChildCreated'
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'action resetTimesChildCreated affects field TimesChildCreated, permissions ( action resetTimesChildCreated );' in result


def test_action_affects_entity(jinja_env):
    """Test action affects entity pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'action_affects_entity',
                    'action': 'refreshChildren',
                    'target_entities': ['_Child', '_Grandchild']
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'action refreshChildren affects entity _Child, entity _Grandchild;' in result


def test_action_affects_self(jinja_env):
    """Test action affects $self pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'action_affects_self',
                    'action': 'overwriteTimezone'
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'action overwriteTimezone affects $self;' in result


def test_action_affects_permissions(jinja_env):
    """Test action affects permissions only pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'action_affects_permissions',
                    'action': 'submit',
                    'permissions_type': 'action',
                    'permissions_target': 'approve'
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'action submit affects permissions ( action approve );' in result


def test_determine_action_affects_messages(jinja_env):
    """Test determine action affects messages pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'determine_action_affects_messages',
                    'action': 'validateDate',
                    'fields': ['ValidTo']
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'determine action validateDate executed on field ValidTo affects messages;' in result


def test_determine_action_affects_field(jinja_env):
    """Test determine action affects field pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'determine_action_affects_field',
                    'action': 'updateTimes',
                    'source_entity': '_Child',
                    'target_fields': ['TotalPieces']
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'determine action updateTimes executed on entity _Child affects field TotalPieces;' in result


def test_self_affects_permissions(jinja_env):
    """Test $self affects permissions pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'self_affects_permissions',
                    'permissions_type': 'update',
                    'permissions_target': '_Child'
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert '$self affects permissions ( update _Child );' in result


def test_self_affects_field(jinja_env):
    """Test $self affects field pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'self_affects_field',
                    'target_fields': ['Status', 'UpdatedAt']
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert '$self affects field Status, field UpdatedAt;' in result


def test_self_affects_entity(jinja_env):
    """Test $self affects entity pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'self_affects_entity',
                    'target_entities': ['_Related', '_Dependent']
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert '$self affects entity _Related, entity _Dependent;' in result


def test_child_field_affects_parent_field(jinja_env):
    """Test child field affects parent field pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'child_behaviors': [
                {
                    'entity_name': 'ZR_CHILD',
                    'alias': 'Child',
                    'parent_association': '_Root',
                    'persistent_table': 'zchild',
                    'etag_master': 'LocalLastChangedAt',
                    'field_mappings': [],
                    'side_effects': [
                        {
                            'type': 'field_affects_parent_field',
                            'source_field': 'ChildPieces',
                            'target_field': 'TotalPieces'
                        }
                    ]
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'field ChildPieces affects field _Root.TotalPieces;' in result


def test_child_action_affects_parent_field(jinja_env):
    """Test child action affects parent field pattern."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'child_behaviors': [
                {
                    'entity_name': 'ZR_CHILD',
                    'alias': 'Child',
                    'parent_association': '_Root',
                    'persistent_table': 'zchild',
                    'etag_master': 'LocalLastChangedAt',
                    'field_mappings': [],
                    'side_effects': [
                        {
                            'type': 'action_affects_parent_field',
                            'action': 'updateQuantity',
                            'target_field': 'TotalQuantity',
                            'additional_parent_fields': ['LastModified']
                        }
                    ]
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'action updateQuantity affects field _Root.TotalQuantity, field _Root.LastModified;' in result


def test_multiple_side_effects(jinja_env):
    """Test multiple side effects patterns together."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'field_affects_field',
                    'source_field': 'BeginDate',
                    'target_fields': ['DaysToTravel', 'EndDate']
                },
                {
                    'type': 'field_affects_entity',
                    'source_field': 'CustomerID',
                    'target_entity': '_Customer'
                },
                {
                    'type': 'action_affects_field',
                    'action': 'acceptTravel',
                    'target_fields': ['Status', 'AcceptedAt'],
                    'affects_permissions': True,
                    'permissions_type': 'action',
                    'permissions_target': 'rejectTravel'
                },
                {
                    'type': 'determine_action_affects_messages',
                    'action': 'validateDates',
                    'fields': ['BeginDate', 'EndDate']
                },
                {
                    'type': 'self_affects_permissions',
                    'permissions_type': 'update',
                    'permissions_target': '_Booking'
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert 'field BeginDate affects field DaysToTravel, field EndDate;' in result
    assert 'field CustomerID affects entity _Customer;' in result
    assert 'action acceptTravel affects field Status, field AcceptedAt, permissions ( action rejectTravel );' in result
    assert 'determine action validateDates executed on field BeginDate, field EndDate affects messages;' in result
    assert '$self affects permissions ( update _Booking );' in result


def test_additional_permissions(jinja_env):
    """Test multiple permissions in side effects."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'implementation_class': 'ZBP_R_TEST',
            'entity_name': 'ZR_TEST',
            'alias': 'Test',
            'side_effects': [
                {
                    'type': 'self_affects_permissions',
                    'permissions_type': 'action',
                    'permissions_target': 'approve',
                    'additional_permissions': [
                        {'type': 'action', 'target': 'reject'},
                        {'type': 'delete', 'target': '$self'}
                    ]
                }
            ]
        }
    }
    
    result = template.render(context)
    
    assert '$self affects permissions ( action approve ), permissions ( action reject ), permissions ( delete $self );' in result


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
