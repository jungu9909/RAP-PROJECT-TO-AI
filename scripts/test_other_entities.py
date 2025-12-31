"""
Test simple requests for other common entity types.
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


async def test_various_entities():
    """Test with simple requests for various entity types."""

    test_cases = [
        {
            "name": "공통코드 테이블 (한국어)",
            "requirements": "공통코드 관리 테이블을 설계 해줘",
            "expected_fields": ["GROUP_CODE", "CODE", "CODE_NAME", "DESCRIPTION"]
        },
        {
            "name": "Product 테이블 (영어)",
            "requirements": "Design a product table",
            "expected_fields": ["PRODUCT_ID", "PRODUCT_NAME", "DESCRIPTION", "PRICE"]
        },
        {
            "name": "Customer 테이블 (영어)",
            "requirements": "Create customer table",
            "expected_fields": ["CUSTOMER_ID", "NAME", "ADDRESS", "PHONE", "EMAIL"]
        },
        {
            "name": "Order 테이블 (영어)",
            "requirements": "Design order table",
            "expected_fields": ["ORDER_NUMBER", "ORDER_DATE", "CUSTOMER_ID", "TOTAL_AMOUNT"]
        },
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
                include_audit_fields=False  # Exclude audit fields for clearer display
            )

            if result['status'] == 'success':
                print(f"✓ SUCCESS - Table: {result['table_name']}")
                print()

                # Show non-audit fields
                business_fields = [f for f in result['fields']
                                 if f['name'] not in ['CLIENT', 'CREATED_BY', 'CREATED_AT',
                                                       'LAST_CHANGED_BY', 'LAST_CHANGED_AT',
                                                       'LOCAL_LAST_CHANGED_AT']]

                print(f"  Business Fields ({len(business_fields)}):")
                for field in business_fields:
                    key_marker = "[KEY]" if field.get('is_key') else "     "
                    print(f"    {key_marker} {field['name']:25} {field['data_type']:10}")

                # Check if expected fields are present
                field_names = [f['name'] for f in business_fields]
                print()
                print("  Expected Fields Check:")
                for expected in test_case['expected_fields']:
                    found = any(expected in fname for fname in field_names)
                    status = "✓" if found else "✗"
                    print(f"    {status} {expected}")
            else:
                print(f"✗ FAILED: {result.get('error')}")

        except Exception as e:
            print(f"✗ EXCEPTION: {str(e)}")

        print()


if __name__ == "__main__":
    asyncio.run(test_various_entities())
