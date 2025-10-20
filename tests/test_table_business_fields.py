"""
Test table business fields definition with ROLLNAME references.
Tests task 5.3: Table Business Fields 정의
"""

import json
import pytest
from pathlib import Path
from jinja2 import Environment, FileSystemLoader


def test_table_business_fields_rendering():
    """Test that business fields with ROLLNAME are rendered correctly"""
    
    # Load template
    template_dir = Path(__file__).parent.parent / "templates" / "tables"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("table_definition.tabl.j2")
    
    # Load context
    context_file = Path(__file__).parent / "fixtures" / "template_contexts" / "table_business_fields_context.json"
    with open(context_file, 'r', encoding='utf-8') as f:
        context = json.load(f)
    
    # Render template
    output = template.render(**context)
    
    # Verify structure
    assert "<?xml version=\"1.0\" encoding=\"utf-8\"?>" in output
    assert "<TABNAME>ZSPORT</TABNAME>" in output
    assert "<DDTEXT>Sport Master Data</DDTEXT>" in output
    
    # Verify key fields section
    assert "<!-- KEY FIELDS -->" in output or "KEY FIELDS" in output
    assert "<FIELDNAME>CLIENT</FIELDNAME>" in output
    assert "<FIELDNAME>SPORT_ID</FIELDNAME>" in output
    assert "<KEYFLAG>X</KEYFLAG>" in output
    
    # Verify business fields section
    assert "<!-- BUSINESS FIELDS -->" in output or "BUSINESS FIELDS" in output
    
    # Verify business fields with ROLLNAME
    assert "<FIELDNAME>SPORT_NAME</FIELDNAME>" in output
    assert "<ROLLNAME>ZSPORT_NAME</ROLLNAME>" in output
    assert "<COMPTYPE>E</COMPTYPE>" in output
    
    assert "<FIELDNAME>DESCRIPTION</FIELDNAME>" in output
    assert "<ROLLNAME>ZDESCRIPTION</ROLLNAME>" in output
    
    # Verify field with value help
    assert "<FIELDNAME>CATEGORY_TYPE</FIELDNAME>" in output
    assert "<ROLLNAME>ZCATEGORY_TYPE</ROLLNAME>" in output
    assert "<VALEXI>X</VALEXI>" in output
    assert "<SHLPORIGIN>F</SHLPORIGIN>" in output
    
    # Verify foreign key field
    assert "<FIELDNAME>PARENT_SPORT_ID</FIELDNAME>" in output
    assert "<CHECKTABLE>ZSPORT</CHECKTABLE>" in output
    assert "<SHLPORIGIN>P</SHLPORIGIN>" in output
    
    # Verify numeric field
    assert "<FIELDNAME>MAX_PLAYERS</FIELDNAME>" in output
    assert "<ROLLNAME>ZPLAYER_COUNT</ROLLNAME>" in output
    
    # Verify boolean field
    assert "<FIELDNAME>IS_TEAM_SPORT</FIELDNAME>" in output
    assert "<ROLLNAME>ZBOOLEAN_FLAG</ROLLNAME>" in output
    
    # Verify ABP fields section
    assert "<!-- STANDARD ABP FIELDS" in output or "ABP FIELDS" in output
    assert "<FIELDNAME>CREATED_BY</FIELDNAME>" in output
    assert "<ROLLNAME>ABP_CREATION_USER</ROLLNAME>" in output
    
    # Verify foreign key definitions
    assert "<!-- FOREIGN KEY DEFINITIONS -->" in output or "FOREIGN KEY" in output
    assert "<DD05M_TABLE>" in output
    assert "<CHECKFIELD>SPORT_ID</CHECKFIELD>" in output
    
    # Verify cardinality definitions
    assert "<!-- CARDINALITY DEFINITIONS -->" in output or "CARDINALITY" in output
    assert "<DD08V_TABLE>" in output
    assert "<CARD>CN</CARD>" in output
    
    print("✓ Business fields with ROLLNAME rendered correctly")
    print("✓ Key fields separated from business fields")
    print("✓ Value help fields (VALEXI, SHLPORIGIN) supported")
    print("✓ Foreign key fields with CHECKTABLE supported")
    print("✓ ABP fields section included")


def test_business_field_patterns():
    """Test various business field patterns from zsport"""
    
    template_dir = Path(__file__).parent.parent / "templates" / "tables"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("table_definition.tabl.j2")
    
    # Test context with different field patterns
    context = {
        "table_name": "ZTEST",
        "description": "Test Table",
        "fields": [
            {
                "name": "TEST_ID",
                "rollname": "ZTEST_ID",
                "key": True,
                "not_null": True
            },
            {
                "name": "NAME_FIELD",
                "rollname": "ZNAME",
                "not_null": True
            },
            {
                "name": "STATUS",
                "rollname": "ZSTATUS",
                "valexi": True,
                "shlporigin": "F"
            },
            {
                "name": "LOOKUP_ID",
                "rollname": "ZLOOKUP_ID",
                "checktable": "ZLOOKUP",
                "shlporigin": "P"
            }
        ]
    }
    
    output = template.render(**context)
    
    # Verify all ROLLNAME references use COMPTYPE='E'
    lines = output.split('\n')
    rollname_indices = [i for i, line in enumerate(lines) if '<ROLLNAME>' in line]
    
    for idx in rollname_indices:
        # Find COMPTYPE in nearby lines
        comptype_found = False
        for offset in range(-5, 10):
            if idx + offset < len(lines) and '<COMPTYPE>E</COMPTYPE>' in lines[idx + offset]:
                comptype_found = True
                break
        assert comptype_found, f"COMPTYPE='E' not found near ROLLNAME at line {idx}"
    
    print("✓ All ROLLNAME fields have COMPTYPE='E'")
    print("✓ Business field patterns validated")


if __name__ == "__main__":
    test_table_business_fields_rendering()
    test_business_field_patterns()
    print("\n✅ All business fields tests passed!")
