"""
Example usage of CDSViewGenerator for SAP RAP Pattern Analyzer.

This example demonstrates how to generate CDS views (Interface and Consumption)
from table designs.
"""

import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.generators.cds_generator import CDSViewGenerator
from src.generators.table_designer import TableDesigner
from src.generators.requirements_parser import RequirementsParser


def example_basic_interface_view():
    """Example: Generate a basic interface view."""
    print("=" * 80)
    print("Example 1: Generate Basic Interface View")
    print("=" * 80)
    
    # Sample table design
    table_design = {
        "table_name": "Z_COMMON_CODE",
        "description": "Common Code Master Table",
        "fields": [
            {
                "field_name": "CLIENT",
                "data_type": "CLNT",
                "length": 3,
                "is_key": True,
                "description": "Client"
            },
            {
                "field_name": "GROUP_CODE",
                "data_type": "CHAR",
                "length": 10,
                "is_key": True,
                "description": "Code Group"
            },
            {
                "field_name": "CODE",
                "data_type": "CHAR",
                "length": 10,
                "is_key": True,
                "description": "Code"
            },
            {
                "field_name": "CODE_NAME",
                "data_type": "CHAR",
                "length": 40,
                "is_key": False,
                "description": "Code Name"
            },
            {
                "field_name": "DESCRIPTION",
                "data_type": "CHAR",
                "length": 255,
                "is_key": False,
                "description": "Description"
            },
            {
                "field_name": "SORT_ORDER",
                "data_type": "NUMC",
                "length": 3,
                "is_key": False,
                "description": "Sort Order"
            }
        ],
        "relationships": []
    }
    
    # Generate interface view
    generator = CDSViewGenerator()
    interface_view = generator.generate_interface_view(table_design)
    
    print(f"\nGenerated View Name: {interface_view['view_name']}")
    print(f"View Type: {interface_view['view_type']}")
    print(f"\nGenerated CDS Code:")
    print("-" * 80)
    print(interface_view['code'])
    print("-" * 80)
    
    return interface_view


def example_consumption_view_with_ui():
    """Example: Generate consumption view with UI annotations."""
    print("\n" + "=" * 80)
    print("Example 2: Generate Consumption View with UI Annotations")
    print("=" * 80)
    
    # First generate interface view
    table_design = {
        "table_name": "Z_CODE_GROUP",
        "description": "Code Group Master Table",
        "fields": [
            {
                "field_name": "CLIENT",
                "data_type": "CLNT",
                "length": 3,
                "is_key": True,
                "description": "Client"
            },
            {
                "field_name": "GROUP_CODE",
                "data_type": "CHAR",
                "length": 10,
                "is_key": True,
                "description": "Group Code"
            },
            {
                "field_name": "GROUP_NAME",
                "data_type": "CHAR",
                "length": 40,
                "is_key": False,
                "description": "Group Name"
            },
            {
                "field_name": "DESCRIPTION",
                "data_type": "CHAR",
                "length": 255,
                "is_key": False,
                "description": "Description"
            }
        ],
        "relationships": []
    }
    
    generator = CDSViewGenerator()
    interface_view = generator.generate_interface_view(table_design)
    
    # Generate consumption view with UI requirements
    ui_requirements = {
        "search_enabled": True,
        "type_name": "Code Group",
        "type_name_plural": "Code Groups"
    }
    
    consumption_view = generator.generate_consumption_view(
        interface_view,
        ui_requirements
    )
    
    print(f"\nGenerated View Name: {consumption_view['view_name']}")
    print(f"View Type: {consumption_view['view_type']}")
    print(f"Based on: {interface_view['view_name']}")
    print(f"\nGenerated CDS Code:")
    print("-" * 80)
    print(consumption_view['code'])
    print("-" * 80)
    
    return consumption_view


def example_with_associations():
    """Example: Generate views with associations."""
    print("\n" + "=" * 80)
    print("Example 3: Generate Views with Associations")
    print("=" * 80)
    
    # Table design with relationships
    table_design = {
        "table_name": "Z_COMMON_CODE",
        "description": "Common Code with Group Reference",
        "fields": [
            {
                "field_name": "CLIENT",
                "data_type": "CLNT",
                "length": 3,
                "is_key": True,
                "description": "Client"
            },
            {
                "field_name": "GROUP_CODE",
                "data_type": "CHAR",
                "length": 10,
                "is_key": True,
                "description": "Code Group"
            },
            {
                "field_name": "CODE",
                "data_type": "CHAR",
                "length": 10,
                "is_key": True,
                "description": "Code"
            },
            {
                "field_name": "CODE_NAME",
                "data_type": "CHAR",
                "length": 40,
                "is_key": False,
                "description": "Code Name"
            }
        ],
        "relationships": [
            {
                "type": "association",
                "target_table": "Z_CODE_GROUP",
                "cardinality": "0..1",
                "description": "Reference to Code Group"
            }
        ]
    }
    
    generator = CDSViewGenerator()
    interface_view = generator.generate_interface_view(table_design)
    
    print(f"\nGenerated View Name: {interface_view['view_name']}")
    print(f"Associations: {len(interface_view['associations'])}")
    print(f"\nGenerated CDS Code:")
    print("-" * 80)
    print(interface_view['code'])
    print("-" * 80)
    
    return interface_view


