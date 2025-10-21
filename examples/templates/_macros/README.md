# SAP RAP Jinja2 Macro Library

This directory contains reusable Jinja2 macros for generating SAP RAP (ABAP RESTful Application Programming Model) artifacts based on patterns extracted from the zsport project.

## Overview

The macro library provides standardized, reusable snippets for common SAP RAP patterns, ensuring consistency and reducing code duplication across templates.

## Available Macro Files

### 1. `abp_fields.j2` - ABP Standard Fields

**Purpose**: Generate the 5 standard ABP audit fields with proper semantics annotations.

**Macros**:

- `abp_fields()` - Standard ABP fields with default naming
- `abp_fields_custom()` - ABP fields with custom field names

**Usage Example**:

```jinja2
{% from '_macros/abp_fields.j2' import abp_fields %}

define view entity ZI_ENTITY
  as select from zentity
{
  key entity_id as EntityID,
  name as Name,

  /* ABP Standard Fields */
  {{ abp_fields() }}
}
```

**Output**:

```cds
@Semantics.user.createdBy: true
created_by            as CreatedBy,

@Semantics.systemDateTime.createdAt: true
created_at            as CreatedAt,

@Semantics.user.localInstanceLastChangedBy: true
local_last_changed_by as LocalLastChangedBy,

@Semantics.systemDateTime.localInstanceLastChangedAt: true
local_last_changed_at as LocalLastChangedAt,

@Semantics.systemDateTime.lastChangedAt: true
last_changed_at       as LastChangedAt
```

---

### 2. `annotations.j2` - CDS Annotations

**Purpose**: Reusable annotation patterns for CDS views.

**Macros**:

- `text_association(field_name, text_field)` - Text element association
- `value_help(entity, element, ...)` - Value help definition
- `search_field(fuzziness, default)` - Search configuration
- `ui_text_arrangement(arrangement)` - UI text arrangement
- `large_object(...)` - Large object/attachment configuration
- `ui_line_item(position, importance)` - UI line item for value helps
- `ui_selection_field(position)` - UI selection field for filters
- `field_with_text_and_vh(...)` - Combined field with text and value help

**Usage Example**:

```jinja2
{% from '_macros/annotations.j2' import field_with_text_and_vh, search_field %}

define view entity ZI_PLAYER
  as select from zplayer
{
  key player_id as PlayerID,

  {{ field_with_text_and_vh(
    field_name='team_id',
    text_field='TeamName',
    vh_entity='ZI_TEAM_STDVH',
    vh_element='TeamID',
    text_arrangement='TEXT_ONLY'
  ) }} as TeamID,

  {{ search_field(fuzziness=0.8) }}
  name as Name
}
```

---

### 3. `associations.j2` - Associations and Compositions

**Purpose**: Reusable patterns for defining associations and compositions.

**Macros**:

- `association(cardinality, target, alias, source_field, target_field)` - Standard association
- `association_multi(...)` - Association with multiple join conditions
- `composition(cardinality, target, alias)` - Composition (parent-child)
- `association_to_parent(...)` - Child to parent association
- `association_list(associations)` - Generate multiple associations
- `composition_list(compositions)` - Generate multiple compositions
- `expose_associations(aliases)` - Expose associations in view body
- `expose_with_redirection(associations)` - Expose with redirection for projections

**Cardinality Patterns**:

- `[1..1]` - Required association (exactly one)
- `[0..1]` - Optional association (zero or one)
- `[1..*]` - Required composition (one to many)
- `[0..*]` - Optional composition (zero to many)

**Usage Example**:

```jinja2
{% from '_macros/associations.j2' import composition, association, expose_associations %}

define root view entity ZR_MATCH
  as select from zmatch

  {{ composition('1..*', 'ZI_PLAYER_HOME', '_PlayerHome') }}
  {{ composition('1..*', 'ZI_PLAYER_AWAY', '_PlayerAway') }}

  {{ association('1..1', 'ZI_TEAM', '_HomeTeam', 'HomeTeamID', 'TeamID') }}
  {{ association('1..1', 'ZI_TEAM', '_AwayTeam', 'AwayTeamID', 'TeamID') }}
{
  key match_id as MatchID,
  home_team_id as HomeTeamID,
  away_team_id as AwayTeamID,

  {{ expose_associations(['_PlayerHome', '_PlayerAway', '_HomeTeam', '_AwayTeam']) }}
}
```

