"""
Test simple requirements like "공통코드 관리 테이블을 설계 해줘"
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


async def test_simple_requirements():
    """Test with simple requirements."""

    test_cases = [
        {
            "name": "매우 간단한 요청 (현재 실패 케이스)",
            "requirements": "공통코드 관리 테이블을 설계 해줘",
        },
        {
            "name": "조금 더 상세한 요청",
            "requirements": "공통코드 관리를 위한 테이블 설계",
        },
        {
            "name": "필드 목록 포함",
            "requirements": "공통코드 관리 테이블 (코드그룹, 코드값, 코드명, 설명)",
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print("=" * 80)
        print(f"Test Case {i}: {test_case['name']}")
        print("=" * 80)
        print(f"Requirements: {test_case['requirements']}")
        print()

        try:
            result = await generate_table_design(
                requirements=test_case['requirements'],
                naming_prefix="Z_",
                include_audit_fields=True
            )

            if result['status'] == 'success':
                print(f"✓ SUCCESS")
                print(f"  Table Name: {result['table_name']}")
                print(f"  Fields Count: {len(result['fields'])}")
                print()
                print("  Fields:")
                for field in result['fields']:
                    key_marker = "[KEY]" if field.get('is_key') else "     "
                    print(f"    {key_marker} {field['name']:25} {field['data_type']:10}")
                print()
                print(f"  Parsed Entity: {result['parsed_requirements']['entities'][0]['name']}")
                attrs = result['parsed_requirements']['entities'][0]['attributes']
                print(f"  Parsed Attributes: {[a['name'] for a in attrs][:5]}")
            else:
                print(f"✗ FAILED: {result.get('error')}")

        except Exception as e:
            print(f"✗ EXCEPTION: {str(e)}")

        print()


if __name__ == "__main__":
    asyncio.run(test_simple_requirements())
