"""
Test script for generate_standards_guide MCP tool.

This script tests the generate_standards_guide tool by:
1. Running analysis tools to populate the cache
2. Generating a standards guide from cached results
3. Verifying the output
"""

import asyncio
import json
from src.tools.analyze_official import analyze_official_guide
from src.tools.analyze_custom import analyze_custom_project
from src.tools.analyze_fiori import analyze_fiori_patterns
from src.tools.generate_guide import generate_standards_guide


async def test_generate_guide():
    """Test the generate_standards_guide tool."""
    
    print("=" * 80)
    print("Testing generate_standards_guide MCP Tool")
    print("=" * 80)
    print()
    
    # Step 1: Run official guide analysis (if not already cached)
    print("Step 1: Analyzing official SAP RAP guide...")
    print("-" * 80)
    
    official_result = await analyze_official_guide(
        repository_url="SAP-samples/abap-platform-rap-workshops",
        branch="main"
    )
    
    print(f"Status: {official_result['status']}")
    if official_result['status'] == 'success':
        print(f"Patterns found: {official_result['summary']['patterns_found']}")
        print(f"CDS views: {official_result['summary']['cds_view_count']}")
        print(f"Behavior definitions: {official_result['summary']['behavior_definition_count']}")
    else:
        print(f"Error: {official_result.get('error', 'Unknown error')}")
    print()
    
    # Step 2: Run custom project analysis (if not already cached)
    print("Step 2: Analyzing custom project...")
    print("-" * 80)
    
    custom_result = await analyze_custom_project(
        repository_url="SAP-samples/abap-platform-rap100",
        branch="main",
        compare_with_official=True
    )
    
    print(f"Status: {custom_result['status']}")
    if custom_result['status'] == 'success':
        print(f"Patterns found: {custom_result['summary']['patterns_found']}")
        print(f"Naming consistency: {custom_result['summary']['naming_consistency_score']:.0%}")
        print(f"Deviations: {custom_result['summary']['deviation_count']}")
    else:
        print(f"Error: {custom_result.get('error', 'Unknown error')}")
    print()
    
    # Step 3: Run Fiori patterns analysis (if not already cached)
    print("Step 3: Analyzing Fiori patterns...")
    print("-" * 80)
    
    fiori_result = await analyze_fiori_patterns(
        repository_url="SAP-samples/fiori-elements-feature-showcase",
        branch="main"
    )
    
    print(f"Status: {fiori_result['status']}")
    if fiori_result['status'] == 'success':
        print(f"Total patterns: {fiori_result['summary']['total_patterns']}")
        print(f"List report patterns: {fiori_result['summary']['list_report_count']}")
        print(f"Object page patterns: {fiori_result['summary']['object_page_count']}")
    else:
        print(f"Error: {fiori_result.get('error', 'Unknown error')}")
    print()
    
    # Step 4: Generate standards guide (markdown format)
    print("Step 4: Generating standards guide (markdown)...")
    print("-" * 80)
    
    guide_result = await generate_standards_guide(
        include_official=True,
        include_custom=True,
        include_fiori=True,
        output_format="markdown"
    )
    
    print(f"Status: {guide_result['status']}")
    if guide_result['status'] == 'success':
        print(f"Guide length: {len(guide_result['guide_content'])} characters")
        print(f"Sections: {', '.join(guide_result['sections'])}")
        print(f"Sources used: {guide_result['sources_used']}")
        print()
        
        # Save guide to file
        with open("test_generate_guide_result.md", "w", encoding="utf-8") as f:
            f.write(guide_result['guide_content'])
        print("✓ Guide saved to: test_generate_guide_result.md")
        
        # Show preview
        print()
        print("Preview (first 1000 characters):")
        print("-" * 80)
        print(guide_result['guide_content'][:1000])
        print("...")
    else:
        print(f"Error: {guide_result.get('error', 'Unknown error')}")
    print()
    
    # Step 5: Generate standards guide (JSON format)
    print("Step 5: Generating standards guide (JSON)...")
    print("-" * 80)
    
    guide_json_result = await generate_standards_guide(
        include_official=True,
        include_custom=True,
        include_fiori=True,
        output_format="json"
    )
    
    print(f"Status: {guide_json_result['status']}")
    if guide_json_result['status'] == 'success':
        print(f"Guide length: {len(guide_json_result['guide_content'])} characters")
        
        # Save JSON guide to file
        with open("test_generate_guide_result.json", "w", encoding="utf-8") as f:
            f.write(guide_json_result['guide_content'])
        print("✓ Guide saved to: test_generate_guide_result.json")
        
        # Parse and show structure
        try:
            guide_data = json.loads(guide_json_result['guide_content'])
            print()
            print("JSON structure:")
            print(f"  - Metadata: {list(guide_data.get('metadata', {}).keys())}")
            print(f"  - Naming conventions: {list(guide_data.get('naming_conventions', {}).keys())}")
            print(f"  - Pattern catalog: {list(guide_data.get('pattern_catalog', {}).keys())}")
            print(f"  - Best practices: {list(guide_data.get('best_practices', {}).keys())}")
        except json.JSONDecodeError:
            print("  (Could not parse JSON)")
    else:
        print(f"Error: {guide_json_result.get('error', 'Unknown error')}")
    print()
    
    # Step 6: Test with selective sources
    print("Step 6: Generating guide with only official patterns...")
    print("-" * 80)
    
    guide_official_only = await generate_standards_guide(
        include_official=True,
        include_custom=False,
        include_fiori=False,
        output_format="markdown"
    )
    
    print(f"Status: {guide_official_only['status']}")
    if guide_official_only['status'] == 'success':
        print(f"Sources used: {guide_official_only['sources_used']}")
        print(f"Sections: {len(guide_official_only['sections'])}")
    print()
    
    print("=" * 80)
    print("Test completed!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_generate_guide())
