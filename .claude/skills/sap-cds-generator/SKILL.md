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
Database Table (ZEA_*)
    ↓
Interface View (ZI_*) - 1:1 mapping, no associations
    ↓
Root View (ZR_*) - Business logic, associations, compositions
    ↓
Consumption View (ZC_*) - UI-specific, redirected associations
```

## Generation Steps

### Step 1: Analyze the Table
1. Read the table structure
2. Identify primary keys
3. Identify foreign keys
4. List all fields with their types

### Step 2: Generate Interface View (ZI_*)
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '[한글 테이블 설명]'
define view entity ZI_[ENTITY_NAME]
  as select from [TABLE_NAME]
{
  key field1,
  key field2,
      field3,
      field4,

      // Administrative fields
      @Semantics.user.createdBy: true
      created_by,
      @Semantics.systemDateTime.createdAt: true
      created_at,
      @Semantics.user.lastChangedBy: true
      last_changed_by,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at
}
```

**Rules:**
- No associations in Interface View
- No business logic
- 1:1 field mapping from table
- Use Korean in @EndUserText.label
- Add @Semantics annotations for standard fields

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
