"""
Example usage of the PatternReportGenerator class.

This example demonstrates how to generate markdown reports from
SAP RAP pattern analysis results.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.reports.pattern_report import PatternReportGenerator
from datetime import datetime


def example_basic_report():
    """Generate a basic report with minimal data."""
    print("=" * 80)
    print("Example 1: Basic Report")
    print("=" * 80)
    
    generator = PatternReportGenerator()
    
    analysis_results = {
        "repository_url": "https://github.com/SAP-samples/abap-platform-rap-workshops",
        "branch": "main",
        "analyzed_at": datetime.now().isoformat(),
        "summary": {
            "total_files": 5,
            "cds_count": 2,
            "behavior_count": 2,
            "ui_count": 1,
            "patterns_found": 15
        }
    }
    
    report = generator.generate_report(analysis_results)
    print(report)
    print("\n")


def example_cds_patterns_report():
    """Generate a report with CDS patterns."""
    print("=" * 80)
    print("Example 2: Report with CDS Patterns")
    print("=" * 80)
    
    generator = PatternReportGenerator()
    
    cds_patterns = [
        {
            "file_path": "src/zi_travel_m.ddls.asddls",
            "entity_name": "ZI_TRAVEL_M",
            "view_type": "basic",
            "naming_pattern": "custom_z_interface",
            "annotations": [
                {
                    "name": "EndUserText.label",
                    "value": "'Travel View'",
                    "parameters": {}
                },
                {
                    "name": "AccessControl.authorizationCheck",
                    "value": "#CHECK",
                    "parameters": {}
                },
                {
                    "name": "Metadata.allowExtensions",
                    "value": "true",
                    "parameters": {}
                }
            ],
            "associations": [
                {
                    "cardinality": "0..1",
                    "target_entity": "/DMO/I_Agency",
                    "alias": "_Agency",
                    "on_condition": "$projection.AgencyID = _Agency.AgencyID"
                },
                {
                    "cardinality": "0..1",
                    "target_entity": "/DMO/I_Customer",
                    "alias": "_Customer",
                    "on_condition": "$projection.CustomerID = _Customer.CustomerID"
                }
            ],
            "fields": [
                {"name": "TravelID", "source": "travel_id", "alias": "TravelID", "is_key": True, "is_association": False},
                {"name": "AgencyID", "source": "agency_id", "alias": "AgencyID", "is_key": False, "is_association": False},
                {"name": "CustomerID", "source": "customer_id", "alias": "CustomerID", "is_key": False, "is_association": False},
                {"name": "_Agency", "source": None, "alias": "_Agency", "is_key": False, "is_association": True},
                {"name": "_Customer", "source": None, "alias": "_Customer", "is_key": False, "is_association": True}
            ]
        },
        {
            "file_path": "src/zc_travel_m.ddls.asddls",
            "entity_name": "ZC_TRAVEL_M",
            "view_type": "consumption",
            "naming_pattern": "custom_z_consumption",
            "annotations": [
                {
                    "name": "EndUserText.label",
                    "value": "'Travel Projection'",
                    "parameters": {}
                },
                {
                    "name": "Metadata.allowExtensions",
                    "value": "true",
                    "parameters": {}
                }
            ],
            "associations": [],
            "fields": [
                {"name": "TravelID", "source": "TravelID", "alias": "TravelID", "is_key": True, "is_association": False},
                {"name": "AgencyID", "source": "AgencyID", "alias": "AgencyID", "is_key": False, "is_association": False}
            ]
        }
    ]
    
    analysis_results = {
        "repository_url": "https://github.com/SAP-samples/abap-platform-rap-workshops",
        "branch": "main",
        "analyzed_at": datetime.now().isoformat(),
        "cds_patterns": cds_patterns,
        "summary": {
            "total_files": 2,
            "cds_count": 2,
            "patterns_found": 5
        }
    }
    
    report = generator.generate_report(analysis_results)
    print(report)
    print("\n")


def example_behavior_patterns_report():
    """Generate a report with behavior patterns."""
    print("=" * 80)
    print("Example 3: Report with Behavior Patterns")
    print("=" * 80)
    
    generator = PatternReportGenerator()
    
    behavior_patterns = [
        {
            "file_path": "src/zbp_i_travel_m.clas.locals_imp.abap",
            "entity_name": "ZI_TRAVEL_M",
            "behavior_type": "managed",
            "features": ["draft", "etag", "lock", "persistent_table"],
            "actions": [
                {
                    "name": "acceptTravel",
                    "is_internal": False,
                    "is_factory": False,
                    "parameters": None,
                    "result": None
                },
                {
                    "name": "rejectTravel",
                    "is_internal": False,
                    "is_factory": False,
                    "parameters": None,
                    "result": None
                },
                {
                    "name": "createTravel",
                    "is_internal": False,
                    "is_factory": True,
                    "parameters": "$self",
                    "result": "[1]"
                }
            ],
            "validations": [
                {
                    "name": "validateAgency",
                    "trigger": "save",
                    "fields": ["AgencyID"],
                    "operations": ["create", "update"]
                },
                {
                    "name": "validateCustomer",
                    "trigger": "save",
                    "fields": ["CustomerID"],
                    "operations": ["create", "update"]
                }
            ],
            "determinations": [
                {
                    "name": "calculateTotalPrice",
                    "trigger": "modify",
                    "fields": ["BookingFee", "TotalPrice"],
                    "operations": ["create", "update"]
                }
            ]
        }
    ]
    
    analysis_results = {
        "repository_url": "https://github.com/SAP-samples/abap-platform-rap-workshops",
        "branch": "main",
        "analyzed_at": datetime.now().isoformat(),
        "behavior_patterns": behavior_patterns,
        "summary": {
            "total_files": 1,
            "behavior_count": 1,
            "patterns_found": 8
        }
    }
    
    report = generator.generate_report(analysis_results)
    print(report)
    print("\n")


def example_ui_patterns_report():
    """Generate a report with UI annotation patterns."""
    print("=" * 80)
    print("Example 4: Report with UI Patterns")
    print("=" * 80)
    
    generator = PatternReportGenerator()
    
    ui_patterns = [
        {
            "file_path": "src/zc_travel_m.ddls.asddls",
            "entity_name": "ZC_TRAVEL_M",
            "patterns": ["list_report", "object_page", "with_header_info", "full_fiori_elements"],
            "ui_line_items": [
                {
                    "field": "TravelID",
                    "position": 10,
                    "importance": "#HIGH",
                    "label": None,
                    "type": None,
                    "criticality": None,
                    "criticalityRepresentation": None,
                    "raw_value": "[{ position: 10, importance: #HIGH }]"
                },
                {
                    "field": "AgencyID",
                    "position": 20,
                    "importance": "#HIGH",
                    "label": None,
                    "type": None,
                    "criticality": None,
                    "criticalityRepresentation": None,
                    "raw_value": "[{ position: 20, importance: #HIGH }]"
                }
            ],
            "ui_field_groups": [
                {
                    "field": "TravelID",
                    "qualifier": "GeneralData",
                    "position": 10,
                    "importance": None,
                    "label": None,
                    "hidden": None,
                    "raw_value": "[{ qualifier: 'GeneralData', position: 10 }]"
                },
                {
                    "field": "Description",
                    "qualifier": "GeneralData",
                    "position": 20,
                    "importance": None,
                    "label": None,
                    "hidden": None,
                    "raw_value": "[{ qualifier: 'GeneralData', position: 20 }]"
                }
            ],
            "ui_facets": [
                {
                    "id": "GeneralData",
                    "purpose": "#STANDARD",
                    "type": "#FIELDGROUP_REFERENCE",
                    "label": "General Data",
                    "position": 10,
                    "targetQualifier": "GeneralData",
                    "targetElement": None,
                    "parentId": None,
                    "raw_value": "{ id: 'GeneralData', purpose: #STANDARD, type: #FIELDGROUP_REFERENCE }"
                }
            ],
            "ui_header_info": {
                "typeName": "Travel",
                "typeNamePlural": "Travels",
                "title": {"value": "TravelID"}
            }
        }
    ]
    
    analysis_results = {
        "repository_url": "https://github.com/SAP-samples/abap-platform-rap-workshops",
        "branch": "main",
        "analyzed_at": datetime.now().isoformat(),
        "ui_patterns": ui_patterns,
        "summary": {
            "total_files": 1,
            "ui_count": 1,
            "patterns_found": 7
        }
    }
    
    report = generator.generate_report(analysis_results)
    print(report)
    print("\n")


def example_naming_conventions_report():
    """Generate a report with naming conventions analysis."""
    print("=" * 80)
    print("Example 5: Report with Naming Conventions")
    print("=" * 80)
    
    generator = PatternReportGenerator()
    
    naming_conventions = {
        "entity_prefix": "custom_z_interface",
        "view_naming": "mostly_sap_standard",
        "field_naming": "PascalCase",
        "consistency_score": 0.85,
        "entity_patterns": {
            "dominant_pattern": "custom_z_interface",
            "patterns": {
                "custom_z_interface": {
                    "count": 8,
                    "percentage": 53.33,
                    "examples": ["ZI_TRAVEL_M", "ZI_BOOKING_M", "ZI_CONNECTION"]
                },
                "custom_z_consumption": {
                    "count": 5,
                    "percentage": 33.33,
                    "examples": ["ZC_TRAVEL_M", "ZC_BOOKING_M"]
                },
                "other": {
                    "count": 2,
                    "percentage": 13.33,
                    "examples": ["CUSTOM_VIEW"]
                }
            },
            "total_entities": 15,
            "common_prefixes": {"ZI_": 8, "ZC_": 5},
            "consistency": 0.53
        },
        "field_patterns": {
            "dominant_pattern": "PascalCase",
            "patterns": {
                "PascalCase": {
                    "count": 45,
                    "percentage": 90.0,
                    "examples": ["TravelID", "AgencyID", "CustomerName"]
                },
                "snake_case": {
                    "count": 5,
                    "percentage": 10.0,
                    "examples": ["travel_id", "agency_id"]
                }
            },
            "total_fields": 50,
            "consistency": 0.90
        },
        "recommendations": [
            "Good naming consistency overall, but there's room for improvement.",
            "Entity naming is inconsistent. Consider standardizing on 'custom_z_interface' pattern for all entities.",
            "Document your naming conventions in a team style guide for new developers."
        ]
    }
    
    analysis_results = {
        "repository_url": "https://github.com/SAP-samples/abap-platform-rap-workshops",
        "branch": "main",
        "analyzed_at": datetime.now().isoformat(),
        "naming_conventions": naming_conventions,
        "summary": {
            "total_files": 15,
            "patterns_found": 50
        }
    }
    
    report = generator.generate_report(analysis_results)
    print(report)
    print("\n")


def example_comprehensive_report():
    """Generate a comprehensive report with all pattern types."""
    print("=" * 80)
    print("Example 6: Comprehensive Report")
    print("=" * 80)
    
    generator = PatternReportGenerator()
    
    # Combine all patterns
    analysis_results = {
        "repository_url": "https://github.com/SAP-samples/abap-platform-rap-workshops",
        "branch": "main",
        "analyzed_at": datetime.now().isoformat(),
        "cds_patterns": [
            {
                "file_path": "src/zi_travel_m.ddls.asddls",
                "entity_name": "ZI_TRAVEL_M",
                "view_type": "basic",
                "naming_pattern": "custom_z_interface",
                "annotations": [
                    {"name": "EndUserText.label", "value": "'Travel View'", "parameters": {}}
                ],
                "associations": [
                    {
                        "cardinality": "0..1",
                        "target_entity": "/DMO/I_Agency",
                        "alias": "_Agency",
                        "on_condition": "$projection.AgencyID = _Agency.AgencyID"
                    }
                ],
                "fields": [
                    {"name": "TravelID", "is_key": True, "is_association": False}
                ]
            }
        ],
        "behavior_patterns": [
            {
                "file_path": "src/zbp_i_travel_m.clas.locals_imp.abap",
                "entity_name": "ZI_TRAVEL_M",
                "behavior_type": "managed",
                "features": ["draft", "etag"],
                "actions": [
                    {"name": "acceptTravel", "is_internal": False, "is_factory": False}
                ],
                "validations": [
                    {"name": "validateAgency", "trigger": "save", "fields": ["AgencyID"]}
                ],
                "determinations": []
            }
        ],
        "ui_patterns": [
            {
                "file_path": "src/zc_travel_m.ddls.asddls",
                "entity_name": "ZC_TRAVEL_M",
                "patterns": ["list_report", "object_page"],
                "ui_line_items": [
                    {"field": "TravelID", "position": 10, "importance": "#HIGH"}
                ],
                "ui_field_groups": [],
                "ui_facets": [],
                "ui_header_info": {"typeName": "Travel"}
            }
        ],
        "naming_conventions": {
            "entity_prefix": "custom_z_interface",
            "view_naming": "mostly_sap_standard",
            "field_naming": "PascalCase",
            "consistency_score": 0.85,
            "entity_patterns": {
                "dominant_pattern": "custom_z_interface",
                "patterns": {
                    "custom_z_interface": {"count": 8, "percentage": 80.0, "examples": ["ZI_TRAVEL_M"]}
                }
            },
            "field_patterns": {
                "dominant_pattern": "PascalCase",
                "patterns": {
                    "PascalCase": {"count": 45, "percentage": 90.0, "examples": ["TravelID"]}
                }
            },
            "recommendations": ["Good naming consistency overall."]
        },
        "summary": {
            "total_files": 25,
            "cds_count": 10,
            "behavior_count": 8,
            "ui_count": 7,
            "patterns_found": 45,
            "categories": ["CDS Views", "Behavior Definitions", "UI Annotations", "Naming Conventions"]
        }
    }
    
    report = generator.generate_report(analysis_results)
    print(report)
    print("\n")


def example_format_pattern_section():
    """Example of using format_pattern_section directly."""
    print("=" * 80)
    print("Example 7: Format Pattern Section")
    print("=" * 80)
    
    generator = PatternReportGenerator()
    
    patterns = [
        {
            "entity_name": "ZI_TRAVEL_M",
            "view_type": "basic",
            "file_path": "src/zi_travel_m.ddls.asddls"
        }
    ]
    
    section = generator.format_pattern_section(
        "Custom CDS Views",
        patterns,
        "cds"
    )
    
    print(section)
    print("\n")


def example_add_code_examples():
    """Example of using add_code_examples directly."""
    print("=" * 80)
    print("Example 8: Add Code Examples")
    print("=" * 80)
    
    generator = PatternReportGenerator()
    
    # CDS example
    cds_pattern = {
        "entity_name": "ZI_TRAVEL_M",
        "view_type": "basic",
        "annotations": [
            {"name": "EndUserText.label", "value": "'Travel'"}
        ],
        "fields": [
            {"name": "TravelID", "source": "travel_id", "is_key": True}
        ],
        "associations": []
    }
    
    print("CDS Code Example:")
    print(generator.add_code_examples(cds_pattern, "cds"))
    print("\n")
    
    # Behavior example
    behavior_pattern = {
        "entity_name": "ZI_TRAVEL_M",
        "behavior_type": "managed",
        "features": ["draft", "etag"],
        "actions": [
            {"name": "acceptTravel", "is_internal": False, "is_factory": False}
        ],
        "validations": [],
        "determinations": []
    }
    
    print("Behavior Code Example:")
    print(generator.add_code_examples(behavior_pattern, "behavior"))
    print("\n")


if __name__ == "__main__":
    # Run all examples
    example_basic_report()
    example_cds_patterns_report()
    example_behavior_patterns_report()
    example_ui_patterns_report()
    example_naming_conventions_report()
    example_comprehensive_report()
    example_format_pattern_section()
    example_add_code_examples()
