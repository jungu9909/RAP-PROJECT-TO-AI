"""
Test actual user case that failed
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

from src.tools.generate_table import generate_table_design


async def test_actual_case():
    """Test the actual case that failed."""

    print("=" * 80)
    print("Testing Actual Failed Case")
    print("=" * 80)
    print()

    # Actual user requirements
    requirements = "공통코드 관리를 위한 테이블 생성 (UUID, 코드그룹, 코드값, 코드명, 설명, 정렬순서, 사용여부)"
    table_name = "ZCOMMON_CODE"

    print(f"Requirements: {requirements}")
    print(f"Table Name: {table_name}")
    print()
    print("-" * 80)
    print()

    try:
        result = await generate_table_design(
            requirements=requirements,
            naming_prefix="Z_",
            include_audit_fields=True,
            include_uuid_key=True,
            table_name=table_name
        )

        print("RESULT:")
        print(f"  Status: {result['status']}")

        if result['status'] == 'success':
            print(f"  Table Name: {result['table_name']}")
            print(f"  Fields Count: {len(result['fields'])}")
            print()
            print("  Fields:")
            for field in result['fields']:
                key_marker = "[KEY]" if field.get('is_key') else "     "
                print(f"    {key_marker} {field['name']:30} {field['data_type']:10} {field.get('description', '')}")
            print()
            print("  Parsed Requirements:")
            print(f"    Entities: {[e['name'] for e in result['parsed_requirements'].get('entities', [])]}")

            if result['parsed_requirements'].get('entities'):
                entity = result['parsed_requirements']['entities'][0]
                print(f"    Entity Attributes: {[a['name'] for a in entity.get('attributes', [])]}")
        else:
            print(f"  Error: {result.get('error', 'Unknown')}")

    except Exception as e:
        print(f"EXCEPTION: {str(e)}")
        import traceback
        traceback.print_exc()

    print()
    print("=" * 80)
    print()

    # Expected vs Actual
    print("EXPECTED vs ACTUAL:")
    print()
    print("Expected Table Name: ZCOMMON_CODE")
    print("Expected Fields:")
    print("  - UUID (키)")
    print("  - 코드그룹 (키)")
    print("  - 코드값 (키)")
    print("  - 코드명")
    print("  - 설명")
    print("  - 정렬순서")
    print("  - 사용여부")
    print()
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_actual_case())
