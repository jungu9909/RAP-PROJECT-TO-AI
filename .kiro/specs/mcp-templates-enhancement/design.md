# Design Document

## Overview

MCP 서버의 기존 templates를 검토하고 개선하기 위한 설계 문서입니다. zsport 프로젝트, eAccounting 가이드, SAP 공식 RAP 워크샵에서 분석된 실제 SAP RAP 패턴을 기반으로, 현재 템플릿에서 부족한 부분을 찾아 개선합니다.

**설계 목적**: 신규 템플릿 생성이 아닌, 기존 템플릿의 빠른 검토 및 부족한 부분 보완

이 설계는 다음 원칙을 따릅니다:

- **빠른 검토**: 기존 템플릿의 신속한 분석 및 개선
- **표준 준수**: SAP RAP 및 실제 프로젝트 패턴 준수
- **최소 변경**: 필요한 부분만 수정하여 영향 최소화
- **재사용성**: 템플릿 매크로 및 상속 지원
- **수동 검증**: 자동화된 테스트 작성 불필요, 육안 검증

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    MCP Server                                │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              Template System                          │  │
│  │  ┌─────────────────┐  ┌──────────────────┐          │  │
│  │  │ Template Manager│  │ Template Validator│          │  │
│  │  └────────┬────────┘  └────────┬─────────┘          │  │
│  │           │                     │                     │  │
│  │  ┌────────▼─────────────────────▼─────────┐          │  │
│  │  │         Template Repository            │          │  │
│  │  │  ┌──────────┐  ┌──────────┐           │          │  │
│  │  │  │  Base    │  │  Custom  │           │          │  │
│  │  │  │Templates │  │Templates │           │          │  │
│  │  │  └──────────┘  └──────────┘           │          │  │
│  │  └────────────────────────────────────────┘          │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Component Diagram

```mermaid
graph TB
    subgraph "MCP Server"
        TM[Template Manager]
        TV[Template Validator]
        TR[Template Repository]
        TG[Template Generator Tools]
    end

    subgraph "Templates"
        BT[Base Templates<br/>12 templates]
        CT[Custom Templates<br/>User-defined]
        PM[Pattern Macros<br/>Reusable snippets]
    end

    subgraph "Data Sources"
        ZP[zsport Patterns]
        TS[Table Schema]
        CD[CDS Definitions]
    end

    TG --> TM
    TM --> TR
    TM --> TV
    TR --> BT
    TR --> CT
    TR --> PM
    TV --> BT
    ZP -.Pattern Reference.-> BT
    TS -.Schema Info.-> TG
    CD -.CDS Info.-> TG
```

## Components and Interfaces

### 1. Template Manager (Enhanced)

**Purpose**: 템플릿 로딩, 렌더링, 의존성 관리를 담당하는 핵심 컴포넌트

**Location**: `src/tools/template_manager.py`

**Key Responsibilities**:

- 템플릿 로딩 및 캐싱
- Jinja2 환경 설정 및 관리
- 템플릿 렌더링 및 데이터 바인딩
- 의존성 순서 관리
- 커스텀 템플릿 오버라이드 처리

**Interface**:

```python
class TemplateManager:
    def __init__(self, base_template_dir: str, custom_template_dir: Optional[str] = None):
        """Initialize template manager with base and optional custom directories"""

    def list_templates(self) -> List[TemplateInfo]:
        """List all available templates with metadata"""

    def validate_template(self, template_name: str) -> ValidationResult:
        """Validate template syntax and required variables"""

    def render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Render template with provided context data"""

    def render_with_dependencies(self, templates: List[str], context: Dict[str, Any]) -> Dict[str, str]:
        """Render multiple templates in dependency order"""

    def get_template_schema(self, template_name: str) -> Dict[str, Any]:
        """Get JSON schema for template's required context"""
```

**Enhanced Features**:

- Template inheritance support via Jinja2 `{% extends %}`
- Macro library for common patterns
- Context validation before rendering
- Dependency graph resolution
- Custom filter registration

### 2. Template Validator

**Purpose**: 템플릿 구문 및 생성된 코드의 유효성 검증

**Location**: `src/tools/template_validator.py`

**Key Responsibilities**:

- Jinja2 구문 검증
- 필수 변수 존재 확인
- 생성된 코드의 기본 구문 검증
- SAP RAP 네이밍 컨벤션 검증

**Interface**:

```python
class TemplateValidator:
    def validate_syntax(self, template_path: str) -> ValidationResult:
        """Validate Jinja2 template syntax"""

    def validate_context(self, template_name: str, context: Dict[str, Any]) -> ValidationResult:
        """Validate that context contains all required variables"""

    def validate_output(self, output: str, artifact_type: str) -> ValidationResult:
        """Validate generated code syntax and conventions"""

    def get_required_variables(self, template_path: str) -> List[str]:
        """Extract required variables from template"""
```

### 3. Template Repository

**Purpose**: 템플릿 파일 관리 및 접근 제공

**Location**: `templates/` (base), custom location (user-defined)

**Structure**:

```
templates/
├── README.md                           # Template documentation
├── _macros/                            # Reusable macros
│   ├── annotations.j2                  # Common annotations
│   ├── associations.j2                 # Association patterns
│   ├── fields.j2                       # Field definitions
│   └── abp_fields.j2                   # Standard ABP fields
├── cds/                                # CDS View templates
│   ├── interface_view.cds.j2           # Enhanced
│   ├── root_view.cds.j2                # NEW
│   ├── consumption_view.cds.j2         # Enhanced
│   └── value_help_view.cds.j2          # NEW
├── tables/                             # Table templates
│   ├── table_definition.tabl.j2        # NEW
│   ├── draft_table.tabl.j2             # NEW
│   └── text_table.tabl.j2              # NEW
├── behavior/                           # Behavior templates
│   ├── behavior_definition.bdef.j2     # Enhanced
│   ├── projection_behavior.bdef.j2     # NEW
│   └── behavior_implementation.abap.j2 # Enhanced
└── service/                            # Service templates
    ├── service_definition.srvd.j2      # Enhanced
    └── service_binding.srvb.j2         # Enhanced
```

### 4. Template Generator Tools (MCP Tools)

**Purpose**: MCP 서버를 통해 템플릿 기반 코드 생성 기능 제공

**Location**: `src/tools/` (existing generator tools)

