"""
Test Root View Template

This test verifies that the root_view.cds.j2 template renders correctly
according to zsport patterns and SAP RAP standards.
"""

import json
import os
from pathlib import Path
from jinja2 import Environment, FileSystemLoader


def test_root_view_template_renders():
    """Test that root view template renders without errors"""
    
    # Setup Jinja2 environment
    template_dir = Path(__file__).parent.parent / "templates"
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        trim_blocks=True,
        lstrip_blocks=True
    )
    
    # Load the template
    template = env.get_template("cds/root_view.cds.j2")
    
    # Load test context
    context_file = Path(__file__).parent / "fixtures" / "template_contexts" / "root_view_context.json"
    with open(context_file, 'r', encoding='utf-8') as f:
        context = json.load(f)
    
    # Render the template
    output = template.render(**context)
    
    # Basic assertions
    assert output is not None
    assert len(output) > 0
    
    # Check for required elements
    assert "@AccessControl.authorizationCheck: #CHECK" in output
    assert "@VDM.viewType: #TRANSACTIONAL" in output
    assert "define root view entity ZR_MATCH" in output
    assert "as select from zmatch as Match" in output
    
    # Check compositions
    assert "composition [1..*] of ZI_PLAYER_HOME as _PlayerHome" in output
    assert "composition [1..*] of ZI_PLAYER_AWAY as _PlayerAway" in output
    
    # Check associations
    assert "association [1..1] to ZI_TEAM as _HomeTeam" in output
    assert "on $projection.HomeTeamID = _HomeTeam.TeamID" in output
    assert "association [1..1] to ZI_TEAM as _AwayTeam" in output
    assert "on $projection.AwayTeamID = _AwayTeam.TeamID" in output
    assert "association [0..1] to ZI_MATCH_STAT_STDVH as _MatchStatus" in output
    
    # Check key field
    assert "key match_id as MatchID" in output
    
    # Check business fields
    assert "match_datetime as MatchDatetime" in output
    assert "home_team_id as HomeTeamID" in output
    assert "away_team_id as AwayTeamID" in output
    assert "status as Status" in output
    
    # Check ABP fields with semantics
    assert "@Semantics.user.createdBy: true" in output
    assert "created_by as CreatedBy" in output
    assert "@Semantics.systemDateTime.createdAt: true" in output
    assert "created_at as CreatedAt" in output
    assert "@Semantics.user.lastChangedBy: true" in output
    assert "local_last_changed_by as LocalLastChangedBy" in output
    assert "@Semantics.systemDateTime.localInstanceLastChangedAt: true" in output
    assert "local_last_changed_at as LocalLastChangedAt" in output
    assert "@Semantics.systemDateTime.lastChangedAt: true" in output
    assert "last_changed_at as LastChangedAt" in output
    
    # Check associations are exposed
    assert "/* Associations */" in output
    assert "_PlayerHome," in output
    assert "_PlayerAway," in output
    assert "_HomeTeam," in output
    assert "_AwayTeam," in output
    assert "_MatchStatus" in output
    
    print("✓ Root view template renders correctly")
    print("\nGenerated output preview:")
    print("=" * 80)
    print(output[:1000])
    print("..." if len(output) > 1000 else "")
    print("=" * 80)


def test_root_view_template_without_compositions():
    """Test root view template without compositions (simple entity)"""
    
    template_dir = Path(__file__).parent.parent / "templates"
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        trim_blocks=True,
        lstrip_blocks=True
    )
    
    template = env.get_template("cds/root_view.cds.j2")
    
    # Simple context without compositions
    context = {
        "entity": {
            "view_name": "ZR_SPORT",
            "description": "Sport Root View",
            "table_name": "zsport",
            "vdm_type": "TRANSACTIONAL",
            "include_abp_fields": True,
            "fields": [
                {
                    "source_name": "sport_id",
                    "cds_name": "SportID",
                    "is_key": True,
                    "is_abp": False
                },
                {
                    "source_name": "sport_name",
                    "cds_name": "SportName",
                    "is_key": False,
                    "is_abp": False
                }
            ],
            "associations": [
                {
                    "cardinality": "0..1",
                    "target": "ZI_SPORT_TYPE",
                    "alias": "_SportType",
                    "source_field": "SportTypeID",
                    "target_field": "SportTypeID",
                    "conditions": []
                }
            ]
        }
    }
    
    output = template.render(**context)
    
    assert "define root view entity ZR_SPORT" in output
    assert "as select from zsport" in output
    assert "key sport_id as SportID" in output
    assert "sport_name as SportName" in output
    assert "@Semantics.user.createdBy: true" in output
    assert "association [0..1] to ZI_SPORT_TYPE as _SportType" in output
    
    # Should not have composition keyword
    assert "composition" not in output
    
    print("✓ Root view template without compositions renders correctly")


if __name__ == "__main__":
    test_root_view_template_renders()
    print()
    test_root_view_template_without_compositions()
    print("\n✓ All root view template tests passed!")
