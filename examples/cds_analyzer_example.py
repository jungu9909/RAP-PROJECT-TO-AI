"""
Example usage of the CDS View Analyzer

This script demonstrates how to use the CDSViewAnalyzer to analyze
CDS view files and extract patterns.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.analyzers import CDSViewAnalyzer


def main():
    """Main example function."""
    
    # Create analyzer instance
    analyzer = CDSViewAnalyzer()
    
    print("=" * 80)
    print("CDS View Analyzer Example")
    print("=" * 80)
    
    # Example 1: Analyze a basic interface view
    print("\n1. Analyzing Basic Interface View (ZI_TRAVEL_M)")
    print("-" * 80)
    
    basic_view_path = Path(__file__).parent.parent / "tests" / "fixtures" / "sample_cds_view.cds"
    with open(basic_view_path, 'r', encoding='utf-8') as f:
        basic_content = f.read()
    
    basic_result = analyzer.analyze(basic_content, str(basic_view_path))
    
    print(f"Entity Name: {basic_result['entity_name']}")
    print(f"View Type: {basic_result['view_type']}")
    print(f"Naming Pattern: {basic_result['naming_pattern']}")
    print(f"\nAnnotations ({len(basic_result['annotations'])}):")
    for ann in basic_result['annotations'][:5]:  # Show first 5
        print(f"  - {ann['name']}: {ann['value']}")
    
    print(f"\nAssociations ({len(basic_result['associations'])}):")
    for assoc in basic_result['associations']:
        print(f"  - {assoc['alias']} -> {assoc['target_entity']} [{assoc['cardinality']}]")
        if assoc['on_condition']:
            print(f"    ON: {assoc['on_condition']}")
    
    print(f"\nFields ({len(basic_result['fields'])}):")
    for field in basic_result['fields'][:5]:  # Show first 5
        key_marker = " [KEY]" if field['is_key'] else ""
        assoc_marker = " [ASSOCIATION]" if field['is_association'] else ""
        print(f"  - {field['name']}{key_marker}{assoc_marker}")
        if not field['is_association'] and field['source'] != field['name']:
            print(f"    Source: {field['source']}")
    
    # Example 2: Analyze a consumption view
    print("\n\n2. Analyzing Consumption View (ZC_TRAVEL_M)")
    print("-" * 80)
    
    consumption_view_path = Path(__file__).parent.parent / "tests" / "fixtures" / "sample_consumption_view.cds"
    with open(consumption_view_path, 'r', encoding='utf-8') as f:
        consumption_content = f.read()
    
    consumption_result = analyzer.analyze(consumption_content, str(consumption_view_path))
    
    print(f"Entity Name: {consumption_result['entity_name']}")
    print(f"View Type: {consumption_result['view_type']}")
    print(f"Naming Pattern: {consumption_result['naming_pattern']}")
    
    # Filter UI annotations
    ui_annotations = [ann for ann in consumption_result['annotations'] if ann['name'].startswith('UI')]
    print(f"\nUI Annotations ({len(ui_annotations)}):")
    for ann in ui_annotations:
        print(f"  - {ann['name']}")
        if ann['parameters']:
            print(f"    Parameters: {ann['parameters']}")
    
    # Example 3: Extract only annotations
    print("\n\n3. Extracting Only Annotations")
    print("-" * 80)
    
    annotations = analyzer.extract_annotations(basic_content)
    print(f"Total annotations found: {len(annotations)}")
    
    # Group by prefix
    annotation_groups = {}
    for ann in annotations:
        prefix = ann['name'].split('.')[0]
        if prefix not in annotation_groups:
            annotation_groups[prefix] = []
        annotation_groups[prefix].append(ann['name'])
    
    print("\nAnnotations by category:")
    for prefix, names in annotation_groups.items():
        print(f"  {prefix}: {len(names)} annotation(s)")
        for name in names:
            print(f"    - {name}")
    
    # Example 4: Extract only associations
    print("\n\n4. Extracting Only Associations")
    print("-" * 80)
    
    associations = analyzer.extract_associations(basic_content)
    print(f"Total associations found: {len(associations)}")
    
    for assoc in associations:
        print(f"\nAssociation: {assoc['alias']}")
        print(f"  Target: {assoc['target_entity']}")
        print(f"  Cardinality: {assoc['cardinality']}")
        if assoc['on_condition']:
            print(f"  Condition: {assoc['on_condition']}")
    
    # Example 5: Analyze inline CDS content
    print("\n\n5. Analyzing Inline CDS Content")
    print("-" * 80)
    
    inline_cds = """
    @EndUserText.label: 'Product View'
    @AccessControl.authorizationCheck: #CHECK
    define view entity I_Product
      as select from product
    {
      key product_id as ProductID,
          product_name as ProductName,
          price as Price,
          currency as Currency
    }
    """
    
    inline_result = analyzer.analyze(inline_cds, "inline_example.cds")
    
    print(f"Entity Name: {inline_result['entity_name']}")
    print(f"View Type: {inline_result['view_type']}")
    print(f"Naming Pattern: {inline_result['naming_pattern']}")
    print(f"Fields: {[f['name'] for f in inline_result['fields']]}")
    
    # Example 6: Demonstrate error handling
    print("\n\n6. Error Handling Example")
    print("-" * 80)
    
    invalid_content = "This is not a valid CDS view"
    error_result = analyzer.analyze(invalid_content, "invalid.cds")
    
    print(f"Entity Name: {error_result['entity_name']}")
    print(f"Has Error: {'error' in error_result}")
    if 'error' in error_result:
        print(f"Error Message: {error_result['error']}")
    
    print("\n" + "=" * 80)
    print("Example completed successfully!")
    print("=" * 80)


if __name__ == "__main__":
    main()