**Integration Points**:

- `generate_table_design` → `table_definition.tabl.j2`
- `generate_cds_views` → `interface_view.cds.j2`, `consumption_view.cds.j2`, `root_view.cds.j2`
- `generate_behavior_definition` → `behavior_definition.bdef.j2`
- `generate_behavior_implementation` → `behavior_implementation.abap.j2`
- `generate_service_definition` → `service_definition.srvd.j2`
- `generate_service_binding` → `service_binding.srvb.j2`

## Data Models

### Template Metadata Schema

```python
@dataclass
class TemplateInfo:
    name: str                           # Template filename
    category: str                       # cds, table, behavior, service
    description: str                    # Human-readable description
    artifact_type: str                  # interface_view, root_view, etc.
    required_variables: List[str]       # Required context variables
    optional_variables: List[str]       # Optional context variables
    dependencies: List[str]             # Other templates this depends on
    output_extension: str               # .cds, .bdef, .abap, etc.
    zsport_pattern: str                 # Reference to zsport pattern doc
```

### Context Data Schema

#### Interface View Context

```python
{
    "entity": {
        "view_name": "ZI_ENTITY",           # CDS view name
        "description": "Entity Interface",   # Description
        "table_name": "zentity",            # Source table
        "semantic_key": ["EntityID"],       # Semantic key fields
        "vdm_type": "COMPOSITE",            # VDM view type
        "usage_type": {                     # Object model usage
            "service_quality": "X",
            "size_category": "S",
            "data_class": "MIXED"
        },
        "fields": [                         # Field definitions
            {
                "source_name": "entity_id",
                "cds_name": "EntityID",
                "is_key": true,
                "data_type": "CHAR",
                "length": 10,
                "description": "Entity ID",
                "semantics": None,          # user.createdBy, systemDateTime.createdAt, etc.
                "text_element": None,       # Field name for text association
                "value_help": {             # Value help definition
                    "entity": "ZI_ENTITY_STDVH",
                    "element": "EntityID",
                    "use_for_validation": true
                },
                "search": {                 # Search configuration
                    "default_element": true,
                    "fuzziness_threshold": 0.8
                },
                "ui": {                     # UI configuration
                    "text_arrangement": "TEXT_ONLY",
                    "hidden": false
                }
            }
        ],
        "associations": [                   # Association definitions
            {
                "alias": "_Lookup",
                "target_entity": "ZI_LOOKUP",
                "cardinality": "1..1",
                "source_field": "LookupID",
                "target_field": "LookupID"
            }
        ]
    }
}
```

#### Root View Context

```python
{
    "entity": {
        "view_name": "ZR_ENTITY",
        "description": "Entity Root View",
        "table_name": "zentity",
        "vdm_type": "TRANSACTIONAL",
        "fields": [...],                    # Same as interface view
        "compositions": [                   # Child entities
            {
                "alias": "_Child",
                "target_entity": "ZI_CHILD",
                "cardinality": "1..*"
            }
        ],
        "associations": [...]               # Lookup associations
    }
}
```

#### Behavior Definition Context

```python
{
    "behavior": {
        "entity_name": "ZR_ENTITY",
        "alias": "_Entity",
        "scenario": "managed",              # managed or unmanaged
        "implementation_class": "ZBP_R_ENTITY",
        "with_draft": true,
        "persistent_table": "zentity",
        "draft_table": "ZENTITY_D",
        "etag_master": "LocalLastChangedAt",
        "lock_master": "total etag LastChangedAt",
        "authorization_master": "instance",
        "early_numbering": true,
        "create_enabled": true,
        "update_enabled": true,
        "delete_enabled": true,
        "mandatory_fields": ["Field1", "Field2"],
        "readonly_fields": ["EntityID", "CreatedBy", "CreatedAt"],
        "readonly_update_fields": ["EntityID"],
        "field_mappings": [
            {"cds_field": "EntityID", "db_field": "entity_id"}
        ],
        "validations": [
            {
                "name": "validateEntityData",
                "fields": ["Field1", "Field2"],
                "create": true,
                "update": true
            }
        ],
        "determinations": [
            {
                "name": "setInitialValues",
                "trigger": "modify",
                "create": true,
                "update": false
            }
        ],
        "actions": [
            {
                "name": "CustomAction",
                "features": "instance",
                "parameter": "Z_S_ACTION_PARAM",
                "result": "$self"
            }
        ],
        "draft_actions": true,
        "associations": [
            {"alias": "_Child", "create": true}
        ],
        "child_behaviors": [...]            # Child behavior definitions
    }
}
```

## Error Handling

### Template Validation Errors

```python
class TemplateValidationError(Exception):
    """Raised when template validation fails"""
    def __init__(self, template_name: str, errors: List[str]):
        self.template_name = template_name
        self.errors = errors

class ContextValidationError(Exception):
    """Raised when context data is invalid"""
    def __init__(self, template_name: str, missing_vars: List[str]):
        self.template_name = template_name
        self.missing_vars = missing_vars
```

### Error Handling Strategy

1. **Template Loading Errors**

   - Log error with template path
   - Return clear error message to user
   - Suggest checking template syntax

2. **Context Validation Errors**

   - List all missing required variables
   - Provide example context structure
   - Reference template documentation

3. **Rendering Errors**

   - Capture Jinja2 exceptions
   - Show line number and context
   - Suggest fixes based on error type

4. **Output Validation Errors**
   - Show syntax errors in generated code
   - Highlight problematic sections
   - Suggest template improvements

## Testing Strategy

### Unit Tests

**Template Syntax Tests** (`tests/test_template_syntax.py`)

- Validate all templates have correct Jinja2 syntax
- Check for undefined variables
- Verify macro definitions

**Template Manager Tests** (`tests/test_template_manager.py`)

- Test template loading from multiple directories
- Test custom template override
- Test dependency resolution
- Test context validation

**Template Validator Tests** (`tests/test_template_validator.py`)

- Test required variable extraction
- Test context validation
- Test output validation for each artifact type

### Integration Tests

**Template Rendering Tests** (`tests/test_template_rendering.py`)

- Test each template with sample data
- Compare output with zsport examples
- Verify all annotations are present
- Check field naming conventions

**End-to-End Tests** (`tests/test_template_e2e.py`)

- Generate complete RAP application
- Validate all artifacts together
- Check cross-references between artifacts
- Verify dependency order