def example_add_value_help():
    """Example: Add value help to a field."""
    print("\n" + "=" * 80)
    print("Example 4: Add Value Help to Field")
    print("=" * 80)
    
    # Generate basic consumption view first
    table_design = {
        "table_name": "Z_COMMON_CODE",
        "description": "Common Code Table",
        "fields": [
            {
                "field_name": "CLIENT",
                "data_type": "CLNT",
                "length": 3,
                "is_key": True,
                "description": "Client"
            },
            {
                "field_name": "GROUP_CODE",
                "data_type": "CHAR",
                "length": 10,
                "is_key": True,
                "description": "Code Group"
            },
            {
                "field_name": "CODE",
                "data_type": "CHAR",
                "length": 10,
                "is_key": True,
                "description": "Code"
            }
        ],
        "relationships": []
    }
    
    generator = CDSViewGenerator()
    interface_view = generator.generate_interface_view(table_design)
    consumption_view = generator.generate_consumption_view(interface_view)
    
    # Add value help for GroupCode field
    field = {"cds_name": "GroupCode"}
    value_help_config = {
        "entity": "ZI_CODE_GROUP",
        "element": "GroupCode"
    }
    
    updated_code = generator.add_value_help(
        consumption_view['code'],
        field,
        value_help_config
    )
    
    print(f"\nOriginal Code:")
    print("-" * 80)
    print(consumption_view['code'])
    print("-" * 80)
    
    print(f"\nUpdated Code with Value Help:")
    print("-" * 80)
    print(updated_code)
    print("-" * 80)


def example_full_workflow():
    """Example: Complete workflow from requirements to CDS views."""
    print("\n" + "=" * 80)
    print("Example 5: Complete Workflow - Requirements to CDS Views")
    print("=" * 80)
    
    # Business requirements
    requirements = """
    공통코드 관리 시스템을 개발하고 싶습니다.
    
    요구사항:
    - 코드그룹은 그룹코드, 그룹명, 설명을 가집니다
    - 공통코드는 그룹코드, 코드, 코드명, 설명, 정렬순서를 가집니다
    - 공통코드는 코드그룹에 속합니다
    """
    
    print("\nBusiness Requirements:")
    print("-" * 80)
    print(requirements)
    print("-" * 80)
    
    # Step 1: Parse requirements
    parser = RequirementsParser()
    parsed = parser.parse(requirements)
    print(f"\nParsed Entities: {len(parsed['entities'])}")
    for entity in parsed['entities']:
        print(f"  - {entity['name']}: {len(entity['attributes'])} attributes")
    
    # Step 2: Design tables
    designer = TableDesigner()
    tables = designer.design_tables(parsed['entities'])
    print(f"\nDesigned Tables: {len(tables)}")
    for table in tables:
        print(f"  - {table.table_name}: {len(table.fields)} fields")
    
    # Step 3: Generate CDS views
    generator = CDSViewGenerator()
    all_views = []
    
    for table in tables:
        # Convert TableDesign to dict
        table_dict = {
            "table_name": table.table_name,
            "description": table.description,
            "fields": [
                {
                    "field_name": f.field_name,
                    "data_type": f.data_type,
                    "length": f.length,
                    "is_key": f.is_key,
                    "description": f.description
                }
                for f in table.fields
            ],
            "relationships": table.relationships
        }
        
        # Generate interface view
        interface_view = generator.generate_interface_view(table_dict)
        all_views.append(interface_view)
        
        # Generate consumption view
        consumption_view = generator.generate_consumption_view(
            interface_view,
            ui_requirements={"search_enabled": True}
        )
        all_views.append(consumption_view)
    
    print(f"\nGenerated CDS Views: {len(all_views)}")
    for view in all_views:
        print(f"  - {view['view_name']} ({view['view_type']})")
    
    # Display first view as example
    print(f"\nExample Generated View ({all_views[0]['view_name']}):")
    print("-" * 80)
    print(all_views[0]['code'])
    print("-" * 80)


def main():
    """Run all examples."""
    print("\n")
    print("=" * 80)
    print("CDS View Generator Examples")
    print("=" * 80)
    
    try:
        # Run examples
        example_basic_interface_view()
        example_consumption_view_with_ui()
        example_with_associations()
        example_add_value_help()
        example_full_workflow()
        
        print("\n" + "=" * 80)
        print("All examples completed successfully!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
