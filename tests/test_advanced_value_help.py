"""
Test Advanced Value Help Patterns

This test verifies that the templates correctly render advanced value help patterns
including dependent filters, collective value helps, and useForValidation.
"""

import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader


def test_advanced_value_help_root_view():
    """Test root view template with advanced value help patterns"""
    
    # Load context
    context_path = Path("tests/fixtures/template_contexts/advanced_value_help_context.json")
    with open(context_path, 'r', encoding='utf-8') as f:
        context = json.load(f)
    
    # Setup Jinja2 environment
    template_dir = Path("templates")
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    
    # Load and render template
    template = env.get_template("cds/root_view.cds.j2")
    output = template.render(context)
    
    print("=" * 80)
    print("ROOT VIEW OUTPUT")
    print("=" * 80)
    print(output)
    print("=" * 80)
    
    # Verify patterns
    assert "@Consumption.valueHelpDefinition" in output, "Value help definition missing"
    assert "additionalBinding" in output, "Additional binding missing"
    assert "usage: #FILTER" in output, "Filter usage missing"
    assert "usage: #RESULT" in output, "Result usage missing"
    assert "useForValidation: true" in output, "useForValidation missing"
    assert "qualifier:" in output, "Qualifier missing"
    assert "label:" in output, "Label missing"
    assert "@ObjectModel.foreignKey.association" in output, "Foreign key association missing"
    
    # Verify specific patterns
    assert "'/DMO/FSA_I_Contact'" in output, "Dependent filter entity missing"
    assert "localElement: 'Country'" in output, "Local element binding missing"
    assert "'/DMO/FSA_D_CountryCVH'" in output, "Collective value help entity missing"
    assert "'RegionValueHelp'" in output, "Qualifier value missing"
    
    print("\n✓ All root view assertions passed")
    return output


def test_advanced_value_help_consumption_view():
    """Test consumption view template with advanced value help patterns"""
    
    # Load context and modify for consumption view
    context_path = Path("tests/fixtures/template_contexts/advanced_value_help_context.json")
    with open(context_path, 'r', encoding='utf-8') as f:
        context = json.load(f)
    
    # Modify for consumption view
    context['entity']['view_name'] = 'ZC_SAMPLE_ENTITY'
    context['entity']['interface_view'] = 'ZR_SAMPLE_ENTITY'
    context['entity']['provider_contract'] = 'transactional_query'
    
    # Setup Jinja2 environment
    template_dir = Path("templates")
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    
    # Load and render template
    template = env.get_template("cds/consumption_view.cds.j2")
    output = template.render(context)
    
    print("\n" + "=" * 80)
    print("CONSUMPTION VIEW OUTPUT")
    print("=" * 80)
    print(output)
    print("=" * 80)
    
    # Verify patterns
    assert "@Consumption.valueHelpDefinition" in output, "Value help definition missing"
    assert "additionalBinding" in output, "Additional binding missing"
    assert "usage: #FILTER" in output, "Filter usage missing"
    assert "usage: #RESULT" in output, "Result usage missing"
    assert "useForValidation: true" in output, "useForValidation missing"
    assert "@ObjectModel.foreignKey.association" in output, "Foreign key association missing"
    
    print("\n✓ All consumption view assertions passed")
    return output


def test_advanced_value_help_interface_view():
    """Test interface view template with advanced value help patterns"""
    
    # Load context
    context_path = Path("tests/fixtures/template_contexts/advanced_value_help_context.json")
    with open(context_path, 'r', encoding='utf-8') as f:
        context = json.load(f)
    
    # Modify for interface view
    context['entity']['view_name'] = 'ZI_SAMPLE_ENTITY'
    
    # Setup Jinja2 environment
    template_dir = Path("templates")
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    
    # Load and render template
    template = env.get_template("cds/interface_view.cds.j2")
    output = template.render(context)
    
    print("\n" + "=" * 80)
    print("INTERFACE VIEW OUTPUT")
    print("=" * 80)
    print(output)
    print("=" * 80)
    
    # Verify patterns
    assert "@Consumption.valueHelpDefinition" in output, "Value help definition missing"
    assert "additionalBinding" in output, "Additional binding missing"
    assert "@ObjectModel.foreignKey.association" in output, "Foreign key association missing"
    
    print("\n✓ All interface view assertions passed")
    return output


if __name__ == "__main__":
    print("Testing Advanced Value Help Patterns\n")
    
    try:
        # Test all templates
        root_output = test_advanced_value_help_root_view()
        consumption_output = test_advanced_value_help_consumption_view()
        interface_output = test_advanced_value_help_interface_view()
        
        print("\n" + "=" * 80)
        print("ALL TESTS PASSED ✓")
        print("=" * 80)
        print("\nAdvanced value help patterns are correctly integrated into:")
        print("  - root_view.cds.j2")
        print("  - consumption_view.cds.j2")
        print("  - interface_view.cds.j2")
        print("\nSupported patterns:")
        print("  ✓ Dependent Filter (usage: #FILTER)")
        print("  ✓ Collective Value Help (usage: #RESULT)")
        print("  ✓ useForValidation")
        print("  ✓ Multiple value helps with qualifiers")
        print("  ✓ Foreign key associations")
        print("  ✓ Custom labels")
        
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        raise
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise
