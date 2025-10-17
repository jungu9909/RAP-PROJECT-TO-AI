"""
Test script for analyze_custom_project MCP tool.

This script tests the analyze_custom_project tool with a sample repository
to verify that it correctly analyzes custom RAP projects, detects naming
conventions, and compares with official patterns.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.tools.analyze_custom import analyze_custom_project


async def test_analyze_custom_project():
    """Test the analyze_custom_project tool."""
    
    print("=" * 80)
    print("Testing analyze_custom_project MCP Tool")
    print("=" * 80)
    print()
    
    # Test with a sample SAP RAP repository
    # Using the same repository as the official guide test for comparison
    test_repo = "SAP-samples/abap-platform-rap-workshops"
    test_branch = "main"
    
    print(f"Repository: {test_repo}")
    print(f"Branch: {test_branch}")
    print(f"Compare with official: True")
    print()
    print("Starting analysis...")
    print("-" * 80)
    
    try:
        # Call the analyze_custom_project function
        result = await analyze_custom_project(
            repository_url=test_repo,
            branch=test_branch,
            compare_with_official=True
        )
        
        # Check if analysis was successful
        if result["status"] == "success":
            print("✓ Analysis completed successfully!")
            print()
            
            # Display summary
            print("SUMMARY")
            print("-" * 80)
            summary = result.get("summary", {})
            print(f"Total files analyzed: {summary.get('total_files', 0)}")
            print(f"Patterns found: {summary.get('patterns_found', 0)}")
            print(f"  - CDS views: {summary.get('cds_view_count', 0)}")
            print(f"  - Behavior definitions: {summary.get('behavior_definition_count', 0)}")
            print(f"  - UI annotations: {summary.get('ui_annotation_count', 0)}")
            print()
            
            # Display naming conventions
            print("NAMING CONVENTIONS")
            print("-" * 80)
            naming = result.get("naming_conventions", {})
            print(f"Entity prefix pattern: {naming.get('entity_prefix', 'unknown')}")
            print(f"View naming convention: {naming.get('view_naming', 'unknown')}")
            print(f"Field naming pattern: {naming.get('field_naming', 'unknown')}")
            print(f"Consistency score: {naming.get('consistency_score', 0.0):.2f}")
            print()
            
            # Display entity patterns
            entity_patterns = naming.get("entity_patterns", {})
            if entity_patterns.get("patterns"):
                print("Entity Pattern Distribution:")
                for pattern, details in entity_patterns["patterns"].items():
                    print(f"  - {pattern}: {details['count']} ({details['percentage']}%)")
                    if details.get("examples"):
                        print(f"    Examples: {', '.join(details['examples'][:3])}")
                print()
            
            # Display field patterns
            field_patterns = naming.get("field_patterns", {})
            if field_patterns.get("patterns"):
                print("Field Pattern Distribution:")
                for pattern, details in field_patterns["patterns"].items():
                    print(f"  - {pattern}: {details['count']} ({details['percentage']}%)")
                    if details.get("examples"):
                        print(f"    Examples: {', '.join(details['examples'][:3])}")
                print()
            
            # Display deviations
            deviations = result.get("deviations", [])
            if deviations:
                print("DEVIATIONS FROM OFFICIAL PATTERNS")
                print("-" * 80)
                for i, deviation in enumerate(deviations, 1):
                    severity = deviation.get("severity", "unknown").upper()
                    category = deviation.get("category", "unknown")
                    description = deviation.get("description", "")
                    recommendation = deviation.get("recommendation", "")
                    affected = deviation.get("affected_count", 0)
                    
                    print(f"{i}. [{severity}] {category}")
                    print(f"   Description: {description}")
                    print(f"   Recommendation: {recommendation}")
                    print(f"   Affected items: {affected}")
                    print()
            else:
                print("DEVIATIONS FROM OFFICIAL PATTERNS")
                print("-" * 80)
                print("✓ No deviations found - project follows SAP standards!")
                print()
            
            # Display recommendations
            recommendations = result.get("recommendations", [])
            if recommendations:
                print("RECOMMENDATIONS")
                print("-" * 80)
                for i, rec in enumerate(recommendations, 1):
                    print(f"{i}. {rec}")
                print()
            
            # Display sample patterns
            patterns = result.get("patterns", {})
            
            # Show sample CDS view
            cds_views = patterns.get("cds_views", [])
            if cds_views:
                print("SAMPLE CDS VIEW PATTERN")
                print("-" * 80)
                sample_cds = cds_views[0]
                print(f"Entity: {sample_cds.get('entity_name', 'N/A')}")
                print(f"View type: {sample_cds.get('view_type', 'N/A')}")
                print(f"File: {sample_cds.get('file_path', 'N/A')}")
                
                annotations = sample_cds.get("annotations", [])
                if annotations:
                    print(f"Annotations: {len(annotations)}")
                    for ann in annotations[:3]:
                        print(f"  - {ann.get('name', 'N/A')}")
                
                associations = sample_cds.get("associations", [])
                if associations:
                    print(f"Associations: {len(associations)}")
                    for assoc in associations[:3]:
                        print(f"  - {assoc.get('name', 'N/A')}")
                print()
            
            # Show sample behavior definition
            behaviors = patterns.get("behavior_definitions", [])
            if behaviors:
                print("SAMPLE BEHAVIOR DEFINITION PATTERN")
                print("-" * 80)
                sample_behavior = behaviors[0]
                print(f"Entity: {sample_behavior.get('entity_name', 'N/A')}")
                print(f"Behavior type: {sample_behavior.get('behavior_type', 'N/A')}")
                print(f"File: {sample_behavior.get('file_path', 'N/A')}")
                
                actions = sample_behavior.get("actions", [])
                if actions:
                    print(f"Actions: {len(actions)}")
                    for action in actions[:3]:
                        print(f"  - {action.get('name', 'N/A')}")
                
                validations = sample_behavior.get("validations", [])
                if validations:
                    print(f"Validations: {len(validations)}")
                    for val in validations[:3]:
                        print(f"  - {val.get('name', 'N/A')}")
                print()
            
            # Save full result to file
            output_file = "test_analyze_custom_result.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            
            print(f"✓ Full result saved to: {output_file}")
            print()
            
        else:
            print("✗ Analysis failed!")
            print(f"Error: {result.get('error', 'Unknown error')}")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def test_without_comparison():
    """Test analyze_custom_project without official comparison."""
    
    print()
    print("=" * 80)
    print("Testing analyze_custom_project WITHOUT official comparison")
    print("=" * 80)
    print()
    
    test_repo = "SAP-samples/abap-platform-rap-workshops"
    test_branch = "main"
    
    print(f"Repository: {test_repo}")
    print(f"Branch: {test_branch}")
    print(f"Compare with official: False")
    print()
    print("Starting analysis...")
    print("-" * 80)
    
    try:
        result = await analyze_custom_project(
            repository_url=test_repo,
            branch=test_branch,
            compare_with_official=False
        )
        
        if result["status"] == "success":
            print("✓ Analysis completed successfully!")
            print()
            
            summary = result.get("summary", {})
            print(f"Patterns found: {summary.get('patterns_found', 0)}")
            print(f"Consistency score: {summary.get('naming_consistency_score', 0.0):.2f}")
            
            deviations = result.get("deviations", [])
            print(f"Deviations: {len(deviations)} (should be 0 when compare_with_official=False)")
            print()
            
            return len(deviations) == 0
        else:
            print(f"✗ Analysis failed: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"✗ Test failed: {str(e)}")
        return False


async def test_validation_errors():
    """Test input validation."""
    
    print()
    print("=" * 80)
    print("Testing input validation")
    print("=" * 80)
    print()
    
    # Test empty repository URL
    print("Test 1: Empty repository URL")
    try:
        result = await analyze_custom_project(
            repository_url="",
            branch="main"
        )
        if result["status"] == "error" and "Validation error" in result.get("error", ""):
            print("✓ Correctly rejected empty repository URL")
        else:
            print("✗ Should have rejected empty repository URL")
            return False
    except Exception as e:
        print(f"✗ Unexpected exception: {str(e)}")
        return False
    
    # Test empty branch
    print("Test 2: Empty branch name")
    try:
        result = await analyze_custom_project(
            repository_url="owner/repo",
            branch=""
        )
        if result["status"] == "error" and "Validation error" in result.get("error", ""):
            print("✓ Correctly rejected empty branch name")
        else:
            print("✗ Should have rejected empty branch name")
            return False
    except Exception as e:
        print(f"✗ Unexpected exception: {str(e)}")
        return False
    
    # Test invalid URL format
    print("Test 3: Invalid URL format")
    try:
        result = await analyze_custom_project(
            repository_url="invalid-url-no-slash",
            branch="main"
        )
        if result["status"] == "error" and "Validation error" in result.get("error", ""):
            print("✓ Correctly rejected invalid URL format")
        else:
            print("✗ Should have rejected invalid URL format")
            return False
    except Exception as e:
        print(f"✗ Unexpected exception: {str(e)}")
        return False
    
    print()
    return True


async def main():
    """Run all tests."""
    
    print("Starting analyze_custom_project tests...")
    print()
    
    # Run validation tests
    validation_passed = await test_validation_errors()
    
    # Run main test
    main_test_passed = await test_analyze_custom_project()
    
    # Run test without comparison
    no_comparison_passed = await test_without_comparison()
    
    # Summary
    print()
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Validation tests: {'✓ PASSED' if validation_passed else '✗ FAILED'}")
    print(f"Main analysis test: {'✓ PASSED' if main_test_passed else '✗ FAILED'}")
    print(f"No comparison test: {'✓ PASSED' if no_comparison_passed else '✗ FAILED'}")
    print()
    
    all_passed = validation_passed and main_test_passed and no_comparison_passed
    
    if all_passed:
        print("✓ All tests PASSED!")
        return 0
    else:
        print("✗ Some tests FAILED!")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
