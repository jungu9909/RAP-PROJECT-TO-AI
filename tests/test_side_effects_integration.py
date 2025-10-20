"""
Integration test for side effects patterns - complete Travel-Booking scenario.

This test verifies that all side effects patterns work together in a realistic scenario.
"""

import pytest
from jinja2 import Environment, FileSystemLoader
import os


@pytest.fixture
def jinja_env():
    """Create Jinja2 environment with templates directory."""
    template_dir = os.path.join(os.path.dirname(__file__), '..', 'templates')
    return Environment(loader=FileSystemLoader(template_dir))


def test_complete_travel_booking_scenario(jinja_env):
    """Test complete Travel-Booking scenario with all side effects patterns."""
    template = jinja_env.get_template('behavior/behavior_definition.bdef.j2')
    
    context = {
        'behavior': {
            'scenario': 'managed',
            'strict_mode': 2,
            'with_draft': True,
            'implementation_class': 'ZBP_R_TRAVEL',
            'entity_name': 'ZR_TRAVEL',
            'alias': 'Travel',
            'persistent_table': 'ztravel',
            'draft_table': 'ztravel_d',
            'etag_master': 'LocalLastChangedAt',
            'lock_master': 'total etag LastChangedAt',
            'authorization_master': 'instance',
            'early_numbering': True,
            'create_enabled': True,
            'update_enabled': True,
            'delete_enabled': True,
            'draft_actions': True,
            'draft_determine_action_prepare': True,
            'prepare_validations': [
                {'name': 'validateDates'},
                {'name': 'validateCustomer'}
            ],
            'side_effects': [
                # Field affects field
                {
                    'type': 'field_affects_field',
                    'source_field': 'BeginDate',
                    'target_fields': ['DaysToTravel', 'EndDate']
                },
                # Field affects entity
                {
                    'type': 'field_affects_entity',
                    'source_field': 'CustomerID',
                    'target_entities': ['_Customer']
                },
                # Action affects field with permissions
                {
                    'type': 'action_affects_field',
                    'action': 'acceptTravel',
                    'target_fields': ['Status', 'AcceptedAt'],
                    'affects_permissions': True,
                    'permissions_type': 'action',
                    'permissions_target': 'rejectTravel'
                },
                # Action affects $self
                {
                    'type': 'action_affects_self',
                    'action': 'recalculateTotalPrice'
                },
                # Determine action affects messages
                {
                    'type': 'determine_action_affects_messages',
                    'action': 'validateDates',
                    'fields': ['BeginDate', 'EndDate']
                },
                # Determine action affects field (from child)
                {
                    'type': 'determine_action_affects_field',
                    'action': 'updateTotalPrice',
                    'source_entity': '_Booking',
                    'target_fields': ['TotalPrice']
                },
                # $self affects permissions
                {
                    'type': 'self_affects_permissions',
                    'permissions_type': 'update',
                    'permissions_target': '_Booking'
                }
            ],
            'child_behaviors': [
                {
                    'entity_name': 'ZR_BOOKING',
                    'alias': 'Booking',
                    'parent_association': '_Travel',
                    'persistent_table': 'zbooking',
                    'draft_table': 'zbooking_d',
                    'etag_master': 'LocalLastChangedAt',
                    'late_numbering': True,
                    'update_enabled': True,
                    'delete_enabled': True,
                    'field_mappings': [
                        {'cds_field': 'TravelID', 'db_field': 'travel_id'},
                        {'cds_field': 'BookingID', 'db_field': 'booking_id'}
                    ],
                    'side_effects': [
                        # Child field affects parent field
                        {
                            'type': 'field_affects_parent_field',
                            'source_field': 'FlightPrice',
                            'target_field': 'TotalPrice'
                        },
                        # Child field affects own fields
                        {
                            'type': 'field_affects_field',
                            'source_field': 'CarrierID',
                            'target_fields': ['ConnectionID', 'FlightDate']
                        },
                        # Child action affects parent field
                        {
                            'type': 'action_affects_parent_field',
                            'action': 'cancelBooking',
                            'target_field': 'TotalPrice',
                            'additional_parent_fields': ['Status']
                        }
                    ]
                }
            ]
        }
    }
    
    result = template.render(context)
    
    # Verify root entity side effects
    assert 'side effects' in result
    assert 'field BeginDate affects field DaysToTravel, field EndDate;' in result
    assert 'field CustomerID affects entity _Customer;' in result
    assert 'action acceptTravel affects field Status, field AcceptedAt, permissions ( action rejectTravel );' in result
    assert 'action recalculateTotalPrice affects $self;' in result
    assert 'determine action validateDates executed on field BeginDate, field EndDate affects messages;' in result
    assert 'determine action updateTotalPrice executed on entity _Booking affects field TotalPrice;' in result
    assert '$self affects permissions ( update _Booking );' in result
    
    # Verify child entity side effects
    assert 'define behavior for ZR_BOOKING alias Booking' in result
    assert 'field FlightPrice affects field _Travel.TotalPrice;' in result
    assert 'field CarrierID affects field ConnectionID, field FlightDate;' in result
    assert 'action cancelBooking affects field _Travel.TotalPrice, field _Travel.Status;' in result
    
    # Verify other behavior features
    assert 'strict ( 2 );' in result
    assert 'with draft;' in result
    assert 'early numbering' in result
    assert 'late numbering' in result
    assert 'draft determine action Prepare' in result
    
    print("\n✅ Complete Travel-Booking scenario test passed!")
    print("\n📋 Generated Behavior Definition Preview:")
    print("=" * 80)
    print(result[:2000])  # Print first 2000 characters
    print("...")
    print("=" * 80)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