### Test Data

**Sample Contexts** (`tests/fixtures/template_contexts/`)

- `interface_view_context.json` - Sample interface view data
- `root_view_context.json` - Sample root view data
- `behavior_context.json` - Sample behavior definition data
- `full_entity_context.json` - Complete entity with all artifacts

**Expected Outputs** (`tests/fixtures/expected_outputs/`)

- `ZI_SAMPLE.cds` - Expected interface view output
- `ZR_SAMPLE.cds` - Expected root view output
- `ZR_SAMPLE.bdef` - Expected behavior definition output
- etc.

## Template Design Details

### 1. Root View Template (`root_view.cds.j2`)

**Purpose**: Generate ZR\_\* transactional root views

**Key Features**:

- `@VDM.viewType: #TRANSACTIONAL` annotation
- `define root view entity` syntax
- Composition support for child entities
- Association support for lookup entities
- Standard ABP field semantics

**Template Structure**:

```jinja2
{# Header annotations #}
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '{{ entity.description }}'
@VDM.viewType: #TRANSACTIONAL

{# View definition #}
define root view entity {{ entity.view_name }}
  as select from {{ entity.table_name }}
{% if entity.compositions or entity.associations %}

  {# Compositions (child entities) #}
{% for comp in entity.compositions %}
  composition [{{ comp.cardinality }}] of {{ comp.target_entity }} as {{ comp.alias }}
{% endfor %}

  {# Associations (lookup entities) #}
{% for assoc in entity.associations %}
  association [{{ assoc.cardinality }}] to {{ assoc.target_entity }} as {{ assoc.alias }}
    on $projection.{{ assoc.source_field }} = {{ assoc.alias }}.{{ assoc.target_field }}
{% endfor %}
{% endif %}
{
  {# Key fields #}
{% for field in entity.fields if field.is_key %}
  key {{ field.source_name }} as {{ field.cds_name }},
{% endfor %}

  {# Business fields #}
{% for field in entity.fields if not field.is_key and not field.is_abp %}
  {{ field.source_name }} as {{ field.cds_name }},
{% endfor %}

  {# ABP standard fields with semantics #}
{% include '_macros/abp_fields.j2' %}

  {# Associations #}
{% if entity.compositions or entity.associations %}

  /* Associations */
{% for comp in entity.compositions %}
  {{ comp.alias }},
{% endfor %}
{% for assoc in entity.associations %}
  {{ assoc.alias }}{% if not loop.last %},{% endif %}
{% endfor %}
{% endif %}
}
```

### 2. Value Help View Template (`value_help_view.cds.j2`)

**Purpose**: Generate ZI\_\*\_STDVH value help views

**Key Features**:

- `@VDM.viewType: #CONSUMPTION` annotation
- `@Search` annotations for searchable fields
- `@UI.lineItem` for column display
- `@UI.selectionField` for filter fields
- `@ObjectModel.text.element` for text associations

**Template Structure**:

```jinja2
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '{{ entity.description }}'
@VDM.viewType: #CONSUMPTION

define view entity {{ entity.view_name }}
  as select from {{ entity.source_view }}
{
  {# Key field with text element #}
  @Search.defaultSearchElement: true
  @ObjectModel.text.element: ['{{ entity.text_field }}']
  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  key {{ entity.key_field }},

  {# Text field #}
  @Search.fuzzinessThreshold: 0.8
  @Semantics.text: true
  @UI.lineItem: [{ position: 20, importance: #HIGH }]
  @UI.selectionField: [{ position: 10 }]
  {{ entity.text_field }},

  {# Additional display fields #}
{% for field in entity.display_fields %}
  @UI.lineItem: [{ position: {{ 30 + loop.index0 * 10 }}, importance: #{{ field.importance }} }]
{% if field.is_filter %}
  @UI.selectionField: [{ position: {{ 20 + loop.index0 * 10 }} }]
{% endif %}
{% if field.value_help %}
  @Consumption.valueHelpDefinition: [{
    entity: { name: '{{ field.value_help.entity }}', element: '{{ field.value_help.element }}' }
  }]
{% endif %}
  {{ field.name }}{% if not loop.last %},{% endif %}
{% endfor %}
}
{% if entity.where_clause %}
where
  {{ entity.where_clause }}
{% endif %}
```

### 3. Projection Behavior Template (`projection_behavior.bdef.j2`)

**Purpose**: Generate ZC\_\* projection behavior definitions

**Key Features**:

- `projection` keyword
- `use draft` for draft support
- `use etag` for optimistic locking
- `use` keyword for operations and associations
- `with draft` for associations

**Template Structure**:

```jinja2
projection;
{% if behavior.with_draft %}
use draft;
{% endif %}

define behavior for {{ behavior.entity_name }} alias {{ behavior.alias }}
use etag
{
  {# CRUD operations #}
{% if behavior.create_enabled %}
  use create;
{% endif %}
{% if behavior.update_enabled %}
  use update;
{% endif %}
{% if behavior.delete_enabled %}
  use delete;
{% endif %}

  {# Actions #}
{% for action in behavior.actions %}
  use action {{ action.name }};
{% endfor %}

  {# Associations #}
{% if behavior.associations %}
{% for assoc in behavior.associations %}
  use association {{ assoc.alias }}{% if assoc.create %} { create;{% if behavior.with_draft %} with draft;{% endif %} }{% else %}{% if behavior.with_draft %} { with draft; }{% endif %}{% endif %};
{% endfor %}
{% endif %}
}

{# Child behaviors #}
{% for child in behavior.child_behaviors %}

define behavior for {{ child.entity_name }} alias {{ child.alias }}
use etag
{
{% if child.update_enabled %}
  use update;
{% endif %}
{% if child.delete_enabled %}
  use delete;
{% endif %}

  use association {{ child.parent_association }}{% if behavior.with_draft %} { with draft; }{% endif %};
}
{% endfor %}
```

### 4. Macro Library (`_macros/`)

**Purpose**: Reusable template snippets for common patterns

#### ABP Fields Macro (`_macros/abp_fields.j2`)

