"""
Standalone test script for generate_cds_views tool.

This script tests the generate_cds_views tool without importing the full
server module to avoid dependency issues during development.
"""

import sys
import asyncio
import json
from pathlib import Path

# Add src directory to path for direct imports
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

# Configure logging to avoid structlog dependency
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Mock structlog if not available
try:
    import structlog
except ImportError:
    class MockLogger:
        def info(self, *args, **kwargs):
            logging.info(f"args={args}, kwargs={kwargs}")
        def debug(self, *args, **kwargs):
            logging.debug(f"args={args}, kwargs={kwargs}")
        def warning(self, *args, **kwargs):
            logging.warning(f"args={args}, kwargs={kwargs}")
        def error(self, *args, **kwargs):
            logging.error(f"args={args}, kwargs={kwargs}")

    class MockStructlog:
        @staticmethod
        def get_logger(name):
            return MockLogger()

    sys.modules['structlog'] = MockStructlog()
    import structlog

# Now import the tool function
from tools.generate_cds import generate_cds_views


async def test_both_views():
    """Test generating both interface and consumption views."""
    print("=" * 80)
    print("Test 1: Generate Both Interface and Consumption Views")
    print("=" * 80)

    table_design = {
        "table_name": "Z_PRODUCT",
        "fields": [
            {
                "name": "product_id",
                "data_type": "abap.char(10)",
                "is_key": True,
                "not_null": True,
                "description": "Product ID"
            },
            {
                "name": "product_name",
                "data_type": "abap.char(100)",
                "not_null": True,
                "description": "Product Name"
            },
            {
                "name": "product_description",
                "data_type": "abap.char(255)",
                "description": "Product Description"
            },
            {
                "name": "price",
                "data_type": "abap.dec(15,2)",
                "description": "Product Price"
            },
            {
                "name": "currency",
                "data_type": "abap.cuky(5)",
                "description": "Currency Key"
            },
            {
                "name": "created_by",
                "data_type": "abap.char(12)",
                "description": "Created By"
            },
            {
                "name": "created_at",
                "data_type": "abp_creation_tstmpl",
                "description": "Created At"
            }
        ]
    }

    result = await generate_cds_views(
        table_design=table_design,
        view_type="both",
        include_ui_annotations=True,
        include_value_help=True
    )

    print(f"\nStatus: {result['status']}")

    if result['status'] == 'error':
        print(f"Error: {result.get('error')}")
        return result

    print(f"\nSummary:")
    print(f"  Total Views: {result['summary']['total_views']}")
    print(f"  View Types: {', '.join(result['summary']['view_types'])}")
    print(f"  Total Fields: {result['summary']['total_fields']}")
    print(f"  Total Annotations: {result['summary']['total_annotations']}")
    print(f"  Has UI Annotations: {result['summary']['has_ui_annotations']}")
    print(f"  Has Value Help: {result['summary']['has_value_help']}")

    # Display interface view
    if 'interface_view' in result['views']:
        print("\n" + "=" * 80)
        print("Interface View")
        print("=" * 80)
        iv = result['views']['interface_view']
        print(f"View Name: {iv.get('view_name', 'N/A')}")
        print(f"Source Table: {iv.get('source_table', 'N/A')}")
        print(f"\nCDS Code (first 30 lines):")
        print("-" * 80)
        if 'cds_code' in iv:
            lines = iv['cds_code'].split('\n')
            print('\n'.join(lines[:30]))
            if len(lines) > 30:
                print(f"... ({len(lines) - 30} more lines)")

    # Display consumption view
    if 'consumption_view' in result['views']:
        print("\n" + "=" * 80)
        print("Consumption View")
        print("=" * 80)
        cv = result['views']['consumption_view']
        print(f"View Name: {cv.get('view_name', 'N/A')}")
        print(f"Source View: {cv.get('source_view', 'N/A')}")
        print(f"\nCDS Code (first 30 lines):")
        print("-" * 80)
        if 'cds_code' in cv:
            lines = cv['cds_code'].split('\n')
            print('\n'.join(lines[:30]))
            if len(lines) > 30:
                print(f"... ({len(lines) - 30} more lines)")

    return result


