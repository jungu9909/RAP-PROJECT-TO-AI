"""
Test associations.j2 macro library

Verifies that the association and composition macros work correctly
with all cardinality patterns.
"""

import pytest
from jinja2 import Environment, FileSystemLoader
import os


@pytest.fixture
def jinja_env():
    """Create Jinja2 environment with templates directory"""
    template_dir = os.path.join(os.path.dirname(__file__), '..', 'templates')
    return Environment(
        loader=FileSystemLoader(template_dir),
        trim_blocks=True,
        lstrip_blocks=True
    )


def test_association_macro_required(jinja_env):
    """Test association macro with required cardinality [1..1]"""
    template = jinja_env.from_string("""
{%- from '_macros/associations.j2' import association -%}
{{ association(
    cardinality='1..1',
    target='ZI_TEAM',
    alias='_Team',
    source_field='TeamID',
    target_field='TeamID'
) }}
""")
    
    result = template.render().strip()
    assert 'association [1..1] to ZI_TEAM as _Team' in result
    assert 'on $projection.TeamID = _Team.TeamID' in result


def test_association_macro_optional(jinja_env):
    """Test association macro with optional cardinality [0..1]"""
    template = jinja_env.from_string("""
{%- from '_macros/associations.j2' import association -%}
{{ association(
    cardinality='0..1',
    target='ZI_LOOKUP',
    alias='_Lookup',
    source_field='LookupID',
    target_field='LookupID'
) }}
""")
    
    result = template.render().strip()
    assert 'association [0..1] to ZI_LOOKUP as _Lookup' in result
    assert 'on $projection.LookupID = _Lookup.LookupID' in result


def test_composition_macro_required(jinja_env):
    """Test composition macro with required cardinality [1..*]"""
    template = jinja_env.from_string("""
{%- from '_macros/associations.j2' import composition -%}
{{ composition(
    cardinality='1..*',
    target='ZI_PLAYER',
    alias='_Players'
) }}
""")
    
    result = template.render().strip()
    assert 'composition [1..*] of ZI_PLAYER as _Players' in result


def test_composition_macro_optional(jinja_env):
    """Test composition macro with optional cardinality [0..*]"""
    template = jinja_env.from_string("""
{%- from '_macros/associations.j2' import composition -%}
{{ composition(
    cardinality='0..*',
    target='ZI_CHILD',
    alias='_Children'
) }}
""")
    
    result = template.render().strip()
    assert 'composition [0..*] of ZI_CHILD as _Children' in result


def test_association_multi_conditions(jinja_env):
    """Test association with multiple join conditions"""
    template = jinja_env.from_string("""
{%- from '_macros/associations.j2' import association_multi -%}
{{ association_multi(
    cardinality='0..1',
    target='ZI_LOOKUP',
    alias='_Lookup',
    conditions=[
        {'source': 'Field1', 'target': 'Field1'},
        {'source': 'Field2', 'target': 'Field2'}
    ]
) }}
""")
    
    result = template.render().strip()
    assert 'association [0..1] to ZI_LOOKUP as _Lookup' in result
    assert '$projection.Field1 = _Lookup.Field1' in result
    assert '$projection.Field2 = _Lookup.Field2' in result


def test_association_to_parent(jinja_env):
    """Test association to parent macro"""
    template = jinja_env.from_string("""
{%- from '_macros/associations.j2' import association_to_parent -%}
{{ association_to_parent(
    target='ZR_MATCH',
    alias='_Match',
    source_field='MatchID',
    target_field='MatchID'
) }}
""")
    
    result = template.render().strip()
    assert 'association to parent ZR_MATCH as _Match' in result
    assert 'on $projection.MatchID = _Match.MatchID' in result


def test_association_list(jinja_env):
    """Test generating multiple associations from list"""
    template = jinja_env.from_string("""
{%- from '_macros/associations.j2' import association_list -%}
{{ association_list([
    {'cardinality': '1..1', 'target': 'ZI_TEAM', 'alias': '_HomeTeam', 'source': 'HomeTeamID', 'target_field': 'TeamID'},
    {'cardinality': '1..1', 'target': 'ZI_TEAM', 'alias': '_AwayTeam', 'source': 'AwayTeamID', 'target_field': 'TeamID'}
]) }}
""")
    
    result = template.render().strip()
    assert 'association [1..1] to ZI_TEAM as _HomeTeam' in result
    assert 'on $projection.HomeTeamID = _HomeTeam.TeamID' in result
    assert 'association [1..1] to ZI_TEAM as _AwayTeam' in result
    assert 'on $projection.AwayTeamID = _AwayTeam.TeamID' in result


def test_composition_list(jinja_env):
    """Test generating multiple compositions from list"""
    template = jinja_env.from_string("""
{%- from '_macros/associations.j2' import composition_list -%}
{{ composition_list([
    {'cardinality': '1..*', 'target': 'ZI_PLAYER_HOME', 'alias': '_PlayerHome'},
    {'cardinality': '0..*', 'target': 'ZI_PLAYER_AWAY', 'alias': '_PlayerAway'}
]) }}
""")
    
    result = template.render().strip()
    assert 'composition [1..*] of ZI_PLAYER_HOME as _PlayerHome' in result
    assert 'composition [0..*] of ZI_PLAYER_AWAY as _PlayerAway' in result


def test_expose_associations(jinja_env):
    """Test exposing associations in view body"""
    template = jinja_env.from_string("""
{%- from '_macros/associations.j2' import expose_associations -%}
{{ expose_associations(['_Team', '_Sport', '_Status']) }}
""")
    
    result = template.render().strip()
    assert '/* Associations */' in result
    assert '_Team,' in result
    assert '_Sport,' in result
    assert '_Status' in result


def test_root_view_associations(jinja_env):
    """Test root view associations block with compositions and associations"""
    template = jinja_env.from_string("""
{%- from '_macros/associations.j2' import root_view_associations -%}
{{ root_view_associations(
    compositions=[
        {'cardinality': '1..*', 'target': 'ZI_CHILD', 'alias': '_Children'}
    ],
    associations=[
        {'cardinality': '1..1', 'target': 'ZI_LOOKUP', 'alias': '_Lookup', 'source': 'LookupID', 'target_field': 'LookupID'}
    ]
) }}
""")
    
    result = template.render().strip()
    assert 'composition [1..*] of ZI_CHILD as _Children' in result
    assert 'association [1..1] to ZI_LOOKUP as _Lookup' in result
    assert 'on $projection.LookupID = _Lookup.LookupID' in result


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
