---
name: SAP CDS Generator
description: Generate SAP RAP CDS Views (Interface, Root, Consumption) following 3-layer architecture. Use when creating new CDS views for database tables or when user asks to generate CDS views.
---

# SAP CDS Generator Skill

This skill helps generate SAP RAP CDS Views following the standard 3-layer architecture pattern.

## When to Use

- User asks to create CDS views for a table
- User requests Interface View (ZI_*), Root View (ZR_*), or Consumption View (ZC_*)
- User wants to follow SAP RAP best practices for CDS views
- User needs to generate value help views

## 3-Layer Architecture

```
Database Table(s) (ZEA_*)
    ↓
Interface View (ZI_*) - Reusable data model, can include:
    - Single table OR joins
    - Associations (standard, text, value help)
    - Calculated fields (CONCAT, CASE, CAST)
    - WHERE clauses for filtering
    - Aggregations (optional)
    ↓
Root View (ZR_*) - Transactional behavior layer
    - References Interface View
    - Adds compositions (parent-child)
    - Business logic orchestration
    ↓
Consumption View (ZC_*) - UI projection
    - UI-specific fields
    - Redirected associations
```

## Interface View Types (@VDM.viewType)

### Type 1: BASIC Interface View
**Purpose**: Foundation views with minimal transformation

**When to use:**
- Simple table exposure with basic associations
- Foundation for other views
- Direct field mapping with text retrieval

**Example:**
```cds
@VDM.viewType:#BASIC
@EndUserText.label: '스포츠 - Basic'
define view entity ZI_SPORT
  as select from zsport
  association [1..1] to ZI_CategoryType as _CategoryType
    on $projection.CategoryType = _CategoryType.CategoryTypeCode
{
  @ObjectModel.text.element: ['SportName']
  key sport_id as SportID,

  @Semantics.text: true
  sport_name as SportName,

  category_type as CategoryType,

  // Access association field
  _CategoryType.CategoryTypeText as CategoryTypeText,

  // Expose association
  _CategoryType
}
```

### Type 2: COMPOSITE Interface View
**Purpose**: Complex business logic and data composition

**When to use:**
- Join multiple tables
- Include calculated fields
- Complex associations
- WHERE clause filtering
- Business-centric data model

**Example 1: Multiple Associations + Calculated Fields**
```cds
@VDM.viewType:#COMPOSITE
@EndUserText.label: '선수 정보 - Composite'
define view entity ZI_PLAYER
  as select from zplayer as Player
  association [1..1] to ZI_SPORT as _Sport
    on $projection.SportID = _Sport.SportID
  association [0..1] to ZI_TEAM as _Team
    on $projection.TeamID = _Team.TeamID
{
  key Player.player_id as PlayerID,

  Player.first_name as FirstName,
  Player.last_name as LastName,

  // Calculated field - CONCAT
  @Semantics.text: true
  @Semantics.name.fullName: true
  concat(Player.last_name, Player.first_name) as PlayerName,

  @ObjectModel.text.element: ['TeamName']
  Player.team_id as TeamID,

  // Access nested association
  _Team.TeamName as TeamName,
  _Team.TeamPictureAttachment as TeamPictureAttachment,

  // CASE expression
  @Semantics.imageUrl: true
  case picture_url
    when '' then cast('❌' as abap.char(1024))
    else cast(picture_url as abap.char(1024))
  end as PictureIcon,

  // Associations
  _Sport,
  _Team
}
```

**Example 2: Text Retrieval with Session Language**
```cds
@VDM.viewType:#COMPOSITE
@EndUserText.label: '부서 정보'
define view entity ZI_EA_COMM_DEPT
  as select from zea_dept
  association [1..1] to ZI_DEPT_TEXT as _DeptText
    on  $projection.DeptId = _DeptText.DeptId
    and _DeptText.Language = $session.system_language
{
  key dept_id as DeptId,

  @Semantics.text: true
  _DeptText.DeptName as DeptName,

  // CAST for type conversion
  cast('MGMT' as abap.char(10)) as DeptType,

  // CASE expression for text mapping
  case is_use
    when 'Y' then '사용'
    when 'N' then '미사용'
    else ''
  end as UseText,

  _DeptText
}
```

**Example 3: Child View with WHERE Clause**
```cds
@VDM.viewType:#COMPOSITE
@EndUserText.label: '홈팀 선수'
define view entity ZI_PLAYER_HOME
  as select from zplayer_home as HomePlayer
  association to parent ZR_MATCH as _Match
    on $projection.MatchID = _Match.MatchID
  association [0..1] to ZI_PLAYER as _Player
    on $projection.PlayerID = _Player.PlayerID
{
  key match_id as MatchID,
  key player_id as PlayerID,

  _Match.HomeTeamID as HomeTeamID,
  _Player.TeamPictureAttachment as HomeTeamAttachment,

  _Match,
  _Player
}
where
  _Match.HomeTeamID = _Player.TeamID  // Filter logic
```