async def test_interface_only():
    """Test generating interface view only."""
    print("\n\n" + "=" * 80)
    print("Test 2: Generate Interface View Only")
    print("=" * 80)

    table_design = {
        "table_name": "Z_SALES_ORDER",
        "fields": [
            {
                "name": "order_uuid",
                "data_type": "sysuuid_x16",
                "is_key": True,
                "not_null": True,
                "description": "Order UUID"
            },
            {
                "name": "order_number",
                "data_type": "abap.char(10)",
                "not_null": True,
                "description": "Order Number"
            },
            {
                "name": "customer_id",
                "data_type": "abap.char(10)",
                "description": "Customer ID"
            },
            {
                "name": "order_date",
                "data_type": "abap.dats",
                "description": "Order Date"
            },
            {
                "name": "total_amount",
                "data_type": "abap.dec(15,2)",
                "description": "Total Amount"
            }
        ]
    }

    result = await generate_cds_views(
        table_design=table_design,
        view_type="interface",
        include_ui_annotations=False
    )

    print(f"\nStatus: {result['status']}")

    if result['status'] == 'error':
        print(f"Error: {result.get('error')}")
        return result

    print(f"\nGenerated Views: {', '.join(result['views'].keys())}")
    print(f"Has UI Annotations: {result['summary']['has_ui_annotations']}")

    if 'interface_view' in result['views']:
        iv = result['views']['interface_view']
        print(f"\nInterface View: {iv.get('view_name', 'N/A')}")
        print(f"Fields: {len(iv.get('fields', []))}")

    return result


async def test_with_associations():
    """Test generating views with associations."""
    print("\n\n" + "=" * 80)
    print("Test 3: Generate Views with Associations")
    print("=" * 80)

    table_design = {
        "table_name": "Z_ORDER_ITEM",
        "fields": [
            {
                "name": "item_uuid",
                "data_type": "sysuuid_x16",
                "is_key": True,
                "not_null": True,
                "description": "Item UUID"
            },
            {
                "name": "order_uuid",
                "data_type": "sysuuid_x16",
                "not_null": True,
                "description": "Order UUID"
            },
            {
                "name": "product_id",
                "data_type": "abap.char(10)",
                "not_null": True,
                "description": "Product ID"
            },
            {
                "name": "quantity",
                "data_type": "abap.int4",
                "description": "Quantity"
            },
            {
                "name": "unit_price",
                "data_type": "abap.dec(15,2)",
                "description": "Unit Price"
            }
        ]
    }

    associations = [
        {
            "name": "_Order",
            "target": "ZI_SALES_ORDER",
            "foreign_key": "order_uuid"
        },
        {
            "name": "_Product",
            "target": "ZI_PRODUCT",
            "foreign_key": "product_id"
        }
    ]

    result = await generate_cds_views(
        table_design=table_design,
        view_type="both",
        include_ui_annotations=True,
        associations=associations
    )

    print(f"\nStatus: {result['status']}")

    if result['status'] == 'error':
        print(f"Error: {result.get('error')}")
        return result

    print(f"\nTotal Associations: {result['summary']['total_associations']}")

    if 'interface_view' in result['views']:
        iv = result['views']['interface_view']
        print(f"Interface View Associations: {len(iv.get('associations', []))}")
        for assoc in iv.get('associations', []):
            print(f"  - {assoc.get('name', 'N/A')} -> {assoc.get('target', 'N/A')}")

    return result


