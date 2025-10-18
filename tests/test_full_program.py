"""
Test generate_full_rap_program with Korean and English requirements.
"""

import asyncio
import sys
import os
from pathlib import Path

# Setup paths
src_path = str(Path(__file__).parent / "src")
sys.path.insert(0, src_path)
os.environ['PYTHONPATH'] = src_path

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from src.tools.generate_full_program import generate_full_rap_program


async def test_korean_full_program():
    """Test full RAP program generation with Korean requirements."""

    print("=" * 80)
    print("Testing generate_full_rap_program with Korean Requirements")
    print("=" * 80)
    print()

    requirements = "공통코드 관리 시스템 생성 (UUID, 코드그룹, 코드값, 코드명, 설명, 정렬순서, 사용여부)"

    print(f"Requirements: {requirements}")
    print()
    print("-" * 80)
    print()

    try:
        result = await generate_full_rap_program(
            requirements=requirements,
            naming_prefix="Z_",
            scenario="managed",
            binding_type="odata_v4_ui",
            include_validations=True,
            include_actions=[],
            app_type="list_report",
            include_audit_fields=True,
            include_uuid_key=True
        )

        print("RESULT:")
        print(f"  Status: {result['status']}")

        if result['status'] == 'success':
            rap_program = result.get('rap_program', {})
            print(f"  Project Name: {rap_program.get('project_name', 'N/A')}")

            artifacts = rap_program.get('artifacts', {})
            if artifacts:
                print()
                print("  Generated Artifacts:")
                if 'table_design' in artifacts:
                    table = artifacts['table_design']
                    print(f"    - Table: {table.get('table_name', 'N/A')}")
                if 'interface_view' in artifacts:
                    iview = artifacts['interface_view']
                    print(f"    - Interface View: {iview.get('view_name', 'N/A')}")
                if 'consumption_view' in artifacts:
                    cview = artifacts['consumption_view']
                    print(f"    - Consumption View: {cview.get('view_name', 'N/A')}")
                if 'behavior_definition' in artifacts:
                    bdef = artifacts['behavior_definition']
                    print(f"    - Behavior Definition: {bdef.get('entity_name', 'N/A')}")
                if 'service_definition' in artifacts:
                    sdef = artifacts['service_definition']
                    print(f"    - Service Definition: {sdef.get('name', 'N/A')}")
                if 'service_binding' in artifacts:
                    sbind = artifacts['service_binding']
                    print(f"    - Service Binding: {sbind.get('name', 'N/A')}")

            summary = result.get('summary', {})
            if summary:
                print()
                print("  Summary:")
                print(f"    - Total Artifacts: {summary.get('total_artifacts', 0)}")
                print(f"    - Generation Time: {summary.get('generation_time_seconds', 0):.2f}s")
                print(f"    - Lines of Code: {summary.get('total_lines_of_code', 0)}")
        else:
            print(f"  Error: {result.get('error', 'Unknown')}")

    except Exception as e:
        print(f"EXCEPTION: {str(e)}")
        import traceback
        traceback.print_exc()

    print()
    print("=" * 80)


async def test_english_full_program():
    """Test full RAP program generation with English requirements."""

    print()
    print("=" * 80)
    print("Testing generate_full_rap_program with English Requirements")
    print("=" * 80)
    print()

    requirements = "Create a product management system with fields for product ID, product name, description, price, and currency"

    print(f"Requirements: {requirements}")
    print()
    print("-" * 80)
    print()

    try:
        result = await generate_full_rap_program(
            requirements=requirements,
            naming_prefix="Z_",
            scenario="managed",
            binding_type="odata_v4_ui",
            include_validations=True,
            include_audit_fields=True,
            include_uuid_key=False
        )

        print("RESULT:")
        print(f"  Status: {result['status']}")

        if result['status'] == 'success':
            rap_program = result.get('rap_program', {})
            print(f"  Project Name: {rap_program.get('project_name', 'N/A')}")

            artifacts = rap_program.get('artifacts', {})
            if artifacts:
                print()
                print("  Key Artifacts:")
                if 'table_design' in artifacts:
                    table = artifacts['table_design']
                    print(f"    - Table: {table.get('table_name', 'N/A')}")
                    fields = table.get('fields', [])[:5]
                    print(f"    - Fields (first 5): {', '.join([f['name'] for f in fields])}")
        else:
            print(f"  Error: {result.get('error', 'Unknown')}")

    except Exception as e:
        print(f"EXCEPTION: {str(e)}")

    print()
    print("=" * 80)


async def main():
    """Run all tests."""
    await test_korean_full_program()
    await test_english_full_program()

    print()
    print("All tests completed!")


if __name__ == "__main__":
    asyncio.run(main())
