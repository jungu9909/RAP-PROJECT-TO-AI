"""
Example usage of the Naming Convention Detector

This example demonstrates how to use the NamingConventionDetector to analyze
naming conventions across multiple SAP RAP files.
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.analyzers.naming_detector import NamingConventionDetector
from src.analyzers.cds_analyzer import CDSViewAnalyzer
import json


def example_basic_usage():
    """Basic usage example with sample data."""
    print("=" * 80)
    print("Example 1: Basic Usage with Sample Data")
    print("=" * 80)
    
    # Create detector instance
    detector = NamingConventionDetector()
    
    # Sample file analysis results (typically from CDS analyzer)
    sample_files = [
        {
            "entity_name": "ZI_TRAVEL_M",
            "view_type": "basic",
            "fields": [
                {"name": "TravelID", "alias": "TravelID", "is_key": True, "is_association": False},
                {"name": "AgencyID", "alias": "AgencyID", "is_association": False},
                {"name": "CustomerID", "alias": "CustomerID", "is_association": False},
                {"name": "_Agency", "alias": "_Agency", "is_association": True}
            ]
        },
        {
            "entity_name": "ZI_BOOKING_M",
            "view_type": "basic",
            "fields": [
                {"name": "BookingID", "alias": "BookingID", "is_key": True, "is_association": False},
                {"name": "TravelID", "alias": "TravelID", "is_association": False},
                {"name": "FlightDate", "alias": "FlightDate", "is_association": False}
            ]
        },
        {
            "entity_name": "ZC_TRAVEL_M",
            "view_type": "consumption",
            "fields": [
                {"name": "TravelID", "alias": "TravelID", "is_key": True, "is_association": False},
                {"name": "Description", "alias": "Description", "is_association": False},
                {"name": "TotalPrice", "alias": "TotalPrice", "is_association": False}
            ]
        }
    ]
    
    # Detect naming patterns
    result = detector.detect_patterns(sample_files)
    
    # Print results
    print(f"\nEntity Prefix Pattern: {result['entity_prefix']}")
    print(f"View Naming Convention: {result['view_naming']}")
    print(f"Field Naming Pattern: {result['field_naming']}")
    print(f"Consistency Score: {result['consistency_score']:.2f}")
    
    print("\n--- Entity Patterns ---")
    for pattern, details in result['entity_patterns']['patterns'].items():
        print(f"  {pattern}: {details['count']} ({details['percentage']}%)")
        print(f"    Examples: {', '.join(details['examples'][:3])}")
    
    print("\n--- Field Patterns ---")
    for pattern, details in result['field_patterns']['patterns'].items():
        print(f"  {pattern}: {details['count']} ({details['percentage']}%)")
        print(f"    Examples: {', '.join(details['examples'][:3])}")
    
    print("\n--- Recommendations ---")
    for i, recommendation in enumerate(result['recommendations'], 1):
        print(f"  {i}. {recommendation}")
    
    print()


def example_inconsistent_naming():
    """Example with inconsistent naming conventions."""
    print("=" * 80)
    print("Example 2: Detecting Inconsistent Naming")
    print("=" * 80)
    
    detector = NamingConventionDetector()
    
    # Sample files with inconsistent naming
    inconsistent_files = [
        {
            "entity_name": "ZI_TRAVEL_M",
            "view_type": "basic",
            "fields": [
                {"name": "TravelID", "is_association": False},
                {"name": "agency_id", "is_association": False},  # snake_case
                {"name": "CUSTOMER_ID", "is_association": False}  # UPPER_CASE
            ]
        },
        {
            "entity_name": "I_BOOKING",  # Different prefix pattern
            "view_type": "basic",
            "fields": [
                {"name": "bookingId", "is_association": False},  # camelCase
                {"name": "travel_id", "is_association": False}   # snake_case
            ]
        },
        {
            "entity_name": "CustomTravel",  # No standard prefix
            "view_type": "consumption",
            "fields": [
                {"name": "Id", "is_association": False}
            ]
        }
    ]
    
    result = detector.detect_patterns(inconsistent_files)
    
    print(f"\nConsistency Score: {result['consistency_score']:.2f}")
    print(f"Entity Prefix Pattern: {result['entity_prefix']}")
    print(f"Field Naming Pattern: {result['field_naming']}")
    
    print("\n--- Issues Detected ---")
    entity_patterns = result['entity_patterns']['patterns']
    if len(entity_patterns) > 2:
        print(f"  ⚠ Multiple entity naming patterns detected: {len(entity_patterns)}")
    
    field_patterns = result['field_patterns']['patterns']
    if len(field_patterns) > 2:
        print(f"  ⚠ Multiple field naming patterns detected: {len(field_patterns)}")
    
    if result['consistency_score'] < 0.7:
        print(f"  ⚠ Low consistency score: {result['consistency_score']:.2f}")
    
    print("\n--- Recommendations ---")
    for i, recommendation in enumerate(result['recommendations'], 1):
        print(f"  {i}. {recommendation}")
    
    print()


def example_sap_standard_naming():
    """Example with SAP standard naming conventions."""
    print("=" * 80)
    print("Example 3: SAP Standard Naming Conventions")
    print("=" * 80)
    
    detector = NamingConventionDetector()
    
    # Sample files following SAP standard naming
    sap_standard_files = [
        {
            "entity_name": "I_Product",
            "view_type": "basic",
            "fields": [
                {"name": "Product", "is_key": True, "is_association": False},
                {"name": "ProductType", "is_association": False},
                {"name": "ProductGroup", "is_association": False}
            ]
        },
        {
            "entity_name": "I_SalesOrder",
            "view_type": "basic",
            "fields": [
                {"name": "SalesOrder", "is_key": True, "is_association": False},
                {"name": "SalesOrderType", "is_association": False}
            ]
        },
        {
            "entity_name": "C_Product",
            "view_type": "consumption",
            "fields": [
                {"name": "Product", "is_key": True, "is_association": False},
                {"name": "ProductName", "is_association": False}
            ]
        }
    ]
    
    result = detector.detect_patterns(sap_standard_files)
    
    print(f"\nConsistency Score: {result['consistency_score']:.2f}")
    print(f"Entity Prefix Pattern: {result['entity_prefix']}")
    print(f"View Naming Convention: {result['view_naming']}")
    print(f"Field Naming Pattern: {result['field_naming']}")
    
    print("\n--- Pattern Analysis ---")
    print(f"  Entity Consistency: {result['entity_patterns']['consistency']:.2f}")
    print(f"  View Naming Consistency: {result['view_naming_details']['consistency']:.2f}")
    print(f"  Field Consistency: {result['field_patterns']['consistency']:.2f}")
    
    print("\n--- Recommendations ---")
    for i, recommendation in enumerate(result['recommendations'], 1):
        print(f"  {i}. {recommendation}")
    
    print()


def example_with_cds_analyzer():
    """Example integrating with CDS analyzer."""
    print("=" * 80)
    print("Example 4: Integration with CDS Analyzer")
    print("=" * 80)
    
    # Sample CDS view content
    cds_views = {
        "ZI_TRAVEL_M.cds": """