**Example 4: Inner Join**
```cds
@VDM.viewType:#COMPOSITE
define view entity ZI_FLIGHT_WITH_CARRIER
  as select from zdemo_carr as Carrier
  inner join zdemo_flsch as Flight
    on Carrier.carrid = Flight.carrid
{
  key Carrier.carrid as CarrierId,
  Carrier.carrname as CarrierName,
  Flight.cityfrom as CityFrom,
  Flight.cityto as CityTo
}
```

**Example 5: Aggregation**
```cds
@VDM.viewType:#COMPOSITE
define view entity ZI_FLIGHT_STATS
  as select from zdemo_fli
{
  key carrid as CarrierId,
  currency as Currency,

  @Semantics.amount.currencyCode: 'Currency'
  sum(paymentsum) as TotalPayment,

  avg(seatsocc as abap.dec(15,2)) as AvgSeatsOccupied,

  min(seatsocc) as MinSeatsOccupied,
  max(seatsocc) as MaxSeatsOccupied,

  count(*) as FlightCount
}
group by
  carrid,
  currency
```

### Type 3: CONSUMPTION Interface View
**Purpose**: Value Help views optimized for search

**When to use:**
- Value Help definitions
- Union for fallback data
- Search-optimized views

**Example: Union with Domain Values**
```cds
@VDM.viewType:#CONSUMPTION
@EndUserText.label: '부서 유형 - Value Help'
define view entity ZI_DEPT_TYPE_VH
  as select from DDCDS_CUSTOMER_DOMAIN_VALUE_T(p_domain_name: 'ZE_DEPT_TYPE')
{
  key domain_name as DomainName,
  key value_position as ValuePosition,
  value_low as DeptType,
  text as DeptTypeName
}
where domain_name = 'ZE_DEPT_TYPE'
  and language = $session.system_language

// Union for fallback if domain doesn't exist
union select from DD07T as DomainText
{
  key 'ZE_DEPT_TYPE' as DomainName,
  key as_integer(DomainText.valpos) as ValuePosition,
  DomainText.domvalue_l as DeptType,
  DomainText.ddtext as DeptTypeName
}
where DomainText.domname = 'ZE_DEPT_TYPE'
  and DomainText.ddlanguage = $session.system_language

// Hardcoded fallback values
union select from dd02l as Dummy
{
  key 'ZE_DEPT_TYPE' as DomainName,
  key cast(1 as abap.int4) as ValuePosition,
  cast('MGMT' as abap.char(10)) as DeptType,
  cast('관리부서' as abap.char(40)) as DeptTypeName
}
where Dummy.tabname = 'DD02L'
```

## Generation Steps

### Step 1: Analyze Requirements
1. Identify data source(s): Single table or multiple?
2. Determine view type: BASIC, COMPOSITE, or CONSUMPTION?
3. Check for:
   - Foreign keys → Associations needed
   - Text tables → Text retrieval needed
   - Value helps → Value help views needed
   - Calculations → Expressions needed

### Step 2: Generate Interface View (ZI_*)

#### Pattern A: BASIC Interface View (Simple)
```cds
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '공통코드 - Basic'
@VDM.viewType:#BASIC
@ObjectModel.usageType:{
  serviceQuality: #X,
  sizeCategory: #S,
  dataClass: #MIXED
}

define view entity ZI_EACODE
  as select from zea_code
  association [0..1] to ZI_EACODE as _ParentCode
    on $projection.ParentCode = _ParentCode.CodeValue
{
  @ObjectModel.text.element: ['CodeNameKo']
  key code_group as CodeGroup,
  key code_value as CodeValue,

  @Semantics.text: true
  code_name_ko as CodeNameKo,
  code_name_en as CodeNameEn,

  parent_code as ParentCode,
  sort_order as SortOrder,
  is_active as IsActive,

  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,

  // Expose association
  _ParentCode
}
```

#### Pattern B: COMPOSITE Interface View (Complex)
```cds
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '매치 정보 - Composite'
@VDM.viewType:#COMPOSITE
@ObjectModel.usageType:{
  serviceQuality: #X,
  sizeCategory: #S,
  dataClass: #MIXED
}

define view entity ZI_MATCH
  as select from zmatch
  association [1..1] to ZI_TEAM as _HomeTeam
    on $projection.HomeTeamID = _HomeTeam.TeamID
  association [1..1] to ZI_TEAM as _AwayTeam
    on $projection.AwayTeamID = _AwayTeam.TeamID
  association [1..1] to ZI_TOURNAMENT as _Tournament
    on $projection.TournamentID = _Tournament.TournamentID
{
  key match_id as MatchID,

  @ObjectModel.text.element: ['TournamentName']
  tournament_id as TournamentID,
  _Tournament.TournamentName as TournamentName,

  @ObjectModel.text.element: ['HomeTeamName']
  home_team_id as HomeTeamID,
  @Semantics.text: true
  _HomeTeam.TeamName as HomeTeamName,

  @ObjectModel.text.element: ['AwayTeamName']
  away_team_id as AwayTeamID,
  @Semantics.text: true
  _AwayTeam.TeamName as AwayTeamName,

  match_date as MatchDate,

  // Calculated field
  concat(concat(_HomeTeam.TeamName, ' vs '), _AwayTeam.TeamName) as MatchTitle,

  // CASE expression
  case status
    when 'S' then '예정'
    when 'P' then '진행중'
    when 'F' then '종료'
    else ''
  end as StatusText,

  // Associations
  _Tournament,
  _HomeTeam,
  _AwayTeam
}
```