```jinja2
{# Standard ABP audit fields with semantics #}
@Semantics.user.createdBy: true
created_by as CreatedBy,

@Semantics.systemDateTime.createdAt: true
created_at as CreatedAt,

@Semantics.user.localInstanceLastChangedBy: true
local_last_changed_by as LocalLastChangedBy,

@Semantics.systemDateTime.localInstanceLastChangedAt: true
local_last_changed_at as LocalLastChangedAt,

@Semantics.systemDateTime.lastChangedAt: true
last_changed_at as LastChangedAt
```

#### Annotations Macro (`_macros/annotations.j2`)

```jinja2
{% macro text_association(field_name, text_field) %}
@ObjectModel.text.element: ['{{ text_field }}']
{{ field_name }}
{% endmacro %}

{% macro value_help(entity, element, use_validation=true) %}
@Consumption.valueHelpDefinition: [{
  entity: { name: '{{ entity }}', element: '{{ element }}' },
  useForValidation: {{ 'true' if use_validation else 'false' }}
}]
{% endmacro %}

{% macro search_field(fuzziness=0.8) %}
@Search.defaultSearchElement: true
@Search.fuzzinessThreshold: {{ fuzziness }}
{% endmacro %}

{% macro ui_text_arrangement(arrangement='TEXT_ONLY') %}
@UI.textArrangement: #{{ arrangement }}
{% endmacro %}
```

#### Association Macro (`_macros/associations.j2`)

```jinja2
{% macro association(cardinality, target, alias, source_field, target_field) %}
association [{{ cardinality }}] to {{ target }} as {{ alias }}
  on $projection.{{ source_field }} = {{ alias }}.{{ target_field }}
{% endmacro %}

{% macro composition(cardinality, target, alias) %}
composition [{{ cardinality }}] of {{ target }} as {{ alias }}
{% endmacro %}
```

## Template Enhancement Details

### Enhanced Interface View Template

**Additions to existing `interface_view.cds.j2`**:

1. **VDM and Object Model Annotations**:

```jinja2
@VDM.viewType: #COMPOSITE
@ObjectModel.usageType: {
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
@ObjectModel.semanticKey: [{% for key in entity.semantic_key %}'{{ key }}'{% if not loop.last %}, {% endif %}{% endfor %}]
```

2. **Field-level Enhancements**:

```jinja2
{% for field in entity.fields %}
  {% if field.is_key %}key {% endif %}
  {# Text association #}
  {% if field.text_element %}
  @ObjectModel.text.element: ['{{ field.text_element }}']
  {% endif %}
  {# Value help #}
  {% if field.value_help %}
  @Consumption.valueHelpDefinition: [{
    entity: { name: '{{ field.value_help.entity }}', element: '{{ field.value_help.element }}' },
    useForValidation: {{ 'true' if field.value_help.use_for_validation else 'false' }}
  }]
  {% endif %}
  {# Search #}
  {% if field.search %}
  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: {{ field.search.fuzziness_threshold }}
  {% endif %}
  {# Semantics #}
  {% if field.semantics %}
  @Semantics.{{ field.semantics }}: true
  {% endif %}
  {{ field.source_name }} as {{ field.cds_name }}{% if not loop.last %},{% endif %}
{% endfor %}
```

### Enhanced Consumption View Template

**Additions to existing `consumption_view.cds.j2`**:

1. **Provider Contract**:

```jinja2
define root view entity {{ entity.view_name }}
  provider contract transactional_query
  as projection on {{ entity.interface_view }}
```

2. **Large Object Support**:

```jinja2
{% if field.large_object %}
@Semantics.largeObject: {
  mimeType: '{{ field.large_object.mime_type_field }}',
  fileName: '{{ field.large_object.file_name_field }}',
  acceptableMimeTypes: [{% for mime in field.large_object.acceptable_mimes %}'{{ mime }}'{% if not loop.last %}, {% endif %}{% endfor %}],
  contentDispositionPreference: #ATTACHMENT
}
{% endif %}
```

3. **Association Redirection**:

```jinja2
{% for assoc in entity.associations %}
  {% if assoc.is_composition %}
  {{ assoc.alias }} : redirected to composition child {{ assoc.target_projection }}{% if not loop.last %},{% endif %}
  {% else %}
  {{ assoc.alias }}{% if not loop.last %},{% endif %}
  {% endif %}
{% endfor %}
```

### Enhanced Behavior Definition Template

**Additions to existing `behavior_definition.bdef.j2`**:

1. **Early Numbering**:

```jinja2
{% if behavior.early_numbering %}
early numbering
{% endif %}
```

2. **Draft Support**:

```jinja2
{% if behavior.with_draft %}
with draft;

define behavior for {{ behavior.entity_name }} alias {{ behavior.alias }}
persistent table {{ behavior.persistent_table }}
draft table {{ behavior.draft_table }}
etag master {{ behavior.etag_master }}
lock master total etag {{ behavior.lock_master_field }}
{% endif %}
```

3. **Conditional Field Controls**:

```jinja2
{% if behavior.mandatory_create_fields %}
field ( mandatory : create )
{% for field in behavior.mandatory_create_fields %}
  {{ field }}{% if not loop.last %},{% endif %}
{% endfor %};
{% endif %}

{% if behavior.readonly_update_fields %}
field ( readonly : update )
{% for field in behavior.readonly_update_fields %}
  {{ field }}{% if not loop.last %},{% endif %}
{% endfor %};
{% endif %}
```

4. **Draft Actions**:

```jinja2
{% if behavior.with_draft %}
draft action Edit;
draft action Activate optimized;
draft action Discard;
draft action Resume;
draft determine action Prepare{% if behavior.prepare_validations %} {
{% for validation in behavior.prepare_validations %}
  validation {{ validation }};
{% endfor %}
}{% endif %};
{% endif %}
```

5. **Child Behavior Support**:

```jinja2
{% for child in behavior.child_behaviors %}

define behavior for {{ child.entity_name }} alias {{ child.alias }}
implementation in class {{ child.implementation_class }} unique
persistent table {{ child.persistent_table }}
{% if behavior.with_draft %}
draft table {{ child.draft_table }}
{% endif %}
etag master {{ child.etag_master }}
lock dependent by {{ child.parent_alias }}
authorization dependent by {{ child.parent_alias }}
{
  field ( mandatory ) {{ child.mandatory_fields|join(', ') }};
  field ( readonly ) {{ child.readonly_fields|join(', ') }};

  update;
  delete;

  mapping for {{ child.persistent_table }} {
{% for map in child.field_mappings %}
    {{ map.cds_field }} = {{ map.db_field }};
{% endfor %}
  }

  association {{ child.parent_association }} { };
}
{% endfor %}
```

