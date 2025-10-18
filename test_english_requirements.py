"""
Test script to verify English requirements parsing for generate_table_design tool.
"""

import asyncio
import sys
import json
import os
from pathlib import Path

# Add src to path and set PYTHONPATH
src_path = str(Path(__file__).parent / "src")
sys.path.insert(0, src_path)
os.environ['PYTHONPATH'] = src_path

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from src.tools.generate_table import generate_table_design


async def test_english_requirements():
    """Test generate_table_design with various English requirements."""

    test_cases = [
        {
            "name": "Simple product table",
            "requirements": "Create a product master table with fields for product ID, name, description, price, and currency"
        },
        {
            "name": "Order management",
            "requirements": "Design a sales order table with order number, customer ID, order date, total amount, and status"
        },
        {
            "name": "Customer information",
            "requirements": "Create customer table with ID, name, address, phone, and email"
        },
        {
            "name": "Very short requirement",
            "requirements": "product table with id and name"
        }
    ]

    print("=" * 80)
    print("Testing generate_table_design with English requirements")
    print("=" * 80)
    print()

    for i, test_case in enumerate(test_cases, 1):
        print(f"Test {i}: {test_case['name']}")
        print("-" * 80)
        print(f"Requirements: {test_case['requirements']}")
        print()

        try:
            result = await generate_table_design(
                requirements=test_case['requirements'],
                naming_prefix="Z_",
                include_audit_fields=True,
                include_uuid_key=False
            )

            if result['status'] == 'success':
                print(f"✓ SUCCESS")
                print(f"  Table Name: {result['table_name']}")
                print(f"  Fields Count: {len(result['fields'])}")
                print(f"  Fields: {', '.join([f['name'] for f in result['fields'][:5]])}...")
                print()
                print("DDL Code (first 500 chars):")
                print(result['ddl_code'][:500])
            else:
                print(f"✗ FAILED")
                print(f"  Error: {result.get('error', 'Unknown error')}")

        except Exception as e:
            print(f"✗ EXCEPTION: {str(e)}")

        print()
        print("=" * 80)
        print()


async def test_korean_requirements():
    """Test that Korean requirements still work."""

    print("Testing Korean requirements (regression test)")
    print("=" * 80)
    print()

    requirements = "공통코드 테이블을 생성합니다. 그룹코드, 코드, 코드명, 설명 필드가 필요합니다."

    try:
        result = await generate_table_design(
            requirements=requirements,
            naming_prefix="Z_",
            include_audit_fields=True
        )

        if result['status'] == 'success':
            print(f"✓ Korean requirements still work!")
            print(f"  Table Name: {result['table_name']}")
            print(f"  Fields Count: {len(result['fields'])}")
        else:
            print(f"✗ Korean requirements failed: {result.get('error')}")

    except Exception as e:
        print(f"✗ Exception: {str(e)}")

    print()
    print("=" * 80)


async def main():
    """Run all tests."""
    await test_english_requirements()
    await test_korean_requirements()

    print()
    print("Testing completed!")


if __name__ == "__main__":
    asyncio.run(main())
