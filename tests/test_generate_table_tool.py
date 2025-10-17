"""
Test script for generate_table_design MCP tool.

This script tests the generate_table_design tool to ensure it correctly
generates table designs from business requirements.
"""

import sys
import asyncio
import json
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.tools.generate_table import generate_table_design


async def test_basic_table_design():
    """Test basic table design generation."""
    print("=" * 80)
    print("Test 1: Basic Product Table Design")
    print("=" * 80)

    requirements = """
    Create a product master table with the following fields:
    - Product ID (primary key)
    - Product Name
    - Product Description
    - Price
    - Currency
    - Product Type (material, service, digital)
    - Active Status
    """

    result = await generate_table_design(
        requirements=requirements,
        naming_prefix="Z_",
        include_audit_fields=True,
        include_uuid_key=False
    )

    print(f"\nStatus: {result['status']}")
    print(f"Table Name: {result['table_name']}")
    print(f"\nField Count: {result['summary']['total_fields']}")
    print(f"Key Fields: {result['summary']['key_fields']}")
    print(f"Required Fields: {result['summary']['required_fields']}")

    print("\n" + "=" * 80)
    print("Generated DDL Code:")
    print("=" * 80)
    print(result['ddl_code'])

    print("\n" + "=" * 80)
    print("Fields:")
    print("=" * 80)
    for field in result['fields']:
        key_marker = " [KEY]" if field.get('is_key', False) else ""
        required_marker = " [NOT NULL]" if field.get('not_null', False) else ""
        print(f"  - {field['name']}: {field['data_type']}{key_marker}{required_marker}")
        if field.get('description'):
            print(f"    Description: {field['description']}")

    return result


async def test_uuid_key_table():
    """Test table design with UUID key."""
    print("\n\n" + "=" * 80)
    print("Test 2: Sales Order Table with UUID Key")
    print("=" * 80)

    requirements = """
    Create a sales order header table with:
    - Order Number
    - Customer ID
    - Order Date
    - Delivery Date
    - Total Amount
    - Currency
    - Order Status (draft, confirmed, delivered, cancelled)
    """

    result = await generate_table_design(
        requirements=requirements,
        naming_prefix="Z_",
        include_audit_fields=True,
        include_uuid_key=True
    )

    print(f"\nStatus: {result['status']}")
    print(f"Table Name: {result['table_name']}")
    print(f"Has UUID Key: {result['summary']['has_uuid_key']}")

    print("\n" + "=" * 80)
    print("Generated DDL Code:")
    print("=" * 80)
    print(result['ddl_code'])

    return result


async def test_custom_table_name():
    """Test table design with custom table name."""
    print("\n\n" + "=" * 80)
    print("Test 3: Custom Table Name")
    print("=" * 80)

    requirements = """
    Create an employee master table with:
    - Employee ID (primary key)
    - First Name
    - Last Name
    - Email
    - Department
    - Hire Date
    """

    result = await generate_table_design(
        requirements=requirements,
        naming_prefix="Z_",
        include_audit_fields=False,
        include_uuid_key=False,
        table_name="Z_EMPLOYEE_MST"
    )

    print(f"\nStatus: {result['status']}")
    print(f"Table Name: {result['table_name']}")
    print(f"Has Audit Fields: {result['summary']['has_audit_fields']}")

    print("\n" + "=" * 80)
    print("Generated DDL Code:")
    print("=" * 80)
    print(result['ddl_code'])

    return result


async def test_error_handling():
    """Test error handling with invalid inputs."""
    print("\n\n" + "=" * 80)
    print("Test 4: Error Handling")
    print("=" * 80)

    # Test with empty requirements
    print("\n4.1: Empty requirements")
    result = await generate_table_design(
        requirements="",
        naming_prefix="Z_"
    )
    print(f"Status: {result['status']}")
    print(f"Error: {result.get('error', 'No error')}")

    # Test with invalid prefix
    print("\n4.2: Invalid naming prefix")
    result = await generate_table_design(
        requirements="Create a test table with ID and name fields",
        naming_prefix="X_"  # Invalid, should start with Z or Y
    )
    print(f"Status: {result['status']}")
    print(f"Error: {result.get('error', 'No error')}")

    # Test with invalid table name
    print("\n4.3: Invalid table name")
    result = await generate_table_design(
        requirements="Create a test table with ID and name fields",
        naming_prefix="Z_",
        table_name="INVALID_TABLE_NAME"  # Doesn't start with Z/Y
    )
    print(f"Status: {result['status']}")
    print(f"Error: {result.get('error', 'No error')}")


async def main():
    """Run all tests."""
    print("\n")
    print("#" * 80)
    print("#" + " " * 78 + "#")
    print("#" + "  Testing generate_table_design MCP Tool".center(78) + "#")
    print("#" + " " * 78 + "#")
    print("#" * 80)
    print("\n")

    try:
        # Run tests
        result1 = await test_basic_table_design()
        result2 = await test_uuid_key_table()
        result3 = await test_custom_table_name()
        await test_error_handling()

        # Save results to JSON files for inspection
        output_dir = Path(__file__).parent

        with open(output_dir / "test_generate_table_result1.json", "w", encoding="utf-8") as f:
            json.dump(result1, f, ensure_ascii=False, indent=2)
        print(f"\n\nTest 1 results saved to: {output_dir / 'test_generate_table_result1.json'}")

        with open(output_dir / "test_generate_table_result2.json", "w", encoding="utf-8") as f:
            json.dump(result2, f, ensure_ascii=False, indent=2)
        print(f"Test 2 results saved to: {output_dir / 'test_generate_table_result2.json'}")

        with open(output_dir / "test_generate_table_result3.json", "w", encoding="utf-8") as f:
            json.dump(result3, f, ensure_ascii=False, indent=2)
        print(f"Test 3 results saved to: {output_dir / 'test_generate_table_result3.json'}")

        print("\n" + "=" * 80)
        print("All tests completed!")
        print("=" * 80 + "\n")

    except Exception as e:
        print(f"\n\nERROR: Test execution failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
