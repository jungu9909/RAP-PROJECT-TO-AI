"""
Test semantic pattern rendering in CDS view templates.

This test verifies that the interface_view.cds.j2 and root_view.cds.j2 templates
correctly render semantic annotations for:
- @Semantics.imageUrl
- @Semantics.eMail.address
- @Semantics.telephone.type
- @Semantics.timeZone
- @Semantics.timeZoneReference
"""

import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader


def test_semantic_patterns_interface_view():
    """Test semantic patterns in interface view template."""
    
    # Load template
    template_dir = Path(__file__).parent.parent / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("cds/interface_view.cds.j2")
    
    # Load context
    context_file = Path(__file__).parent / "fixtures" / "template_contexts" / "semantic_patterns_context.json"
    with open(context_file, 'r', encoding='utf-8') as f:
        context = json.load(f)
    
    # Render template
    output = template.render(**context)
    
    # Verify semantic annotations are present
    assert "@Semantics.eMail.address: true" in output, "Email semantic annotation missing"
    assert "@Semantics.telephone.type: [#CELL]" in output, "Telephone (CELL) semantic annotation missing"
    assert "@Semantics.telephone.type: [#WORK]" in output, "Telephone (WORK) semantic annotation missing"
    assert "@Semantics.imageUrl: true" in output, "Image URL semantic annotation missing"
    assert "@Semantics.timeZone: true" in output, "Timezone semantic annotation missing"
    assert "@Semantics.timeZoneReference: 'Timezone'" in output, "Timezone reference semantic annotation missing"
    
    # Verify field names are present
    assert "email as Email" in output
    assert "telephone as Telephone" in output
    assert "profile_image_url as ProfileImageUrl" in output
    assert "timezone as Timezone" in output
    assert "last_contact_time as LastContactTime" in output
    
    print("✓ Interface view semantic patterns test passed")
    print("\nGenerated output:")
    print(output)
    return output


def test_semantic_patterns_root_view():
    """Test semantic patterns in root view template."""
    
    # Load template
    template_dir = Path(__file__).parent.parent / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("cds/root_view.cds.j2")
    
    # Load context and modify for root view
    context_file = Path(__file__).parent / "fixtures" / "template_contexts" / "semantic_patterns_context.json"
    with open(context_file, 'r', encoding='utf-8') as f:
        context = json.load(f)
    
    # Change view name for root view
    context['entity']['view_name'] = 'ZR_CONTACT'
    context['entity']['description'] = 'Contact Root View with Semantic Patterns'
    
    # Render template
    output = template.render(**context)
    
    # Verify semantic annotations are present
    assert "@Semantics.eMail.address: true" in output, "Email semantic annotation missing"
    assert "@Semantics.telephone.type: [#CELL]" in output, "Telephone (CELL) semantic annotation missing"
    assert "@Semantics.telephone.type: [#WORK]" in output, "Telephone (WORK) semantic annotation missing"
    assert "@Semantics.imageUrl: true" in output, "Image URL semantic annotation missing"
    assert "@Semantics.timeZone: true" in output, "Timezone semantic annotation missing"
    assert "@Semantics.timeZoneReference: 'Timezone'" in output, "Timezone reference semantic annotation missing"
    
    # Verify root view specific annotations
    assert "@VDM.viewType: #TRANSACTIONAL" in output
    assert "define root view entity ZR_CONTACT" in output
    
    print("✓ Root view semantic patterns test passed")
    print("\nGenerated output:")
    print(output)
    return output


def test_multiple_telephone_types():
    """Test multiple telephone types in a single field."""
    
    # Load template
    template_dir = Path(__file__).parent.parent / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("cds/interface_view.cds.j2")
    
    # Create context with multiple telephone types
    context = {
        "entity": {
            "view_name": "ZI_CONTACT_MULTI",
            "description": "Contact with Multiple Phone Types",
            "table_name": "zcontact",
            "fields": [
                {
                    "source_name": "contact_id",
                    "cds_name": "ContactID",
                    "is_key": True
                },
                {
                    "source_name": "phone",
                    "cds_name": "Phone",
                    "is_key": False,
                    "semantics_telephone": {
                        "types": ["CELL", "PREF"]
                    }
                }
            ],
            "associations": []
        }
    }
    
    # Render template
    output = template.render(**context)
    
    # Verify multiple types are rendered correctly
    assert "@Semantics.telephone.type: [#CELL, #PREF]" in output, "Multiple telephone types not rendered correctly"
    
    print("✓ Multiple telephone types test passed")
    print("\nGenerated output:")
    print(output)
    return output


if __name__ == "__main__":
    print("Testing Semantic Patterns in CDS View Templates\n")
    print("=" * 60)
    
    try:
        test_semantic_patterns_interface_view()
        print("\n" + "=" * 60 + "\n")
        
        test_semantic_patterns_root_view()
        print("\n" + "=" * 60 + "\n")
        
        test_multiple_telephone_types()
        print("\n" + "=" * 60 + "\n")
        
        print("✅ All semantic pattern tests passed!")
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        raise
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        raise
