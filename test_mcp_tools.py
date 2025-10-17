"""
MCP Tools Manual Testing Script

This script provides manual tests for all MCP tools to verify they work correctly.
Run this after the MCP server is configured in Kiro.
"""

import sys
import json
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.tools.generate_table import generate_table_design
from src.tools.generate_cds import generate_cds_views
from src.tools.generate_behavior import generate_behavior_definition, generate_behavior_implementation
from src.tools.generate_service import generate_service_definition, generate_service_binding
from src.tools.generate_full_program import generate_full_rap_program
from src.tools.validate_code import validate_generated_code


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_result(result, show_full=False):
    """Print tool result in a formatted way."""
    if isinstance(result, dict):
        status = result.get("status", "unknown")
        if status == "success":
            print("✓ Status: SUCCESS")
        else:
            print("✗ Status: ERROR")
            if "error" in result:
                print(f"  Error: {result['error']}")
        
        if show_full:
            print("\nFull result:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(result)


async def test_generate_table():
    """Test table design generation."""
    print_section("TEST 1: Generate Table Design")
    
    requirements = """
    공통코드 관리 시스템을 위한 테이블이 필요합니다.
    - 코드 그룹 ID (예: 'COUNTRY', 'CURRENCY')
    - 코드 값 (예: 'KR', 'US')
    - 코드 설명 (한글, 영문)
    - 정렬 순서
    - 사용 여부
    """
    
    print(f"\nRequirements:\n{requirements}")
    print("\nGenerating table design...")
    
    result = await generate_table_design(
        requirements=requirements,
        naming_prefix="Z_",
        include_audit_fields=True,
        include_uuid_key=True
    )
    
    print_result(result)
    
    if result.get("status") == "success":
        table = result.get("table_design", {})
        print(f"\nTable name: {table.get('table_name')}")
        print(f"Fields: {len(table.get('fields', []))}")
        print(f"Key fields: {sum(1 for f in table.get('fields', []) if f.get('is_key'))}")
    
    return result


async def test_generate_cds(table_design):
    """Test CDS view generation."""
    print_section("TEST 2: Generate CDS Views")
    
    if not table_design or table_design.get("status") != "success":
        print("⚠ Skipping: No valid table design from previous test")
        return None
    
    print("\nGenerating CDS views...")
    
    # Provide sample associations to enrich output and avoid empty-loop logs
    sample_associations = [
        {
            "name": "Currency",
            "target": "I_Currency",
            "foreign_key": "Currency"
        }
    ]

    result = await generate_cds_views(
        table_design=table_design.get("table_design"),
        view_type="both",
        include_ui_annotations=True,
        include_value_help=True,
        associations=sample_associations
    )
    
    print_result(result)
    
    if result.get("status") == "success":
        views_dict = result.get("views", {})
        views = list(views_dict.values())
        print(f"\nGenerated views: {len(views)}")
        for view in views:
            print(f"  - {view.get('view_name')} ({view.get('view_type')})")
    
    return result


async def test_generate_behavior(cds_result):
    """Test behavior definition generation."""
    print_section("TEST 3: Generate Behavior Definition")
    
    if not cds_result or cds_result.get("status") != "success":
        print("⚠ Skipping: No valid CDS views from previous test")
        return None
    
    views_dict = cds_result.get("views", {})
    consumption_view = views_dict.get("consumption_view")
    
    if not consumption_view:
        print("⚠ Skipping: No consumption view found")
        return None
    
    print(f"\nGenerating behavior definition for: {consumption_view.get('view_name')}")
    
    # Provide requirements to produce validations/actions for richer artifacts
    behavior_requirements = {
        "enable_draft": True,
        "enable_etag": True,
        "required_fields": ["CodeValue", "CodeGroupId"],
        "actions": ["approve", "reject"]
    }

    result = await generate_behavior_definition(
        cds_view=consumption_view,
        scenario="managed",
        include_validations=True,
        include_determinations=True,
        include_actions=True,
        requirements=behavior_requirements
    )
    
    print_result(result)
    
    if result.get("status") == "success":
        bdef = result.get("behavior_definition", {})
        print(f"\nBehavior definition: {bdef.get('definition_name')}")
        print(f"Scenario: {bdef.get('scenario')}")
        print(f"Operations: {', '.join(bdef.get('operations', []))}")
    
    return result


async def test_generate_behavior_impl(behavior_result):
    """Test behavior implementation generation."""
    print_section("TEST 4: Generate Behavior Implementation")
    
    if not behavior_result or behavior_result.get("status") != "success":
        print("⚠ Skipping: No valid behavior definition from previous test")
        return None
    
    print("\nGenerating behavior implementation...")
    
    result = await generate_behavior_implementation(
        behavior_definition=behavior_result.get("behavior_definition"),
        include_method_implementations=True
    )
    
    print_result(result)
    
    if result.get("status") == "success":
        impl = result.get("behavior_implementation", {})
        print(f"\nClass name: {impl.get('class_name')}")
        print(f"Methods: {len(impl.get('methods', []))}")
    
    return result


async def test_generate_service(cds_result):
    """Test service definition generation."""
    print_section("TEST 5: Generate Service Definition")
    
    if not cds_result or cds_result.get("status") != "success":
        print("⚠ Skipping: No valid CDS views from previous test")
        return None
    
    print("\nGenerating service definition...")
    
    views_dict = cds_result.get("views", {})
    views = list(views_dict.values())
    
    result = await generate_service_definition(
        cds_views=views,
        expose_associations=True
    )
    
    print_result(result)
    
    if result.get("status") == "success":
        service = result.get("service_definition", {})
        print(f"\nService name: {service.get('service_name')}")
        print(f"Exposed entities: {len(service.get('exposed_entities', []))}")
    
    return result


async def test_generate_binding(service_result):
    """Test service binding generation."""
    print_section("TEST 6: Generate Service Binding")
    
    if not service_result or service_result.get("status") != "success":
        print("⚠ Skipping: No valid service definition from previous test")
        return None
    
    print("\nGenerating service binding...")
    
    result = await generate_service_binding(
        service_definition=service_result.get("service_definition"),
        binding_type="odata_v4_ui",
        app_type="list_report"
    )
    
    print_result(result)
    
    if result.get("status") == "success":
        binding = result.get("service_binding", {})
        print(f"\nBinding name: {binding.get('binding_name')}")
        print(f"Binding type: {binding.get('binding_type')}")
        print(f"App type: {binding.get('app_type')}")
    
    return result


async def test_validate_code(cds_result):
    """Test code validation."""
    print_section("TEST 7: Validate Generated Code")
    
    if not cds_result or cds_result.get("status") != "success":
        print("⚠ Skipping: No valid CDS views from previous test")
        return None
    
    views_dict = cds_result.get("views", {})
    views = list(views_dict.values())
    if not views:
        print("⚠ Skipping: No views to validate")
        return None
    
    view = views[0]
    code = view.get("code", "")
    
    print(f"\nValidating CDS view code ({len(code)} characters)...")
    
    result = await validate_generated_code(
        code=code,
        code_type="cds_view",
        check_best_practices=True
    )
    
    print_result(result)
    
    if result.get("status") == "success":
        validation = result.get("validation_result", {})
        print(f"\nQuality score: {validation.get('quality_score')}/100")
        print(f"Issues found: {len(validation.get('issues', []))}")
        
        if validation.get('issues'):
            print("\nTop issues:")
            for issue in validation.get('issues', [])[:3]:
                print(f"  - [{issue.get('severity')}] {issue.get('message')}")
    
    return result


async def test_full_program():
    """Test full RAP program generation."""
    print_section("TEST 8: Generate Full RAP Program")
    
    requirements = "공통코드 관리 시스템 (코드 그룹, 코드 값, 설명, 정렬순서)"
    
    print(f"\nRequirements: {requirements}")
    print("\nGenerating complete RAP program...")
    print("(This may take a moment...)")
    
    result = await generate_full_rap_program(
        requirements=requirements,
        naming_prefix="Z_",
        scenario="managed",
        binding_type="odata_v4_ui",
        include_validations=True,
        app_type="list_report",
        include_audit_fields=True,
        include_uuid_key=True
    )
    
    print_result(result)
    
    if result.get("status") == "success":
        program = result.get("rap_program", {})
        artifacts = program.get("artifacts", {})
        print(f"\nGenerated artifacts:")
        print(f"  - Table: {'Yes' if artifacts.get('table') else 'No'}")
        cds_count = int(bool(artifacts.get('interface_view'))) + int(bool(artifacts.get('consumption_view')))
        print(f"  - CDS views: {cds_count}")
        print(f"  - Behavior definition: {'Yes' if artifacts.get('behavior_definition') else 'No'}")
        print(f"  - Behavior implementation: {'Yes' if artifacts.get('behavior_implementation') else 'No'}")
        print(f"  - Service definition: {'Yes' if artifacts.get('service_definition') else 'No'}")
        print(f"  - Service binding: {'Yes' if artifacts.get('service_binding') else 'No'}")
        
        if program.get('deployment_guide'):
            print(f"  - Deployment guide: Yes")
    
    return result


async def main():
    """Run all tool tests."""
    print("\n")
    print("=" * 70)
    print("  SAP RAP Pattern Analyzer - MCP Tools Testing")
    print("=" * 70)
    
    results = {}
    
    # Test generation tools in sequence (each depends on previous)
    print("\n" + "─" * 70)
    print("  SEQUENTIAL GENERATION TESTS (각 단계별 생성)")
    print("─" * 70)
    
    results['table'] = await test_generate_table()
    results['cds'] = await test_generate_cds(results['table'])
    results['behavior'] = await test_generate_behavior(results['cds'])
    results['behavior_impl'] = await test_generate_behavior_impl(results['behavior'])
    results['service'] = await test_generate_service(results['cds'])
    results['binding'] = await test_generate_binding(results['service'])
    results['validate'] = await test_validate_code(results['cds'])
    
    # Test full program generation (independent)
    print("\n" + "─" * 70)
    print("  FULL PROGRAM GENERATION TEST (전체 프로그램 생성)")
    print("─" * 70)
    
    results['full_program'] = await test_full_program()
    
    # Summary
    print("\n" + "=" * 70)
    print("  TEST SUMMARY")
    print("=" * 70)
    
    test_names = [
        ('table', 'Table Design Generation'),
        ('cds', 'CDS Views Generation'),
        ('behavior', 'Behavior Definition Generation'),
        ('behavior_impl', 'Behavior Implementation Generation'),
        ('service', 'Service Definition Generation'),
        ('binding', 'Service Binding Generation'),
        ('validate', 'Code Validation'),
        ('full_program', 'Full RAP Program Generation')
    ]
    
    passed = 0
    total = 0
    
    for key, name in test_names:
        result = results.get(key)
        if result is None:
            status = "⊘ SKIP"
        elif result.get("status") == "success":
            status = "✓ PASS"
            passed += 1
            total += 1
        else:
            status = "✗ FAIL"
            total += 1
        
        print(f"  {status:8s} {name}")
    
    print("\n" + "─" * 70)
    if total > 0:
        print(f"  Results: {passed}/{total} tests passed")
    else:
        print(f"  No tests were executed")
    print("=" * 70)
    
    if passed == total and total > 0:
        print("\n✓ All tests passed! MCP tools are working correctly.")
        return 0
    elif total == 0:
        print("\n⚠ No tests were executed. Check for errors above.")
        return 1
    else:
        print(f"\n⚠ {total - passed} test(s) failed. Check the output above.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