---

### 4. `fields.j2` - Field Definitions

**Purpose**: Reusable patterns for defining fields with various annotation combinations.

**Macros**:

- `key_field(source_name, cds_name, label)` - Key field definition
- `text_field(source_name, cds_name, semantics, label)` - Text field with semantics
- `field_with_vh(...)` - Field with value help
- `field_with_text_and_vh(...)` - Field with text association and value help
- `searchable_field(...)` - Searchable field with fuzzy search
- `calculated_field(expression, cds_name, label)` - Calculated/derived field
- `attachment_field(...)` - Large object/attachment field
- `mime_type_field(source_name, cds_name)` - MIME type field
- `simple_field(source_name, cds_name, label)` - Simple field
- `field_with_semantics(...)` - Field with semantics annotation
- `vh_field(...)` - Value help view field with UI annotations
- `field_list(fields)` - Generate multiple fields from list

**Usage Example**:

```jinja2
{% from '_macros/fields.j2' import key_field, field_with_text_and_vh, searchable_field, attachment_field %}

define view entity ZI_PLAYER
  as select from zplayer
{
  {{ key_field('player_id', 'PlayerID', label='Player ID') }},

  {{ field_with_text_and_vh(
    source_name='team_id',
    cds_name='TeamID',
    text_field='TeamName',
    vh_entity='ZI_TEAM_STDVH',
    vh_element='TeamID',
    label='Team'
  ) }},

  {{ searchable_field('name', 'Name', fuzziness=0.8, label='Player Name') }},

  {{ attachment_field(
    source_name='picture_attachment',
    cds_name='PictureAttachment',
    mime_type_field='PictureMimetype',
    file_name_field='PictureFilename',
    acceptable_mimes=['image/jpeg', 'image/png'],
    is_image=true
  ) }}
}
```

---

## Best Practices

### 1. Import Only What You Need

```jinja2
{% from '_macros/abp_fields.j2' import abp_fields %}
{% from '_macros/associations.j2' import association, composition %}
```

### 2. Use Consistent Naming

- Table fields: `snake_case` (lowercase)
- CDS fields: `PascalCase`
- Associations: `_PascalCase` (with underscore prefix)

### 3. Follow zsport Patterns

All macros are based on patterns extracted from the zsport project, ensuring compliance with SAP RAP best practices.

### 4. Combine Macros for Complex Scenarios

```jinja2
{% from '_macros/fields.j2' import field_with_text_and_vh %}
{% from '_macros/associations.j2' import association %}
{% from '_macros/abp_fields.j2' import abp_fields %}

define view entity ZI_ENTITY
  as select from zentity
  {{ association('1..1', 'ZI_LOOKUP', '_Lookup', 'LookupID', 'LookupID') }}
{
  key entity_id as EntityID,

  {{ field_with_text_and_vh(
    source_name='lookup_id',
    cds_name='LookupID',
    text_field='LookupName',
    vh_entity='ZI_LOOKUP_STDVH',
    vh_element='LookupID'
  ) }},

  _Lookup.LookupName as LookupName,

  {{ abp_fields() }}
}
```

---

## Testing Macros

To test a macro, create a simple template and render it with sample data:

```python
from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader('templates'))
template = env.get_template('test_template.j2')

context = {
    'entity': {
        'name': 'PLAYER',
        'fields': [...]
    }
}

output = template.render(context)
print(output)
```

---

## References

- **zsport Pattern Analysis**: `zsport/패턴분석요약.md`
- **CDS Template Guide**: `zsport/cds_template.md`
- **Design Document**: `.kiro/specs/mcp-templates-enhancement/design.md`
- **Requirements**: `.kiro/specs/mcp-templates-enhancement/requirements.md`

---

**Created**: 2025-10-20  
**Based on**: zsport project pattern analysis  
**Maintained by**: MCP Templates Enhancement Team
