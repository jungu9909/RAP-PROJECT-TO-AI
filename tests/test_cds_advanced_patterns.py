"""
Test CDS View Advanced Patterns (Task 24.8)

Tests the following patterns:
1. @ObjectModel.semanticKey support
2. @ObjectModel.foreignKey.association support
3. cast with preserving type pattern
4. Multiple value helps with qualifiers
5. additionalBinding with usage support
"""

import pytest
from jinja2 import Environment, FileSystemLoader
import os


@pytest.fixture
def jinja_env():
    """Create Jinja2 environment with templates directory"""
    template_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')
    return Environment(loader=FileSystemLoader(template_dir))


class TestSemanticKey:
    """Test @ObjectModel.semanticKey pattern"""

    def test_interface_view_semantic_key(self, jinja_env):
        """Test semantic key in interface view"""
        template = jinja_env.get_template('cds/interface_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZI_PRODUCT",
                "description": "Product Interface View",
                "table_name": "zproduct",
                "semantic_key": ["ProductID", "ProductName"],
                "fields": [
                    {
                        "source_name": "product_id",
                        "cds_name": "ProductID",
                        "is_key": True
                    },
                    {
                        "source_name": "product_name",
                        "cds_name": "ProductName",
                        "is_key": False
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        # Verify semantic key annotation
        assert "@ObjectModel.semanticKey: ['ProductID', 'ProductName']" in result
        assert "define root view entity ZI_PRODUCT" in result

    def test_root_view_semantic_key(self, jinja_env):
        """Test semantic key in root view"""
        template = jinja_env.get_template('cds/root_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZR_ORDER",
                "description": "Order Root View",
                "table_name": "zorder",
                "semantic_key": ["OrderID"],
                "fields": [
                    {
                        "source_name": "order_id",
                        "cds_name": "OrderID",
                        "is_key": True
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        assert "@ObjectModel.semanticKey: ['OrderID']" in result
        assert "@VDM.viewType: #TRANSACTIONAL" in result

    def test_consumption_view_semantic_key(self, jinja_env):
        """Test semantic key in consumption view"""
        template = jinja_env.get_template('cds/consumption_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZC_CUSTOMER",
                "description": "Customer Consumption View",
                "interface_view": "ZI_CUSTOMER",
                "semantic_key": ["CustomerID", "CustomerName"],
                "fields": [
                    {
                        "cds_name": "CustomerID",
                        "is_key": True
                    },
                    {
                        "cds_name": "CustomerName",
                        "is_key": False
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        assert "@ObjectModel.semanticKey: ['CustomerID', 'CustomerName']" in result


class TestForeignKeyAssociation:
    """Test @ObjectModel.foreignKey.association pattern"""

    def test_foreign_key_in_interface_view(self, jinja_env):
        """Test foreign key association in interface view"""
        template = jinja_env.get_template('cds/interface_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZI_ORDER",
                "description": "Order Interface View",
                "table_name": "zorder",
                "fields": [
                    {
                        "source_name": "order_id",
                        "cds_name": "OrderID",
                        "is_key": True
                    },
                    {
                        "source_name": "customer_id",
                        "cds_name": "CustomerID",
                        "is_key": False,
                        "object_model_foreign_key": {
                            "association": "_Customer"
                        }
                    }
                ],
                "associations": [
                    {
                        "cardinality": "0..1",
                        "target_entity": "ZI_CUSTOMER",
                        "alias": "_Customer",
                        "source_field": "CustomerID",
                        "target_field": "CustomerID"
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        assert "@ObjectModel.foreignKey.association: '_Customer'" in result
        assert "association [0..1] to ZI_CUSTOMER as _Customer" in result


class TestCastPreservingType:
    """Test cast with preserving type pattern"""

    def test_cast_in_interface_view(self, jinja_env):
        """Test cast preserving type in interface view"""
        template = jinja_env.get_template('cds/interface_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZI_TASK",
                "description": "Task Interface View",
                "table_name": "ztask",
                "fields": [
                    {
                        "source_name": "task_id",
                        "cds_name": "TaskID",
                        "is_key": True
                    },
                    {
                        "source_name": "progress_value",
                        "cds_name": "ProgressValue",
                        "is_key": False
                    },
                    {
                        "cds_name": "ProgressIndicator",
                        "is_key": False,
                        "cast_preserving_type": {
                            "source_field": "ProgressValue",
                            "target_type": "Z_PROGRESS_TYPE"
                        },
                        "description": "Progress as indicator"
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        assert "cast ( ProgressValue as Z_PROGRESS_TYPE preserving type ) as ProgressIndicator" in result
        assert "// Progress as indicator" in result

    def test_multiple_casts_in_root_view(self, jinja_env):
        """Test multiple cast operations in root view"""
        template = jinja_env.get_template('cds/root_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZR_METRIC",
                "description": "Metric Root View",
                "table_name": "zmetric",
                "fields": [
                    {
                        "source_name": "metric_id",
                        "cds_name": "MetricID",
                        "is_key": True
                    },
                    {
                        "source_name": "value",
                        "cds_name": "Value",
                        "is_key": False
                    },
                    {
                        "cds_name": "ProgressBar",
                        "is_key": False,
                        "cast_preserving_type": {
                            "source_field": "Value",
                            "target_type": "Z_PROGRESS_TYPE"
                        }
                    },
                    {
                        "cds_name": "RadialChart",
                        "is_key": False,
                        "cast_preserving_type": {
                            "source_field": "Value",
                            "target_type": "Z_RADIAL_TYPE"
                        }
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        assert "cast ( Value as Z_PROGRESS_TYPE preserving type ) as ProgressBar" in result
        assert "cast ( Value as Z_RADIAL_TYPE preserving type ) as RadialChart" in result


class TestMultipleValueHelps:
    """Test multiple value helps with qualifiers"""

    def test_multiple_value_helps_interface_view(self, jinja_env):
        """Test multiple value helps in interface view"""
        template = jinja_env.get_template('cds/interface_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZI_CONTACT",
                "description": "Contact Interface View",
                "table_name": "zcontact",
                "fields": [
                    {
                        "source_name": "contact_id",
                        "cds_name": "ContactID",
                        "is_key": True
                    },
                    {
                        "source_name": "region",
                        "cds_name": "Region",
                        "is_key": False,
                        "consumption_value_help": [
                            {
                                "entity": "I_RegionVH",
                                "element": "Region",
                                "qualifier": "RegionStandard",
                                "label": "Standard Region",
                                "use_for_validation": True
                            },
                            {
                                "entity": "ZI_REGION_CUSTOM_VH",
                                "element": "RegionCode",
                                "qualifier": "RegionCustom",
                                "label": "Custom Region List"
                            }
                        ]
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        # Verify both value helps are present
        assert "qualifier: 'RegionStandard'" in result
        assert "qualifier: 'RegionCustom'" in result
        assert "label: 'Standard Region'" in result
        assert "label: 'Custom Region List'" in result
        assert "useForValidation: true" in result

    def test_single_value_help_backward_compatibility(self, jinja_env):
        """Test that single value help still works (backward compatibility)"""
        template = jinja_env.get_template('cds/root_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZR_PRODUCT",
                "description": "Product Root View",
                "table_name": "zproduct",
                "fields": [
                    {
                        "source_name": "product_id",
                        "cds_name": "ProductID",
                        "is_key": True
                    },
                    {
                        "source_name": "category",
                        "cds_name": "Category",
                        "is_key": False,
                        "consumption_value_help": {
                            "entity": "ZI_CATEGORY_VH",
                            "element": "CategoryID",
                            "use_for_validation": True
                        }
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        # Verify single value help works
        assert "@Consumption.valueHelpDefinition: [{ entity: { name: 'ZI_CATEGORY_VH'" in result
        assert "useForValidation: true" in result


class TestAdditionalBinding:
    """Test additionalBinding with usage patterns"""

    def test_dependent_filter_pattern(self, jinja_env):
        """Test dependent filter (usage: #FILTER)"""
        template = jinja_env.get_template('cds/root_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZR_ADDRESS",
                "description": "Address Root View",
                "table_name": "zaddress",
                "fields": [
                    {
                        "source_name": "address_id",
                        "cds_name": "AddressID",
                        "is_key": True
                    },
                    {
                        "source_name": "country",
                        "cds_name": "Country",
                        "is_key": False
                    },
                    {
                        "source_name": "region",
                        "cds_name": "Region",
                        "is_key": False,
                        "consumption_value_help": {
                            "entity": "I_Region",
                            "element": "Region",
                            "use_for_validation": True,
                            "additional_binding": [
                                {
                                    "element": "Country",
                                    "local_element": "Country",
                                    "usage": "FILTER"
                                }
                            ]
                        }
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        assert "additionalBinding:" in result
        assert "element: 'Country'" in result
        assert "localElement: 'Country'" in result
        assert "usage: #FILTER" in result

    def test_collective_value_help_pattern(self, jinja_env):
        """Test collective value help (usage: #RESULT)"""
        template = jinja_env.get_template('cds/consumption_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZC_LOCATION",
                "description": "Location Consumption View",
                "interface_view": "ZI_LOCATION",
                "fields": [
                    {
                        "cds_name": "LocationID",
                        "is_key": True
                    },
                    {
                        "cds_name": "Country",
                        "is_key": False,
                        "consumption_value_help": {
                            "entity": "ZI_COUNTRY_REGION_CVH",
                            "element": "Country",
                            "label": "Country with Region",
                            "use_for_validation": True,
                            "additional_binding": [
                                {
                                    "element": "Region",
                                    "local_element": "Region",
                                    "usage": "RESULT"
                                },
                                {
                                    "element": "City",
                                    "local_element": "City",
                                    "usage": "RESULT"
                                }
                            ]
                        }
                    },
                    {
                        "cds_name": "Region",
                        "is_key": False
                    },
                    {
                        "cds_name": "City",
                        "is_key": False
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        assert "usage: #RESULT" in result
        assert "element: 'Region'" in result
        assert "element: 'City'" in result


class TestCombinedPatterns:
    """Test combination of multiple patterns"""

    def test_all_patterns_combined(self, jinja_env):
        """Test all advanced patterns in one view"""
        template = jinja_env.get_template('cds/interface_view.cds.j2')
        
        context = {
            "entity": {
                "view_name": "ZI_PROJECT",
                "description": "Project Management Interface View",
                "table_name": "zproject",
                "semantic_key": ["ProjectID", "ProjectName"],
                "fields": [
                    {
                        "source_name": "project_id",
                        "cds_name": "ProjectID",
                        "is_key": True
                    },
                    {
                        "source_name": "project_name",
                        "cds_name": "ProjectName",
                        "is_key": False
                    },
                    {
                        "source_name": "manager_id",
                        "cds_name": "ManagerID",
                        "is_key": False,
                        "object_model_foreign_key": {
                            "association": "_Manager"
                        },
                        "consumption_value_help": {
                            "entity": "ZI_EMPLOYEE_VH",
                            "element": "EmployeeID",
                            "label": "Project Manager",
                            "use_for_validation": True,
                            "additional_binding": [
                                {
                                    "element": "Department",
                                    "local_element": "Department",
                                    "usage": "RESULT"
                                }
                            ]
                        }
                    },
                    {
                        "source_name": "completion_pct",
                        "cds_name": "CompletionPercentage",
                        "is_key": False
                    },
                    {
                        "cds_name": "ProgressIndicator",
                        "is_key": False,
                        "cast_preserving_type": {
                            "source_field": "CompletionPercentage",
                            "target_type": "Z_PROGRESS_TYPE"
                        },
                        "description": "Visual progress indicator"
                    }
                ],
                "associations": [
                    {
                        "cardinality": "0..1",
                        "target_entity": "ZI_EMPLOYEE",
                        "alias": "_Manager",
                        "source_field": "ManagerID",
                        "target_field": "EmployeeID"
                    }
                ]
            }
        }
        
        result = template.render(context)
        
        # Verify all patterns are present
        assert "@ObjectModel.semanticKey: ['ProjectID', 'ProjectName']" in result
        assert "@ObjectModel.foreignKey.association: '_Manager'" in result
        assert "cast ( CompletionPercentage as Z_PROGRESS_TYPE preserving type )" in result
        assert "additionalBinding:" in result
        assert "usage: #RESULT" in result
        assert "useForValidation: true" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