async def test_consumption_only():
    """Test generating consumption view only (should auto-generate interface)."""
    print("\n\n" + "=" * 80)
    print("Test 4: Generate Consumption View Only")
    print("=" * 80)

    table_design = {
        "table_name": "Z_EMPLOYEE",
        "fields": [
            {
                "name": "employee_id",
                "data_type": "abap.char(10)",
                "is_key": True,
                "not_null": True,
                "description": "Employee ID"
            },
            {
                "name": "first_name",
                "data_type": "abap.char(40)",
                "not_null": True,
                "description": "First Name"
            },
            {
                "name": "last_name",
                "data_type": "abap.char(40)",
                "not_null": True,
                "description": "Last Name"
            },
            {
                "name": "email",
                "data_type": "abap.char(100)",
                "description": "Email Address"
            }
        ]
    }

    result = await generate_cds_views(
        table_design=table_design,
        view_type="consumption",
        include_ui_annotations=True,
        include_value_help=False
    )

    print(f"\nStatus: {result['status']}")

    if result['status'] == 'error':
        print(f"Error: {result.get('error')}")
        return result

    print(f"\nGenerated Views: {', '.join(result['views'].keys())}")
    print(f"Note: Interface view should be auto-generated as dependency")

    return result


async def test_error_handling():
    """Test error handling with invalid inputs."""
    print("\n\n" + "=" * 80)
    print("Test 5: Error Handling")
    print("=" * 80)

    # Test with empty table_design
    print("\n5.1: Empty table_design")
    result = await generate_cds_views(
        table_design={},
        view_type="both"
    )
    print(f"Status: {result['status']}")
    print(f"Error: {result.get('error', 'No error')}")

    # Test with missing table_name
    print("\n5.2: Missing table_name")
    result = await generate_cds_views(
        table_design={"fields": []},
        view_type="both"
    )
    print(f"Status: {result['status']}")
    print(f"Error: {result.get('error', 'No error')}")

    # Test with empty fields
    print("\n5.3: Empty fields list")
    result = await generate_cds_views(
        table_design={"table_name": "Z_TEST", "fields": []},
        view_type="both"
    )
    print(f"Status: {result['status']}")
    print(f"Error: {result.get('error', 'No error')}")

    # Test with invalid view_type
    print("\n5.4: Invalid view_type")
    result = await generate_cds_views(
        table_design={
            "table_name": "Z_TEST",
            "fields": [
                {"name": "id", "data_type": "abap.char(10)", "is_key": True}
            ]
        },
        view_type="invalid"
    )
    print(f"Status: {result['status']}")
    print(f"Error: {result.get('error', 'No error')}")


async def main():
    """Run all tests."""
    print("\n")
    print("#" * 80)
    print("#" + " " * 78 + "#")
    print("#" + "  Testing generate_cds_views Tool (Standalone)".center(78) + "#")
    print("#" + " " * 78 + "#")
    print("#" * 80)
    print("\n")

    try:
        # Run tests
        result1 = await test_both_views()
        result2 = await test_interface_only()
        result3 = await test_with_associations()
        result4 = await test_consumption_only()
        await test_error_handling()

        # Save results to JSON files for inspection
        output_dir = Path(__file__).parent

        if result1.get('status') == 'success':
            with open(output_dir / "test_generate_cds_result1.json", "w", encoding="utf-8") as f:
                json.dump(result1, f, ensure_ascii=False, indent=2)
            print(f"\n\nTest 1 results saved to: {output_dir / 'test_generate_cds_result1.json'}")

        if result2.get('status') == 'success':
            with open(output_dir / "test_generate_cds_result2.json", "w", encoding="utf-8") as f:
                json.dump(result2, f, ensure_ascii=False, indent=2)
            print(f"Test 2 results saved to: {output_dir / 'test_generate_cds_result2.json'}")

        if result3.get('status') == 'success':
            with open(output_dir / "test_generate_cds_result3.json", "w", encoding="utf-8") as f:
                json.dump(result3, f, ensure_ascii=False, indent=2)
            print(f"Test 3 results saved to: {output_dir / 'test_generate_cds_result3.json'}")

        if result4.get('status') == 'success':
            with open(output_dir / "test_generate_cds_result4.json", "w", encoding="utf-8") as f:
                json.dump(result4, f, ensure_ascii=False, indent=2)
            print(f"Test 4 results saved to: {output_dir / 'test_generate_cds_result4.json'}")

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
