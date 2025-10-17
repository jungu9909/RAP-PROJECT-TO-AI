"""
UI Annotation Analyzer Example

This example demonstrates how to use the UIAnnotationAnalyzer to analyze
UI annotations in SAP RAP CDS views.
"""

import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.analyzers.ui_analyzer import UIAnnotationAnalyzer
import json


def main():
    """Main function demonstrating UI Annotation Analyzer usage."""
    
    # Sample CDS view with comprehensive UI annotations
    sample_cds_content = """
@EndUserText.label: 'Travel Consumption View'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true

@UI.headerInfo: {
    typeName: 'Travel',
    typeNamePlural: 'Travels',
    title: { value: 'TravelID' },
    description: { value: 'Description' },
    imageUrl: 'ImageURL'
}

@UI.facet: [
    {
        id: 'TravelHeaderFacet',
        purpose: #HEADER,
        type: #DATAPOINT_REFERENCE,
        targetQualifier: 'TotalPrice',
        position: 10
    },
    {
        id: 'GeneralInfo',
        purpose: #STANDARD,
        type: #IDENTIFICATION_REFERENCE,
        label: 'General Information',
        position: 10
    },
    {
        id: 'AdminData',
        purpose: #STANDARD,
        type: #FIELDGROUP_REFERENCE,
        targetQualifier: 'AdminGroup',
        label: 'Administrative Data',
        position: 20
    },
    {
        id: 'BookingItems',
        purpose: #STANDARD,
        type: #LINEITEM_REFERENCE,
        targetElement: '_Booking',
        label: 'Bookings',
        position: 30
    }
]

define root view entity ZC_TRAVEL_M
  as projection on ZI_TRAVEL_M
{
      @UI.lineItem: [{ position: 10, importance: #HIGH }]
      @UI.identification: [{ position: 10 }]
      @UI.selectionField: [{ position: 10 }]
  key TravelID,
  
      @UI.lineItem: [{ position: 20, importance: #HIGH, label: 'Agency' }]
      @UI.identification: [{ position: 20 }]
      @UI.fieldGroup: [{ qualifier: 'AdminGroup', position: 10 }]
      AgencyID,
      
      @UI.lineItem: [{ position: 30, importance: #HIGH }]
      @UI.identification: [{ position: 30 }]
      @UI.selectionField: [{ position: 20 }]
      CustomerID,
      
      @UI.lineItem: [{ position: 40 }]
      @UI.identification: [{ position: 40 }]
      BeginDate,
      
      @UI.lineItem: [{ position: 50 }]
      @UI.identification: [{ position: 50 }]
      EndDate,
      
      @UI.lineItem: [{ 
          position: 60, 
          importance: #HIGH,
          criticality: 'OverallStatusCriticality',
          criticalityRepresentation: #WITH_ICON
      }]
      @UI.fieldGroup: [{ qualifier: 'AdminGroup', position: 20 }]
      @UI.selectionField: [{ position: 30 }]
      OverallStatus,
      
      @UI.lineItem: [{ position: 70, importance: #HIGH }]
      @UI.identification: [{ position: 60 }]
      TotalPrice,
      
      @UI.lineItem: [{ position: 80 }]
      @UI.identification: [{ position: 70 }]
      CurrencyCode,
      
      @UI.lineItem: [{ position: 90, type: #FOR_ACTION, dataAction: 'acceptTravel', label: 'Accept' }]
      @UI.lineItem: [{ position: 100, type: #FOR_ACTION, dataAction: 'rejectTravel', label: 'Reject' }]
      Description,
      
      @UI.fieldGroup: [{ qualifier: 'AdminGroup', position: 30 }]
      CreatedBy,
      
      @UI.fieldGroup: [{ qualifier: 'AdminGroup', position: 40 }]
      CreatedAt,
      
      @UI.fieldGroup: [{ qualifier: 'AdminGroup', position: 50 }]
      LastChangedBy,
      
      @UI.fieldGroup: [{ qualifier: 'AdminGroup', position: 60 }]
      LastChangedAt,
      
      /* Associations */
      _Agency,
      _Customer,
      _Booking
}
"""
    
    print("=" * 80)
    print("UI Annotation Analyzer Example")
    print("=" * 80)
    print()
    
    # Create analyzer instance
    analyzer = UIAnnotationAnalyzer()
    
    # Analyze the CDS view
    print("Analyzing CDS view with UI annotations...")
    result = analyzer.analyze(sample_cds_content, "ZC_TRAVEL_M.cds")
    
    # Display results
    print(f"\nFile: {result['file_path']}")
    print(f"Entity: {result['entity_name']}")
    print()
    
    # Display UI.lineItem annotations
    print("-" * 80)
    print("UI.lineItem Annotations:")
    print("-" * 80)
    line_items = result['ui_line_items']
    print(f"Found {len(line_items)} lineItem annotations")
    print()
    
    for i, item in enumerate(line_items[:5], 1):  # Show first 5
        print(f"{i}. Field: {item['field']}")
        print(f"   Position: {item['position']}")
        if item.get('importance'):
            print(f"   Importance: {item['importance']}")
        if item.get('label'):
            print(f"   Label: {item['label']}")
        if item.get('criticality'):
            print(f"   Criticality: {item['criticality']}")
        if item.get('type'):
            print(f"   Type: {item['type']}")
        print()
    
    if len(line_items) > 5:
        print(f"... and {len(line_items) - 5} more")
        print()
    
    # Display UI.fieldGroup annotations
    print("-" * 80)
    print("UI.fieldGroup Annotations:")
    print("-" * 80)
    field_groups = result['ui_field_groups']
    print(f"Found {len(field_groups)} fieldGroup annotations")
    print()
    
    # Group by qualifier
    qualifiers = {}
    for fg in field_groups:
        qualifier = fg.get('qualifier', 'None')
        if qualifier not in qualifiers:
            qualifiers[qualifier] = []
        qualifiers[qualifier].append(fg)
    
    for qualifier, fields in qualifiers.items():
        print(f"Qualifier: {qualifier}")
        for field in fields:
            print(f"  - {field['field']} (position: {field['position']})")
        print()
    
    # Display UI.facet annotations
    print("-" * 80)
    print("UI.facet Annotations:")
    print("-" * 80)
    facets = result['ui_facets']
    print(f"Found {len(facets)} facet annotations")
    print()
    
    for i, facet in enumerate(facets, 1):
        print(f"{i}. ID: {facet['id']}")
        print(f"   Type: {facet['type']}")
        print(f"   Purpose: {facet['purpose']}")
        if facet.get('label'):
            print(f"   Label: {facet['label']}")
        if facet.get('targetQualifier'):
            print(f"   Target Qualifier: {facet['targetQualifier']}")
        if facet.get('targetElement'):
            print(f"   Target Element: {facet['targetElement']}")
        print()
    
    # Display UI.headerInfo annotation
    print("-" * 80)
    print("UI.headerInfo Annotation:")
    print("-" * 80)
    header_info = result['ui_header_info']
    if header_info:
        print(json.dumps(header_info, indent=2))
    else:
        print("No headerInfo found")
    print()
    
    # Display detected patterns
    print("-" * 80)
    print("Detected UI Patterns:")
    print("-" * 80)
    patterns = result['patterns']
    print(f"Found {len(patterns)} patterns:")
    for pattern in patterns:
        print(f"  - {pattern}")
    print()
    
    # Pattern analysis
    print("-" * 80)
    print("Pattern Analysis:")
    print("-" * 80)
    
    if "list_report" in patterns:
        print("✓ This view is configured for List Report")
        if "list_with_criticality" in patterns:
            print("  - Includes criticality indicators")
        if "list_with_actions" in patterns:
            print("  - Includes inline actions")
    
    if "object_page" in patterns:
        print("✓ This view is configured for Object Page")
        if "object_page_with_groups" in patterns:
            print("  - Uses field groups for organization")
        if "object_page_with_sections" in patterns:
            print("  - Has multiple sections")
        if "object_page_with_tables" in patterns:
            print("  - Includes embedded tables")
    
    if "with_header_info" in patterns:
        print("✓ This view has header information configured")
        if "with_dynamic_title" in patterns:
            print("  - Uses dynamic title")
        if "with_header_image" in patterns:
            print("  - Includes header image")
    
    if "full_fiori_elements" in patterns:
        print("✓ This is a complete Fiori Elements application")
    
    print()
    
    # Summary statistics
    print("-" * 80)
    print("Summary Statistics:")
    print("-" * 80)
    print(f"Total UI.lineItem annotations: {len(line_items)}")
    print(f"Total UI.fieldGroup annotations: {len(field_groups)}")
    print(f"Total UI.facet annotations: {len(facets)}")
    print(f"Unique field group qualifiers: {len(qualifiers)}")
    print(f"Detected patterns: {len(patterns)}")
    print()
    
    print("=" * 80)
    print("Analysis Complete!")
    print("=" * 80)


if __name__ == "__main__":
    main()