### Enhanced Behavior Implementation Template

**Additions to existing `behavior_implementation.abap.j2`**:

1. **Early Numbering Implementation**:

```jinja2
{% if class.early_numbering %}
CLASS lhc_{{ class.alias|lower }} DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS earlynumbering_create FOR NUMBERING
      IMPORTING entities FOR CREATE {{ class.alias }}.
{% if class.child_numbering %}
{% for child in class.child_numbering %}
    METHODS earlynumbering_cba_{{ child.alias|lower }} FOR NUMBERING
      IMPORTING entities FOR CREATE {{ class.alias }}\_{{ child.alias }}.
{% endfor %}
{% endif %}
ENDCLASS.

CLASS lhc_{{ class.alias|lower }} IMPLEMENTATION.
  METHOD earlynumbering_create.
    " Generate {{ class.key_field }} for new entities

    " Read maximum existing ID
    SELECT MAX( {{ class.key_field_db }} ) FROM {{ class.table_name }}
      INTO @DATA(lv_max_id).

    " Generate IDs for new entities
    LOOP AT entities INTO DATA(ls_entity).
      lv_max_id = lv_max_id + 1.

      APPEND VALUE #(
        %cid = ls_entity-%cid
        {{ class.key_field }} = |{ lv_max_id ALPHA = IN }|
      ) TO mapped-{{ class.alias|lower }}.
    ENDLOOP.
  ENDMETHOD.
{% if class.child_numbering %}
{% for child in class.child_numbering %}

  METHOD earlynumbering_cba_{{ child.alias|lower }}.
    " Generate {{ child.key_field }} for new child entities

    LOOP AT entities INTO DATA(ls_entity).
      LOOP AT ls_entity-%target INTO DATA(ls_child).
        " TODO: Implement child ID generation logic
        APPEND VALUE #(
          %cid = ls_child-%cid
          {{ child.key_field }} = |{ sy-tabix ALPHA = IN }|
        ) TO mapped-{{ child.alias|lower }}.
      ENDLOOP.
    ENDLOOP.
  ENDMETHOD.
{% endfor %}
{% endif %}
ENDCLASS.
{% endif %}
```

2. **Enhanced Validation with Field-level Errors**:

```jinja2
METHOD {{ validation.method_name }}.
  " Validation: {{ validation.description }}

  READ ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
    ENTITY {{ class.alias }}
      FIELDS ( {{ validation.fields }} ) WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  LOOP AT lt_entities INTO DATA(ls_entity).
{% for field in validation.field_checks %}
    " Validate {{ field.name }}
    IF {{ field.condition }}.
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %msg = NEW {{ class.message_class }}(
          severity = if_abap_behv_message=>severity-error
          textid   = {{ class.message_class }}=>{{ field.message_id }}
          {{ field.message_params }}
        )
        %element-{{ field.name }} = if_abap_behv=>mk-on
      ) TO reported-{{ class.alias|lower }}.

      APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-{{ class.alias|lower }}.
    ENDIF.
{% endfor %}
  ENDLOOP.
ENDMETHOD.
```

## Implementation Phases

### Phase 1: 기존 템플릿 빠른 검토

1. 현재 templates 디렉토리 구조 확인
2. 각 템플릿 파일 열어서 누락된 패턴 확인
3. 필요한 매크로 파일 확인 (\_macros/)
4. 문서화 상태 확인 (README.md, 인라인 주석)

### Phase 2: 누락 패턴 보완 (최소 변경)

1. 기존 템플릿에 누락된 어노테이션 추가
2. 필요한 경우에만 새 템플릿 생성 (최소한으로)
3. 매크로 파일 추가/수정
4. 템플릿 인라인 문서 개선

### Phase 3: 수동 검증

1. 각 템플릿 렌더링 테스트 (간단한 스크립트)
2. zsport/eAccounting/SAP 공식 예제와 육안 비교
3. Jinja2 구문 오류 확인
4. 필수 변수 존재 여부 확인

### Phase 4: 문서 업데이트

1. templates/README.md 업데이트
2. 템플릿 인라인 주석 개선
3. 사용 예제 추가 (간단한 JSON context)
4. 패턴 매핑 문서 작성

**참고**: 자동화된 테스트 작성, Template Manager 대규모 개선, 복잡한 검증 로직은 제외mplate override support 3. Implement dependency resolution 4. Add context validation 5. Create template schema extraction

### Phase 5: Validation and Testing

1. Create TemplateValidator class
2. Implement syntax validation
3. Implement context validation
4. Implement output validation
5. Create comprehensive test suite

### Phase 6: Documentation and Examples

1. Write template README.md
2. Create example contexts for each template
3. Document zsport pattern mappings
4. Create usage examples
5. Add inline template documentation

## Migration Strategy

### Backward Compatibility

- Existing templates remain functional
- New features are opt-in via context variables
- Deprecation warnings for old patterns
- Migration guide for existing code

### Gradual Adoption

1. Phase 1: New templates available alongside old ones
2. Phase 2: Enhanced templates with backward compatibility
3. Phase 3: Deprecate old patterns (with warnings)
4. Phase 4: Remove deprecated patterns (major version)

---

**문서 작성일**: 2025-10-20
**작성자**: Kiro AI Assistant
**기반 분석**: zsport 프로젝트 패턴 분석

## eAccounting 프로젝트 패턴 통합

### eAccounting 모듈 구조

```
eAccounting Modules:
├── COMM (공통)      - 공통 코드, 기본 마스터
├── AUTH (권한관리)  - 사용자 권한 관리
├── CARD (법인카드)  - 법인카드 관리
├── BUDG (예산)      - 예산 계획 및 관리
├── APPR (전자결재)  - 결재 프로세스
├── GL (전표관리)    - 회계 전표
└── ORG (조직)       - 조직 구조
```

### eAccounting 네이밍 컨벤션

**CDS View 네이밍**:

```
Interface View:    ZI_EA_[MODULE]_[ENTITY]
Root View:         ZR_EA_[MODULE]_[ENTITY]
Consumption View:  ZC_EA_[MODULE]_[ENTITY]
Value Help:        ZI_EA_[ENTITY]_STDVH 또는 ZI_EA_[ENTITY]_VH
```