@EndUserText.label: 'Travel View'
@AccessControl.authorizationCheck: #CHECK
define root view entity ZI_TRAVEL_M
  as select from /dmo/travel as Travel
  association [0..1] to /DMO/I_Agency as _Agency
    on $projection.AgencyID = _Agency.AgencyID
{
  key travel_id as TravelID,
      agency_id as AgencyID,
      customer_id as CustomerID,
      begin_date as BeginDate,
      end_date as EndDate,
      _Agency
}
        """,
        "ZC_TRAVEL_M.cds": """
@EndUserText.label: 'Travel Consumption View'
@Metadata.allowExtensions: true
define view entity ZC_TRAVEL_M
  as projection on ZI_TRAVEL_M
{
  key TravelID,
      AgencyID,
      CustomerID,
      BeginDate,
      EndDate,
      _Agency
}
        """
    }
    
    # Analyze CDS views
    cds_analyzer = CDSViewAnalyzer()
    analyzed_files = []
    
    for file_path, content in cds_views.items():
        result = cds_analyzer.analyze(content, file_path)
        analyzed_files.append(result)
        print(f"\nAnalyzed: {file_path}")
        print(f"  Entity: {result['entity_name']}")
        print(f"  View Type: {result['view_type']}")
        print(f"  Fields: {len(result['fields'])}")
    
    # Detect naming conventions
    naming_detector = NamingConventionDetector()
    naming_result = naming_detector.detect_patterns(analyzed_files)
    
    print("\n--- Naming Convention Analysis ---")
    print(f"Entity Prefix: {naming_result['entity_prefix']}")
    print(f"Field Naming: {naming_result['field_naming']}")
    print(f"Consistency Score: {naming_result['consistency_score']:.2f}")
    
    print("\n--- Recommendations ---")
    for i, recommendation in enumerate(naming_result['recommendations'], 1):
        print(f"  {i}. {recommendation}")
    
    print()


def example_json_output():
    """Example showing JSON output format."""
    print("=" * 80)
    print("Example 5: JSON Output Format")
    print("=" * 80)
    
    detector = NamingConventionDetector()
    
    sample_files = [
        {
            "entity_name": "ZI_TRAVEL_M",
            "view_type": "basic",
            "fields": [
                {"name": "TravelID", "is_association": False},
                {"name": "AgencyID", "is_association": False}
            ]
        }
    ]
    
    result = detector.detect_patterns(sample_files)
    
    # Convert to JSON
    json_output = json.dumps(result, indent=2)
    
    print("\nJSON Output:")
    print(json_output)
    print()


def main():
    """Run all examples."""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "Naming Convention Detector Examples" + " " * 23 + "║")
    print("╚" + "=" * 78 + "╝")
    print()
    
    try:
        example_basic_usage()
        example_inconsistent_naming()
        example_sap_standard_naming()
        example_with_cds_analyzer()
        example_json_output()
        
        print("=" * 80)
        print("All examples completed successfully!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error running examples: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

