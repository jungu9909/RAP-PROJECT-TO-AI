"""
Example usage of BehaviorDefinitionAnalyzer

This script demonstrates how to use the BehaviorDefinitionAnalyzer to analyze
SAP RAP behavior definition files and extract patterns.
"""

import sys
from pathlib import Path

# Add parent directory to path to import src module
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.analyzers.behavior_analyzer import BehaviorDefinitionAnalyzer


def main():
    """Main function demonstrating behavior analyzer usage."""
    
    # Create analyzer instance
    analyzer = BehaviorDefinitionAnalyzer()
    
    # Example 1: Analyze a managed behavior definition
    print("=" * 80)
    print("Example 1: Managed Behavior Definition")
    print("=" * 80)
    
    managed_behavior = """
managed implementation in class zbp_i_travel_m unique;
strict ( 2 );

define behavior for ZI_TRAVEL_M alias Travel
persistent table /dmo/travel
lock master
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;
  
  field ( readonly ) TravelID, LocalLastChangedAt;
  field ( mandatory ) AgencyID, CustomerID;
  
  action acceptTravel result [1] $self;
  action rejectTravel;
  internal action recalculateTotalPrice;
  
  validation validateAgency on save { field AgencyID; create; }
  validation validateDates on save { field BeginDate, EndDate; }
  
  determination calculateTotalPrice on modify { field BookingFee, CurrencyCode; }
  determination setInitialStatus on save { create; }
  
  association _Booking { create; }
}
"""
    
    result = analyzer.analyze(managed_behavior, "zi_travel_m.bdef")
    
    print(f"\nEntity Name: {result['entity_name']}")
    print(f"Behavior Type: {result['behavior_type']}")
    print(f"\nFeatures: {', '.join(result['features'])}")
    
    print(f"\nActions ({len(result['actions'])}):")
    for action in result['actions']:
        action_type = []
        if action['is_internal']:
            action_type.append("internal")
        if action['is_factory']:
            action_type.append("factory")
        type_str = f" ({', '.join(action_type)})" if action_type else ""
        print(f"  - {action['name']}{type_str}")
        if action['parameters']:
            print(f"    Parameters: {action['parameters']}")
        if action['result']:
            print(f"    Result: [{action['result']}]")
    
    print(f"\nValidations ({len(result['validations'])}):")
    for validation in result['validations']:
        print(f"  - {validation['name']} (on {validation['trigger']})")
        if validation['fields']:
            print(f"    Fields: {', '.join(validation['fields'])}")
        if validation['operations']:
            print(f"    Operations: {', '.join(validation['operations'])}")
    
    print(f"\nDeterminations ({len(result['determinations'])}):")
    for determination in result['determinations']:
        print(f"  - {determination['name']} (on {determination['trigger']})")
        if determination['fields']:
            print(f"    Fields: {', '.join(determination['fields'])}")
        if determination['operations']:
            print(f"    Operations: {', '.join(determination['operations'])}")
    
    # Example 2: Analyze an unmanaged behavior definition
    print("\n" + "=" * 80)
    print("Example 2: Unmanaged Behavior Definition")
    print("=" * 80)
    
    unmanaged_behavior = """
unmanaged implementation in class zbp_i_custom unique;

define behavior for ZI_CUSTOM_ENTITY alias CustomEntity
{
  create;
  update ( features : instance );
  delete;
  
  action processData parameter ZI_PROCESS_PARAM result [0..*] ZI_RESULT;
  factory action createFromTemplate parameter ZI_TEMPLATE;
  
  validation checkData on save { field DataField; }
}
"""
    
    result = analyzer.analyze(unmanaged_behavior, "zi_custom_entity.bdef")
    
    print(f"\nEntity Name: {result['entity_name']}")
    print(f"Behavior Type: {result['behavior_type']}")
    
    print(f"\nActions ({len(result['actions'])}):")
    for action in result['actions']:
        action_type = []
        if action['is_internal']:
            action_type.append("internal")
        if action['is_factory']:
            action_type.append("factory")
        type_str = f" ({', '.join(action_type)})" if action_type else ""
        print(f"  - {action['name']}{type_str}")
        if action['parameters']:
            print(f"    Parameters: {action['parameters']}")
        if action['result']:
            print(f"    Result: [{action['result']}]")
    
    # Example 3: Analyze a projection behavior definition
    print("\n" + "=" * 80)
    print("Example 3: Projection Behavior Definition")
    print("=" * 80)
    
    projection_behavior = """
projection;

define behavior for ZC_TRAVEL_M alias TravelProjection
use etag
{
  use create;
  use update;
  use delete;
  
  use action acceptTravel;
  use action rejectTravel;
  
  use association _Booking;
}
"""
    
    result = analyzer.analyze(projection_behavior, "zc_travel_m.bdef")
    
    print(f"\nEntity Name: {result['entity_name']}")
    print(f"Behavior Type: {result['behavior_type']}")
    print(f"Features: {', '.join(result['features'])}")
    
    # Example 4: Analyze behavior with comprehensive features
    print("\n" + "=" * 80)
    print("Example 4: Behavior with Comprehensive Features")
    print("=" * 80)
    
    comprehensive_behavior = """
managed implementation in class zbp_i_booking unique;
strict ( 2 );
with draft;

define behavior for ZI_BOOKING_M alias Booking
persistent table /dmo/booking
draft table /dmo/booking_d
lock master
authorization master ( instance )
etag master LocalLastChangedAt
early numbering
{
  create;
  update;
  delete;
  
  field ( readonly ) BookingID;
  field ( mandatory ) CustomerID, CarrierID, ConnectionID;
  
  action confirmBooking result [1] $self;
  
  validation validateCustomer on save { field CustomerID; create; update; }
  validation validateConnection on save { field CarrierID, ConnectionID; }
  
  determination calculatePrice on modify { field CarrierID, ConnectionID; }
  
  side effects { field CarrierID affects field FlightPrice; }
  
  association _Travel;
}
"""
    
    result = analyzer.analyze(comprehensive_behavior, "zi_booking_m.bdef")
    
    print(f"\nEntity Name: {result['entity_name']}")
    print(f"Behavior Type: {result['behavior_type']}")
    print(f"\nFeatures ({len(result['features'])}):")
    for feature in result['features']:
        print(f"  - {feature}")
    
    print(f"\nValidations ({len(result['validations'])}):")
    for validation in result['validations']:
        print(f"  - {validation['name']}")
        print(f"    Trigger: {validation['trigger']}")
        print(f"    Fields: {', '.join(validation['fields'])}")
        print(f"    Operations: {', '.join(validation['operations'])}")


if __name__ == "__main__":
    main()
