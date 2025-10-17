"""
Quick test script for analyze_official_guide tool.
This is a manual test to verify the implementation works.
"""

import asyncio
from src.tools.analyze_official import analyze_official_guide


async def test_analyze_official():
    """Test the analyze_official_guide function with a sample repository."""
    
    print("Testing analyze_official_guide...")
    print("-" * 60)
    
    # Test with a small SAP sample repository
    result = await analyze_official_guide(
        repository_url="SAP-samples/abap-platform-rap-workshops",
        branch="main"
    )
    
    print(f"Status: {result['status']}")
    print(f"Repository: {result['repository_url']}")
    print(f"Branch: {result['branch']}")
    
    if result['status'] == 'success':
        summary = result['summary']
        print(f"\nSummary:")
        print(f"  Total files: {summary.get('total_files', 0)}")
        print(f"  Patterns found: {summary.get('patterns_found', 0)}")
        print(f"  Categories: {', '.join(summary.get('categories', []))}")
        print(f"  CDS views: {summary.get('cds_view_count', 0)}")
        print(f"  Behavior definitions: {summary.get('behavior_definition_count', 0)}")
        print(f"  UI annotations: {summary.get('ui_annotation_count', 0)}")
        
        if summary.get('view_types'):
            print(f"\nView types:")
            for view_type, count in summary['view_types'].items():
                print(f"    {view_type}: {count}")
        
        if summary.get('behavior_types'):
            print(f"\nBehavior types:")
            for behavior_type, count in summary['behavior_types'].items():
                print(f"    {behavior_type}: {count}")
        
        print("\n✅ Test passed!")
    else:
        print(f"\n❌ Error: {result.get('error', 'Unknown error')}")
    
    print("-" * 60)


if __name__ == "__main__":
    asyncio.run(test_analyze_official())
