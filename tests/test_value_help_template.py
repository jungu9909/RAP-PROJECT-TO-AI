"""
Test Value Help View Template
Tests the value_help_view.cds.j2 template rendering
"""
import json
import os
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

def test_value_help_view_basic():
    """Test basic value help view rendering"""
    # Setup Jinja2 environment
    template_dir = Path(__file__).parent.parent / 'templates' / 'cds'
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape(),
        trim_blocks=True,
        lstrip_blocks=True
    )
    
    # Load template
    template = env.get_template('value_help_view.cds.j2')
    
    # Load context
    context_file = Path(__file__).parent / 'fixtures' / 'template_contexts' / 'value_help_view_context.json'
    with open(context_file, 'r', encoding='utf-8') as f:
        context = json.load(f)
    
    # Render template
    output = template.render(**context)
    
    # Verify output
    assert 'ZI_PLAYER_STDVH' in output
    assert '@VDM.viewType: #CONSUMPTION' in output
    assert '@Search.defaultSearchElement: true' in output
    assert '@Search.fuzzinessThreshold: 0.8' in output
    assert '@UI.lineItem' in output
    assert '@UI.selectionField' in output
    assert 'PlayerID' in output
    assert 'PlayerName' in output
    assert 'TeamID' in output
    assert 'ZI_TEAM_STDVH' in output
    
    print("✓ Basic value help view test passed")
    print("\nGenerated Output:")
    print("=" * 80)
    print(output)
    print("=" * 80)
    
    return output

def test_value_help_view_with_filter():
    """Test value help view with where clause"""
    # Setup Jinja2 environment
    template_dir = Path(__file__).parent.parent / 'templates' / 'cds'
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape(),
        trim_blocks=True,
        lstrip_blocks=True
    )
    
    # Load template
    template = env.get_template('value_help_view.cds.j2')
    
    # Load context
    context_file = Path(__file__).parent / 'fixtures' / 'template_contexts' / 'value_help_view_filtered_context.json'
    with open(context_file, 'r', encoding='utf-8') as f:
        context = json.load(f)
    
    # Render template
    output = template.render(**context)
    
    # Verify output
    assert 'ZI_TEAM_STDVH' in output
    assert "Status = 'A'" in output
    assert 'where' in output
    assert 'SportID' in output
    assert 'ZI_SPORT_STDVH' in output
    
    print("✓ Filtered value help view test passed")
    print("\nGenerated Output:")
    print("=" * 80)
    print(output)
    print("=" * 80)
    
    return output

if __name__ == '__main__':
    print("Testing Value Help View Template\n")
    test_value_help_view_basic()
    print("\n")
    test_value_help_view_with_filter()
    print("\n✓ All tests passed!")
