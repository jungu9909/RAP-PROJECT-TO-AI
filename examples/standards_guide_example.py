"""
Example usage of StandardsGuideCompiler

This example demonstrates how to use the StandardsGuideCompiler to generate
comprehensive standards guides from pattern analysis results.
"""

import asyncio
from src.reports.standards_guide import StandardsGuideCompiler


def example_compile_guide_markdown():
    """Example: Compile a standards guide in markdown format."""
    print("=" * 80)
    print("Example: Compile Standards Guide (Markdown)")
    print("=" * 80)
    
    # Initialize compiler
    compiler = StandardsGuideCompiler()
    
    # Sample official patterns (from official SAP RAP repository analysis)
    official_patterns = {
        "repository_url": "https://github.com/SAP-samples/abap-platform-rap-workshops",
        "branch": "main",
        "cds_patterns": [
            {
                "entity_name": "ZI_TravelTP",
                "view_type": "basic",
                "annotations": [
                    {"name": "EndUserText.label", "value": "'Travel'"},
                    {"name": "AccessControl.authorizationCheck", "value": "#CHECK"}
                ],
                "associations": [
                    {
                        "cardinality": "0..1",
                        "target_entity": "/DMO/I_Agency",
                        "alias": "_Agency"
                    }
                ],
                "fields": [
                    {"name": "TravelID", "is_key": True},
                    {"name": "AgencyID", "is_key": False}
                ]
            }
        ],
        "behavior_patterns": [
            {
                "entity_name": "ZI_TravelTP",
                "behavior_type": "managed",
                "features": ["draft", "etag"],
                "actions": [
                    {"name": "acceptTravel", "is_internal": False},
                    {"name": "rejectTravel", "is_internal": False}
                ],
                "validations": [
                    {"name": "validateDates", "trigger": "save"}
                ]
            }
        ],
        "naming_conventions": {
            "entity_prefix": "sap_interface",
            "view_naming": "strict_sap_standard",
            "field_naming": "PascalCase",
            "consistency_score": 0.95,
            "entity_patterns": {
                "patterns": {
                    "sap_interface": {
                        "count": 10,
                        "percentage": 60,
                        "examples": ["ZI_TravelTP", "ZI_BookingTP"]
                    }
                }
            }
        },
        "summary": {
            "total_files": 15,
            "cds_count": 10,
            "behavior_count": 5
        }
    }
    
    # Sample custom patterns (from custom project analysis)
    custom_patterns = {
        "repository_url": "https://github.com/mycompany/rap-project",
        "branch": "main",
        "cds_patterns": [
            {
                "entity_name": "ZI_SALES_ORDER",
                "view_type": "basic",
                "annotations": [
                    {"name": "EndUserText.label", "value": "'Sales Order'"}
                ],
                "fields": [
                    {"name": "OrderID", "is_key": True}
                ]
            }
        ],
        "naming_conventions": {
            "entity_prefix": "custom_z_interface",
            "view_naming": "mixed",
            "field_naming": "PascalCase",
            "consistency_score": 0.72,
            "entity_patterns": {
                "patterns": {
                    "custom_z_interface": {
                        "count": 8,
                        "percentage": 80,
                        "examples": ["ZI_SALES_ORDER", "ZI_CUSTOMER"]
                    }
                }
            },
            "recommendations": [
                "Entity naming is inconsistent. Consider standardizing on 'custom_z_interface' pattern.",
                "View naming is inconsistent with view types."
            ]
        },
        "summary": {
            "total_files": 10,
            "cds_count": 8,
            "behavior_count": 2
        }
    }
    
    # Sample Fiori patterns
    fiori_patterns = {
        "ui_patterns": {
            "list_report": [
                {
                    "entity_name": "ZC_TravelTP",
                    "patterns": ["lineItem", "selectionFields"],
                    "ui_line_items": [
                        {"field": "TravelID", "position": 10, "importance": "#HIGH"},
                        {"field": "AgencyID", "position": 20, "importance": "#HIGH"}
                    ]
                }
            ]
        }
    }
    
    # Compile guide in markdown format
    guide = compiler.compile_guide(
        official_patterns=official_patterns,
        custom_patterns=custom_patterns,
        fiori_patterns=fiori_patterns,
        output_format="markdown"
    )
    
    print("\nGenerated Standards Guide (first 2000 characters):")
    print("-" * 80)
    print(guide[:2000])
    print("...")
    print("-" * 80)
    print(f"\nTotal guide length: {len(guide)} characters")
    print()


def example_compile_guide_json():
    """Example: Compile a standards guide in JSON format."""
    print("=" * 80)
    print("Example: Compile Standards Guide (JSON)")
    print("=" * 80)
    
    # Initialize compiler
    compiler = StandardsGuideCompiler()
    
    # Sample patterns
    official_patterns = {
        "naming_conventions": {
            "entity_prefix": "sap_interface",
            "field_naming": "PascalCase",
            "consistency_score": 0.95
        }
    }
    
    # Compile guide in JSON format
    guide_json = compiler.compile_guide(
        official_patterns=official_patterns,
        output_format="json"
    )
    
    print("\nGenerated Standards Guide (JSON format):")
    print("-" * 80)
    print(guide_json[:1000])
    print("...")
    print("-" * 80)
    print()


def example_naming_conventions_section():
    """Example: Generate naming conventions section only."""
    print("=" * 80)
    print("Example: Naming Conventions Section")
    print("=" * 80)
    
    # Initialize compiler
    compiler = StandardsGuideCompiler()
    
    # Sample patterns
    official_patterns = {
        "naming_conventions": {
            "entity_prefix": "sap_interface",
            "view_naming": "strict_sap_standard",
            "field_naming": "PascalCase",
            "entity_patterns": {
                "patterns": {
                    "sap_interface": {
                        "count": 10,
                        "percentage": 60,
                        "examples": ["ZI_TravelTP", "ZI_BookingTP"]
                    },
                    "sap_consumption": {
                        "count": 5,
                        "percentage": 30,
                        "examples": ["ZC_TravelTP", "ZC_BookingTP"]
                    }
                }
            }
        }
    }
    
    custom_patterns = {
        "naming_conventions": {
            "entity_prefix": "custom_z_interface",
            "consistency_score": 0.68,
            "recommendations": [
                "Low naming consistency. Strongly recommend establishing naming standards.",
                "Entity naming is inconsistent."
            ]
        }
    }
    
    # Generate naming conventions section
    section = compiler.create_naming_conventions_section(
        official_patterns=official_patterns,
        custom_patterns=custom_patterns
    )
    
    print("\nNaming Conventions Section:")
    print("-" * 80)
    print(section)
    print("-" * 80)
    print()


def example_pattern_catalog():
    """Example: Generate pattern catalog section."""
    print("=" * 80)
    print("Example: Pattern Catalog Section")
    print("=" * 80)
    
    # Initialize compiler
    compiler = StandardsGuideCompiler()
    
    # Sample patterns
    official_patterns = {
        "cds_patterns": [
            {
                "entity_name": "ZI_TravelTP",
                "view_type": "basic",
                "annotations": [
                    {"name": "EndUserText.label", "value": "'Travel'"},
                    {"name": "AccessControl.authorizationCheck", "value": "#CHECK"},
                    {"name": "Metadata.allowExtensions", "value": "true"}
                ],
                "associations": [
                    {
                        "cardinality": "0..1",
                        "target_entity": "/DMO/I_Agency",
                        "alias": "_Agency"
                    }
                ]
            }
        ],
        "behavior_patterns": [
            {
                "entity_name": "ZI_TravelTP",
                "behavior_type": "managed",
                "features": ["draft", "etag", "lock master"],
                "actions": [
                    {"name": "acceptTravel", "is_internal": False},
                    {"name": "rejectTravel", "is_internal": False}
                ]
            }
        ]
    }
    
    # Generate pattern catalog
    catalog = compiler.create_pattern_catalog(
        official_patterns=official_patterns,
        custom_patterns=None,
        fiori_patterns=None
    )
    
    print("\nPattern Catalog:")
    print("-" * 80)
    print(catalog[:1500])
    print("...")
    print("-" * 80)
    print()


def example_best_practices():
    """Example: Generate best practices section."""
    print("=" * 80)
    print("Example: Best Practices Section")
    print("=" * 80)
    
    # Initialize compiler
    compiler = StandardsGuideCompiler()
    
    # Generate best practices
    best_practices = compiler.highlight_best_practices(
        official_patterns=None,
        custom_patterns=None,
        fiori_patterns=None
    )
    
    print("\nBest Practices (first 2000 characters):")
    print("-" * 80)
    print(best_practices[:2000])
    print("...")
    print("-" * 80)
    print()


def main():
    """Run all examples."""
    print("\n" + "=" * 80)
    print("StandardsGuideCompiler Examples")
    print("=" * 80 + "\n")
    
    # Run examples
    example_compile_guide_markdown()
    example_compile_guide_json()
    example_naming_conventions_section()
    example_pattern_catalog()
    example_best_practices()
    
    print("\n" + "=" * 80)
    print("All examples completed!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
