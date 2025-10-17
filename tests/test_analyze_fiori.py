"""
Test script for analyze_fiori_patterns MCP tool.

This script tests the analyze_fiori_patterns tool with a sample Fiori showcase repository.
"""

import asyncio
import json
from src.tools.analyze_fiori import analyze_fiori_patterns


async def test_analyze_fiori_patterns():
    """Test the analyze_fiori_patterns tool."""
    print("=" * 80)
    print("Testing analyze_fiori_patterns MCP Tool")
    print("=" * 80)
    
    # Test with SAP Fiori Elements Feature Showcase repository
    repository_url = "SAP-samples/fiori-elements-feature-showcase"
    branch = "main"
    
    print(f"\nAnalyzing Fiori repository: {repository_url}")
    print(f"Branch: {branch}")
    print("-" * 80)
    
    try:
        result = await analyze_fiori_patterns(
            repository_url=repository_url,
            branch=branch
        )
        
        print(f"\nStatus: {result['status']}")
        
        if result['status'] == 'success':
            print("\n✓ Analysis completed successfully!")
            
            # Print summary
            summary = result.get('summary', {})
            print(f"\nSummary:")
            print(f"  Total files: {summary.get('total_files', 0)}")
            print(f"  Total patterns: {summary.get('total_patterns', 0)}")
            
            # Print annotation counts
            annotation_counts = summary.get('annotation_counts', {})
            print(f"\nAnnotation Counts:")
            print(f"  Line Items: {annotation_counts.get('line_items', 0)}")
            print(f"  Field Groups: {annotation_counts.get('field_groups', 0)}")
            print(f"  Facets: {annotation_counts.get('facets', 0)}")
            print(f"  Header Info: {annotation_counts.get('header_info', 0)}")
            
            # Print feature categories
            feature_categories = summary.get('feature_categories', {})
            print(f"\nFeature Categories:")
            print(f"  List Report: {feature_categories.get('list_report', 0)}")
            print(f"  Object Page: {feature_categories.get('object_page', 0)}")
            print(f"  Header Patterns: {feature_categories.get('header_patterns', 0)}")
            print(f"  Content Patterns: {feature_categories.get('content_patterns', 0)}")
            
            # Print pattern types
            pattern_types = summary.get('pattern_types', {})
            if pattern_types:
                print(f"\nPattern Types:")
                for pattern_type, count in sorted(pattern_types.items(), key=lambda x: x[1], reverse=True):
                    print(f"  {pattern_type}: {count}")
            
            # Print annotation reference summary
            annotation_reference = result.get('annotation_reference', {})
            print(f"\nAnnotation Reference Guide:")
            for annotation_type, details in annotation_reference.items():
                example_count = len(details.get('examples', []))
                print(f"  {annotation_type}: {example_count} examples")
            
            # Print sample UI patterns
            ui_patterns = result.get('ui_patterns', {})
            
            # List report patterns
            list_report_patterns = ui_patterns.get('list_report', [])
            if list_report_patterns:
                print(f"\nList Report Patterns ({len(list_report_patterns)} found):")
                for i, pattern in enumerate(list_report_patterns[:3], 1):
                    print(f"  {i}. Entity: {pattern.get('entity_name', 'Unknown')}")
                    print(f"     File: {pattern.get('file_path', 'Unknown')}")
                    print(f"     Line Items: {len(pattern.get('line_items', []))}")
            
            # Object page patterns
            object_page_patterns = ui_patterns.get('object_page', [])
            if object_page_patterns:
                print(f"\nObject Page Patterns ({len(object_page_patterns)} found):")
                for i, pattern in enumerate(object_page_patterns[:3], 1):
                    print(f"  {i}. Entity: {pattern.get('entity_name', 'Unknown')}")
                    print(f"     File: {pattern.get('file_path', 'Unknown')}")
                    print(f"     Field Groups: {len(pattern.get('field_groups', []))}")
                    print(f"     Facets: {len(pattern.get('facets', []))}")
            
            # Save full result to file
            output_file = "test_analyze_fiori_result.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"\n✓ Full result saved to: {output_file}")
            
        else:
            print(f"\n✗ Analysis failed!")
            print(f"Error: {result.get('error', 'Unknown error')}")
    
    except Exception as e:
        print(f"\n✗ Test failed with exception!")
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    asyncio.run(test_analyze_fiori_patterns())