**예시**:

- `ZI_EA_COMM_DEPT` - 공통 부서 Interface View
- `ZR_EA_BUDG_PLAN` - 예산 계획 Root View
- `ZC_EA_CARD_TXN` - 법인카드 거래 Consumption View
- `ZI_EA_DEPT_STDVH` - 부서 Value Help

### eAccounting UI Annotation 패턴

#### List Report Annotations

```jinja2
{# Filter 정의 #}
{% if field.filter_default %}
@Consumption.filter.defaultValue: '{{ field.filter_default }}'
{% endif %}
{% if field.filter_hidden %}
@Consumption.filter.hidden: true
{% endif %}

{# Selection Field #}
{% if field.is_selection_field %}
@UI.selectionField: [{ position: {{ field.selection_position }} }]
{% endif %}

{# Line Item #}
{% if field.is_line_item %}
@UI.lineItem: [{
    position: {{ field.line_item_position }},
    importance: #{{ field.importance }}
{% if field.action %}
    , type: #FOR_ACTION,
    label: '{{ field.action_label }}',
    dataAction: '{{ field.action_name }}'
{% endif %}
}]
{% endif %}
```

#### Object Page Annotations

```jinja2
{# Header Info #}
@UI.headerInfo: {
    typeName: '{{ entity.type_name }}',
    typeNamePlural: '{{ entity.type_name_plural }}',
    typeImageUrl: '{{ entity.type_image_url }}',
    title: {
        value: '{{ entity.title_field }}',
        type: #STANDARD
    },
    description: {
        label: '{{ entity.description_label }}',
        type: #STANDARD,
        value: '{{ entity.description_field }}'
    }
}

{# Facet 정의 #}
@UI.facet: [
{% for facet in entity.facets %}
{
    purpose: #{{ facet.purpose }},
    type: #{{ facet.type }},
    label: '{{ facet.label }}',
{% if facet.id %}
    id: '{{ facet.id }}',
{% endif %}
{% if facet.parent_id %}
    parentId: '{{ facet.parent_id }}',
{% endif %}
{% if facet.target_qualifier %}
    targetQualifier: '{{ facet.target_qualifier }}'
{% endif %}
}{% if not loop.last %},{% endif %}
{% endfor %}
]

{# Field Group #}
{% for field in entity.fields if field.field_group %}
@UI.fieldGroup: [{
    qualifier: '{{ field.field_group }}',
    position: {{ field.field_group_position }},
    label: '{{ field.label }}'
}]
{% endfor %}
```

### eAccounting Value Help 패턴

#### 텍스트 테이블 연결 패턴

```jinja2
{# Value Help with Text Table #}
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '{{ entity.description }} Value Help'
@VDM.viewType:#CONSUMPTION
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MASTER
}
@ObjectModel.resultSet.sizeCategory: #XS
@Search.searchable: true
define view entity {{ entity.view_name }}
  as select from {{ entity.source_view }}
{% if entity.text_table %}
  association [0..*] to {{ entity.text_table_view }} as _Text
    on $projection.{{ entity.key_field }} = _Text.{{ entity.key_field }}
{% endif %}
{
      @UI.textArrangement: #TEXT_ONLY
      @UI.lineItem: [{importance: #HIGH}]
      @ObjectModel.text.association: '_Text'
  key {{ entity.key_field }},
{% if entity.text_table %}
      _Text.{{ entity.text_field }} as {{ entity.text_field_alias }},
      _Text
{% else %}
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Semantics.text: true
      @UI.lineItem: [{ position: 20, importance: #HIGH }]
      {{ entity.text_field }}
{% endif %}
}
```

### eAccounting Behavior 패턴

#### 승인 워크플로우 패턴

```jinja2
{# Approval Workflow Actions #}
{% if behavior.approval_workflow %}
  // Approval Actions
  action ( features: instance ) submit result [1] $self;
  action ( features: instance ) approve result [1] $self;
  action ( features: instance ) reject parameter Z_S_REJECT_REASON result [1] $self;

  // Status Management
  action ( features: instance ) activate result [1] $self;
  action ( features: instance ) deactivate result [1] $self;
{% endif %}
```

#### Validation Method 패턴

```jinja2
{# Validation Methods #}
{% for validation in behavior.validations %}
  validation validate{{ validation.field_name }} on save {
    field {{ validation.field }};
    create;
    update;
  }
{% endfor %}
```

#### Determination Method 패턴

```jinja2
{# Determination Methods #}
{% for determination in behavior.determinations %}
  determination {{ determination.name }} on {% if determination.trigger == 'modify' %}modify{% else %}save{% endif %} {
{% if determination.fields %}
    field {{ determination.fields|join(', ') }};
{% endif %}
{% if determination.create %}
    create;
{% endif %}
{% if determination.update %}
    update;
{% endif %}
  }
{% endfor %}
```

### eAccounting Behavior Implementation 패턴

#### Validation Method Implementation

```jinja2
METHOD validate{{ validation.field_name }}.
  " {{ validation.description }}

  READ ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
    ENTITY {{ class.alias }}
      FIELDS ( {{ validation.fields }} ) WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  LOOP AT lt_entities INTO DATA(ls_entity).
    " {{ validation.logic_description }}
    IF {{ validation.condition }}.
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %msg = NEW {{ class.message_class }}(
          severity = if_abap_behv_message=>severity-error
          textid   = {{ class.message_class }}=>{{ validation.message_id }}
          {{ validation.message_params }}
        )
        %element-{{ validation.field }} = if_abap_behv=>mk-on
      ) TO reported-{{ class.alias|lower }}.

      APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-{{ class.alias|lower }}.
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

#### Action Method Implementation

```jinja2
METHOD {{ action.name }}.
  " {{ action.description }}

  " Read entities
  READ ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
    ENTITY {{ class.alias }}
      ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Process action
  LOOP AT lt_entities INTO DATA(ls_entity).
    " {{ action.logic_description }}

    " Update status
    MODIFY ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
      ENTITY {{ class.alias }}
        UPDATE FIELDS ( {{ action.update_fields }} )
        WITH VALUE #( (
          %tky = ls_entity-%tky
          {{ action.field_updates }}
        ) ).

    " Set success message
    APPEND VALUE #(
      %tky = ls_entity-%tky
      %msg = NEW {{ class.message_class }}(
        severity = if_abap_behv_message=>severity-success
        textid   = {{ class.message_class }}=>{{ action.success_message_id }}
      )
    ) TO reported-{{ class.alias|lower }}.
  ENDLOOP.

  " Return result
  READ ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
    ENTITY {{ class.alias }}
      ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT result.