**Key Rules for Interface Views:**
- ✅ CAN have associations
- ✅ CAN have calculated fields (CONCAT, CASE, CAST)
- ✅ CAN join multiple tables
- ✅ CAN have WHERE clauses
- ✅ CAN aggregate data (SUM, AVG, etc.)
- ✅ CAN access nested associations
- ❌ CANNOT have compositions (use Root View)
- ❌ CANNOT have draft (use Root View)

### Step 3: Generate Root View (ZR_*)
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '[한글 엔티티 설명]'
define root view entity ZR_[ENTITY_NAME]
  as select from ZI_[ENTITY_NAME]

  // Associations
  association [0..1] to ZI_PARENT as _Parent
    on $projection.ParentId = _Parent.Id
{
  key field1,
  key field2,
      field3,
      field4,

      // Administrative fields
      created_by,
      created_at,
      last_changed_by,
      last_changed_at,

      // Associations
      _Parent
}
```

**Rules:**
- Reference Interface View (not table directly)
- Define all Associations here
- Define all Compositions here (for parent-child)
- Add value help definitions
- Keep Korean labels

### Step 4: Generate Consumption View (ZC_*)
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '[한글 UI 설명]'
@Metadata.allowExtensions: true

@Search.searchable: true
define view entity ZC_[ENTITY_NAME]
  as projection on ZR_[ENTITY_NAME]
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
  key field1,

  key field2,
      field3,
      field4,

      // Administrative fields (read-only in UI)
      created_by,
      created_at,
      last_changed_by,
      last_changed_at,

      // Redirected associations
      _Parent : redirected to ZC_PARENT
}
```

**Rules:**
- Use `as projection on ZR_*`
- Add @Search annotations for searchable fields
- Use `redirected to` for all associations
- Add @Metadata.allowExtensions for UI annotations
- Keep Korean labels

### Step 5: Generate Value Help View (if needed)
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '[한글] Value Help'

@Search.searchable: true
define view entity ZI_[ENTITY_NAME]_VH
  as select from ZI_[ENTITY_NAME]
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
  key field1,

      @Search.defaultSearchElement: true
      field2,

      field3
}
```

## Naming Conventions

- **Interface View**: `ZI_[ENTITY_NAME]` (e.g., `ZI_EACODE`, `ZI_SETTING`)
- **Root View**: `ZR_[ENTITY_NAME]` (e.g., `ZR_EACODE`, `ZR_SETTING`)
- **Consumption View**: `ZC_[ENTITY_NAME]` (e.g., `ZC_EACODE`, `ZC_SETTING`)
- **Value Help View**: `ZI_[ENTITY_NAME]_VH` (e.g., `ZI_EACODE_VH`)

## Common Annotations

### Semantic Annotations
```cds
@Semantics.user.createdBy: true
@Semantics.systemDateTime.createdAt: true
@Semantics.user.lastChangedBy: true
@Semantics.systemDateTime.lastChangedAt: true
@Semantics.amount.currencyCode: 'Currency'
@Semantics.quantity.unitOfMeasure: 'Unit'
```

### Search Annotations
```cds
@Search.searchable: true
@Search.defaultSearchElement: true
@Search.fuzzinessThreshold: 0.8
@Search.ranking: #HIGH
```

### Value Help Annotations (in Root View)
```cds
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZI_PARENT_VH',
      element: 'Id'
    },
    additionalBinding: [
      { localElement: 'Name', element: 'Name' }
    ]
  }
]
```

## Output Format

When generating CDS views, create separate files:
1. `zi_[entity_name].ddls` - Interface View
2. `zr_[entity_name].ddls` - Root View
3. `zc_[entity_name].ddls` - Consumption View
4. `zi_[entity_name]_vh.ddls` - Value Help View (if needed)

Use Write tool to create each file with proper ABAP CDS syntax.

## Example Usage

User: "Create CDS views for ZEA_CODE table"

Assistant should:
1. Read ZEA_CODE table structure
2. Generate ZI_EACODE (Interface View)
3. Generate ZR_EACODE (Root View with associations)
4. Generate ZC_EACODE (Consumption View with search)
5. Generate ZI_EACODE_VH (Value Help if needed)

## Important Notes

- Always use Korean in @EndUserText.label
- Never reference tables directly in Root/Consumption views
- All associations defined in Root View only
- Use "redirected to" in Consumption View
- Add @Metadata.allowExtensions to Consumption View for UI
- Follow the exact 3-layer pattern: Table → Interface → Root → Consumption