ENDMETHOD.
```

### eAccounting 템플릿 매핑

| eAccounting 가이드                | MCP 템플릿                                                       | 설명                 |
| --------------------------------- | ---------------------------------------------------------------- | -------------------- |
| RAP*CDS_View*생성*표준*가이드.md  | interface_view.cds.j2, root_view.cds.j2, consumption_view.cds.j2 | CDS View 표준 구조   |
| RAP_CDS_View_Quick_Reference.md   | \_macros/annotations.j2                                          | 빠른 참조 어노테이션 |
| RAP*CDS_View*자동생성\_템플릿.md  | 모든 CDS 템플릿                                                  | 자동 생성 로직       |
| RAP*Behavior_AI*명령어\_가이드.md | behavior_definition.bdef.j2, behavior_implementation.abap.j2     | Behavior 패턴        |

---

**참고**: eAccounting 프로젝트의 실제 구현 예시는 `eAccountingDevGuide/eAccounting_project/02_Prompt/02_01_Guide/Generated_Examples/` 폴더에서 확인할 수 있습니다.

## SAP 공식 RAP 워크샵 패턴 통합

### SAP RAP100 패턴

#### Abstract Entity 패턴

```jinja2
{# Abstract Entity for Action Parameters/Results #}
@EndUserText.label: '{{ entity.description }}'
define abstract entity {{ entity.name }}
{
{% for field in entity.fields %}
  {{ field.name }} : {{ field.type }};
{% endfor %}
}
```

**사용 예시**:

- Action 파라미터 정의
- Action 결과 타입 정의
- 재사용 가능한 구조체 정의

#### Large Object (첨부파일) 패턴

```jinja2
{# Attachment Fields in Root View #}
@Semantics.largeObject: {
  mimeType: 'MimeType',
  fileName: 'FileName',
  acceptableMimeTypes: ['image/png', 'image/jpeg'],
  contentDispositionPreference: #ATTACHMENT
}
attachment as Attachment,

@Semantics.mimeType: true
mime_type as MimeType,

file_name as FileName,
```

#### Factory Action 패턴

```jinja2
{# Behavior Definition - Factory Action #}
factory action {{ action.name }} [1];

{# Implementation #}
METHOD {{ action.name }}.
  " Read source entity
  READ ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
    ENTITY {{ class.alias }}
      ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_source).

  " Create new entity with copied data
  MODIFY ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
    ENTITY {{ class.alias }}
      CREATE FIELDS ( {{ action.copy_fields }} )
      WITH VALUE #( FOR source IN lt_source (
        %cid = source-%tky
        {{ action.field_mappings }}
      ) )
    MAPPED DATA(ls_mapped).

  " Return created entity
  mapped-{{ class.alias|lower }} = ls_mapped-{{ class.alias|lower }}.
ENDMETHOD.
```

### SAP RAP110 고급 패턴

#### Parent-Child Composition 패턴

```jinja2
{# Root View - Parent #}
define root view entity {{ parent.view_name }}
  as select from {{ parent.table_name }}
  composition [0..*] of {{ child.view_name }} as _{{ child.alias }}
  association [0..1] to {{ lookup.view_name }} as _{{ lookup.alias }}
    on $projection.{{ lookup.source_field }} = _{{ lookup.alias }}.{{ lookup.target_field }}
{
  key {{ parent.key_field }},
  {{ parent.fields }},

  // Public associations
  _{{ child.alias }},
  _{{ lookup.alias }}
}

{# Child View #}
define view entity {{ child.view_name }}
  as select from {{ child.table_name }}
  association to parent {{ parent.view_name }} as _{{ parent.alias }}
    on $projection.{{ parent.key_field }} = _{{ parent.alias }}.{{ parent.key_field }}
{
  key {{ parent.key_field }},
  key {{ child.key_field }},
  {{ child.fields }},

  // Association to parent
  _{{ parent.alias }}
}
```

#### Side Effects 패턴

```jinja2
{# Behavior Definition - Side Effects #}
side effects
{
{% for effect in behavior.side_effects %}
  {% if effect.type == 'field' %}
  field {{ effect.source_field }} affects field {{ effect.target_field }};
  {% elif effect.type == 'determine_action' %}
  determine action {{ effect.action_name }} executed on field {{ effect.trigger_fields|join(', field ') }} affects messages;
  {% endif %}
{% endfor %}
}
```

**사용 예시**:

- `field BookingFee affects field TotalPrice` - 필드 변경 시 다른 필드 자동 업데이트
- `field FlightPrice affects field _Travel.TotalPrice` - 자식 필드 변경 시 부모 필드 업데이트
- `determine action checkDates executed on field BeginDate, field EndDate affects messages` - Determination 실행 후 메시지 업데이트

#### Business Events 패턴

```jinja2
{# Behavior Definition - Business Events #}
{% for event in behavior.events %}
event {{ event.name }}{% if event.parameter %} parameter {{ event.parameter }}{% endif %};
{% endfor %}

{# Implementation - Raise Event #}
METHOD {{ action.name }}.
  " Process action logic
  ...

  " Raise business event
  RAISE ENTITY EVENT {{ class.entity_name }}~{{ event.name }}
    FROM VALUE #( FOR entity IN lt_entities (
      %key = entity-%key
      {{ event.parameter_fields }}
    ) ).
ENDMETHOD.
```

#### Static Factory Action with Parameter 패턴

```jinja2
{# Behavior Definition #}
static default factory action {{ action.name }} parameter {{ action.parameter_type }} [1];

{# Implementation #}
METHOD {{ action.name }}.
  " Read parameter
  DATA(lt_params) = parameters.

  " Create entity with parameter values
  MODIFY ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
    ENTITY {{ class.alias }}
      CREATE FIELDS ( {{ action.fields }} )
      WITH VALUE #( FOR param IN lt_params (
        %cid = param-%cid
        {{ action.field_mappings }}
      ) )
    MAPPED DATA(ls_mapped).

  " Return created entity
  mapped-{{ class.alias|lower }} = ls_mapped-{{ class.alias|lower }}.

  " Read created entity for result
  READ ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
    ENTITY {{ class.alias }}
      ALL FIELDS WITH CORRESPONDING #( ls_mapped-{{ class.alias|lower }} )
    RESULT result.
ENDMETHOD.
```

#### Determine Action 패턴

```jinja2
{# Behavior Definition #}
determine action {{ action.name }}
{
{% for validation in action.validations %}
  validation {{ validation }};
{% endfor %}
}

{# Implementation #}
METHOD {{ action.name }}.
  " Read entities
  READ ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
    ENTITY {{ class.alias }}
      FIELDS ( {{ action.fields }} ) WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Perform determination logic
  LOOP AT lt_entities INTO DATA(ls_entity).
    " {{ action.logic_description }}

    " Update entity if needed
    IF {{ action.condition }}.
      MODIFY ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
        ENTITY {{ class.alias }}
          UPDATE FIELDS ( {{ action.update_fields }} )
          WITH VALUE #( (
            %tky = ls_entity-%tky
            {{ action.field_updates }}
          ) ).
    ENDIF.
  ENDLOOP.
ENDMETHOD.
```

#### Virtual Element 패턴

```jinja2
{# Consumption View #}
@ObjectModel.virtualElementCalculatedBy: 'ABAP:{{ entity.calculator_class }}'
@EndUserText.label: '{{ field.label }}'
virtual {{ field.name }} : {{ field.type }},

{# Calculator Class #}
CLASS {{ class.name }} DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_sadl_exit_calc_element_read.
ENDCLASS.

CLASS {{ class.name }} IMPLEMENTATION.
  METHOD if_sadl_exit_calc_element_read~calculate.
    " Read data
    DATA lt_data TYPE STANDARD TABLE OF {{ entity.view_name }} WITH DEFAULT KEY.
    lt_data = CORRESPONDING #( it_original_data ).

    " Calculate virtual element
    LOOP AT lt_data ASSIGNING FIELD-SYMBOL(<fs_data>).
      " {{ calculation.logic_description }}
      <fs_data>-{{ field.name }} = {{ calculation.formula }}.
    ENDLOOP.

    " Return calculated data
    ct_calculated_data = CORRESPONDING #( lt_data ).
  ENDMETHOD.
ENDCLASS.
```

#### Late Numbering 패턴

```jinja2
{# Behavior Definition #}
late numbering

{# Implementation - Save_Modified Method #}
METHOD save_modified.
  " Generate numbers for new entities
  IF create-{{ class.alias|lower }} IS NOT INITIAL.
    " Get next number from number range
    TRY.
        cl_numberrange_runtime=>number_get(
          EXPORTING
            nr_range_nr = '{{ numbering.range }}'
            object      = '{{ numbering.object }}'
            quantity    = lines( create-{{ class.alias|lower }} )
          IMPORTING
            number      = DATA(lv_number)
            returncode  = DATA(lv_rcode)
        ).
      CATCH cx_number_ranges INTO DATA(lx_number_range).
        " Handle error
    ENDTRY.

    " Assign numbers to entities
    LOOP AT create-{{ class.alias|lower }} INTO DATA(ls_create).
      lv_number = lv_number + 1.
      ls_create-{{ numbering.key_field }} = lv_number.
      MODIFY create-{{ class.alias|lower }} FROM ls_create.
    ENDLOOP.
  ENDIF.
ENDMETHOD.
```

#### Function 패턴

```jinja2
{# Behavior Definition #}
function {{ function.name }} result [1] {{ function.result_type }};

{# Implementation #}
METHOD {{ function.name }}.
  " Read entities
  READ ENTITIES OF {{ class.entity_name }} IN LOCAL MODE
    ENTITY {{ class.alias }}
      FIELDS ( {{ function.fields }} ) WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).

  " Calculate result
  LOOP AT lt_entities INTO DATA(ls_entity).
    " {{ function.logic_description }}
    DATA(lv_result) = {{ function.calculation }}.

    " Set result
    APPEND VALUE #(
      %tky = ls_entity-%tky
      %param = VALUE {{ function.result_type }}(
        {{ function.result_fields }}
      )
    ) TO result.
  ENDLOOP.
ENDMETHOD.
```

### SAP 공식 패턴 매핑

| SAP 워크샵 | 패턴                  | MCP 템플릿                                                   | 설명               |
| ---------- | --------------------- | ------------------------------------------------------------ | ------------------ |
| RAP100     | Abstract Entity       | abstract_entity.ddls.j2                                      | 파라미터/결과 타입 |
| RAP100     | Large Object          | root_view.cds.j2, consumption_view.cds.j2                    | 첨부파일 지원      |
| RAP100     | Early Numbering       | behavior_definition.bdef.j2, behavior_implementation.abap.j2 | 조기 번호 생성     |
| RAP100     | Factory Action        | behavior_definition.bdef.j2, behavior_implementation.abap.j2 | 복사 기능          |
| RAP100     | Draft Prepare         | behavior_definition.bdef.j2                                  | Draft 검증         |
| RAP110     | Composition           | root_view.cds.j2, behavior_definition.bdef.j2                | 부모-자식 관계     |
| RAP110     | Late Numbering        | behavior_definition.bdef.j2, behavior_implementation.abap.j2 | 저장 시 번호 생성  |
| RAP110     | Side Effects          | behavior_definition.bdef.j2                                  | 자동 필드 업데이트 |
| RAP110     | Business Events       | behavior_definition.bdef.j2, behavior_implementation.abap.j2 | 이벤트 발행        |
| RAP110     | Static Factory Action | behavior_definition.bdef.j2, behavior_implementation.abap.j2 | 파라미터 기반 생성 |
| RAP110     | Determine Action      | behavior_definition.bdef.j2, behavior_implementation.abap.j2 | 검증 포함 액션     |
| RAP110     | Virtual Element       | consumption_view.cds.j2, calculator_class.abap.j2            | 계산 필드          |
| RAP110     | Function              | behavior_definition.bdef.j2, behavior_implementation.abap.j2 | 읽기 전용 계산     |

---

**참고**: SAP 공식 RAP100 및 RAP110 워크샵의 전체 소스는 다음 위치에서 확인할 수 있습니다:

- RAP100: `eAccountingDevGuide/eAccounting_project/98_Sample/standards/rap100/`
- RAP110: `abap-platform-rap110/`
