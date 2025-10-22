---
name: SAP Korean Labels
description: Add Korean labels and UI annotations to SAP RAP objects including CDS views, Metadata Extensions, and UI elements. Use when user asks to add Korean labels, improve UI annotations, or create Metadata Extensions.
---

# SAP Korean Labels Skill

This skill helps add Korean labels and UI annotations to SAP RAP objects.

## When to Use

- User asks to add Korean labels to CDS views
- User wants to create or update Metadata Extensions
- User needs to improve UI annotations
- User asks to make the Fiori app more user-friendly

## Metadata Extension Structure

### Basic Structure
```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '[엔티티 한글명]',
    typeNamePlural: '[엔티티 한글명 복수형]',
    title: {
      type: #STANDARD,
      value: 'FieldName'
    }
  }
}
annotate view ZC_[ENTITY] with
{
  // Field annotations here
}
```

## UI Annotation Patterns

### 1. Header Info
```cds
@UI.headerInfo: {
  typeName: '공통코드',
  typeNamePlural: '공통코드 목록',
  title: {
    type: #STANDARD,
    value: 'CodeNameKo'
  },
  description: {
    type: #STANDARD,
    value: 'CodeValue'
  }
}
```

### 2. Facets (Sections)
```cds
@UI.facet: [
  {
    id: 'BasicInfo',
    purpose: #STANDARD,
    type: #IDENTIFICATION_REFERENCE,
    label: '기본 정보',
    position: 10
  },
  {
    id: 'AdminInfo',
    purpose: #STANDARD,
    type: #FIELDGROUP_REFERENCE,
    label: '관리 정보',
    targetQualifier: 'AdminInfo',
    position: 20
  }
]
```

### 3. Line Items (List View)
```cds
@UI.lineItem: [
  {
    position: 10,
    importance: #HIGH,
    label: '코드 그룹'
  }
]
@UI.selectionField: [
  {
    position: 10
  }
]
CodeGroup;
```

### 4. Field Groups
```cds
@UI.fieldGroup: [
  {
    qualifier: 'AdminInfo',
    position: 10,
    label: '생성자'
  }
]
CreatedBy;
```

### 5. Identification (Object Page Header)
```cds
@UI.identification: [
  {
    position: 10,
    label: '코드 그룹'
  }
]
CodeGroup;
```

## Field-Level Annotations

### 1. Labels
```cds
@EndUserText.label: '코드 그룹'
@EndUserText.quickInfo: '공통 코드 그룹 식별자'
CodeGroup;
```

### 2. Hidden Fields
```cds
@UI.hidden: true
TechnicalField;
```

### 3. Read-Only Fields
```cds
@UI.readonly: true
CreatedAt;
```

### 4. Mandatory Fields
```cds
@UI.mandatory: true
CodeGroup;
```

### 5. Multi-Line Text
```cds
@UI.multiLineText: true
Description;
```

## Common Korean Labels by Field Type

### Administrative Fields
```
created_by: '생성자'
created_at: '생성일시'
last_changed_by: '최종 변경자'
last_changed_at: '최종 변경일시'
local_last_changed_at: '로컬 최종 변경일시'
```

### Common Business Fields
```
id: 'ID'
uuid: 'UUID'
name: '명칭'
name_ko: '한글명'
name_en: '영문명'
code: '코드'
value: '값'
description: '설명'
is_active: '활성화 여부'
is_system: '시스템 코드'
sort_order: '정렬 순서'
parent_id: '상위 ID'
```

### Accounting Fields
```
fiscal_year: '회계년도'
start_date: '시작일'
end_date: '종료일'
amount: '금액'
currency: '통화'
quantity: '수량'
unit: '단위'
```

### Organization Fields
```
company_code: '회사 코드'
department: '부서'
employee: '직원'
position: '직급'
```

## Complete Metadata Extension Example

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '공통코드',
    typeNamePlural: '공통코드 목록',
    title: {
      type: #STANDARD,
      value: 'CodeNameKo'
    },
    description: {
      type: #STANDARD,
      value: 'CodeValue'
    }
  },
  presentationVariant: [{
    sortOrder: [{
      by: 'CodeGroup',
      direction: #ASC
    }, {
      by: 'SortOrder',
      direction: #ASC
    }],
    visualizations: [{
      type: #AS_LINEITEM
    }]
  }]
}
annotate view ZC_EACODE with
{
  // Selection Fields (Filters)
  @UI.selectionField: [{ position: 10 }]
  @EndUserText.label: '코드 그룹'
  CodeGroup;

  @UI.selectionField: [{ position: 20 }]
  @EndUserText.label: '코드 값'
  CodeValue;

  @UI.selectionField: [{ position: 30 }]
  @EndUserText.label: '활성화'
  IsActive;

  // Line Items (List View)
  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  @UI.identification: [{ position: 10 }]
  @EndUserText.label: '코드 그룹'
  CodeGroup;

  @UI.lineItem: [{ position: 20, importance: #HIGH }]
  @UI.identification: [{ position: 20 }]
  @EndUserText.label: '코드 값'
  CodeValue;

  @UI.lineItem: [{ position: 30, importance: #HIGH }]
  @UI.identification: [{ position: 30 }]
  @EndUserText.label: '코드명(한글)'
  CodeNameKo;

  @UI.lineItem: [{ position: 40, importance: #MEDIUM }]
  @UI.identification: [{ position: 40 }]
  @EndUserText.label: '코드명(영문)'
  CodeNameEn;

  @UI.lineItem: [{ position: 50, importance: #MEDIUM }]
  @UI.identification: [{ position: 50 }]
  @EndUserText.label: '정렬 순서'
  SortOrder;

  @UI.lineItem: [{ position: 60, importance: #MEDIUM }]
  @UI.identification: [{ position: 60 }]
  @EndUserText.label: '활성화'
  IsActive;

  // Field Groups (Object Page Sections)
  @UI.fieldGroup: [{ qualifier: 'AdminInfo', position: 10 }]
  @EndUserText.label: '생성자'
  CreatedBy;

  @UI.fieldGroup: [{ qualifier: 'AdminInfo', position: 20 }]
  @EndUserText.label: '생성일시'
  CreatedAt;

  @UI.fieldGroup: [{ qualifier: 'AdminInfo', position: 30 }]
  @EndUserText.label: '최종 변경자'
  LastChangedBy;

  @UI.fieldGroup: [{ qualifier: 'AdminInfo', position: 40 }]
  @EndUserText.label: '최종 변경일시'
  LastChangedAt;

  // Hidden fields
  @UI.hidden: true
  LocalLastChangedAt;
}
```

## UI Facet Patterns

### Standard Facets
```cds
@UI.facet: [
  // Identification section (default first section)
  {
    id: 'Identification',
    purpose: #STANDARD,
    type: #IDENTIFICATION_REFERENCE,
    label: '기본 정보',
    position: 10
  },

  // Field group section
  {
    id: 'AdditionalInfo',
    purpose: #STANDARD,
    type: #FIELDGROUP_REFERENCE,
    label: '추가 정보',
    targetQualifier: 'AdditionalInfo',
    position: 20
  },

  // Association section (child entities)
  {
    id: 'ChildItems',
    purpose: #STANDARD,
    type: #LINEITEM_REFERENCE,
    label: '하위 항목',
    targetElement: '_ChildItems',
    position: 30
  },

  // Administrative section
  {
    id: 'AdminInfo',
    purpose: #STANDARD,
    type: #FIELDGROUP_REFERENCE,
    label: '관리 정보',
    targetQualifier: 'AdminInfo',
    position: 90
  }
]
```

## Importance Levels

```cds
importance: #HIGH    // Always visible
importance: #MEDIUM  // Visible in standard layout
importance: #LOW     // Hidden by default, user can show
```

## Quick Info (Tooltips)

```cds
@EndUserText.quickInfo: '공통 코드를 그룹화하는 식별자입니다.'
CodeGroup;

@EndUserText.quickInfo: '공통 코드의 고유 값입니다.'
CodeValue;

@EndUserText.quickInfo: '사용자 인터페이스에 표시되는 한글 명칭입니다.'
CodeNameKo;
```

## Output Format

When adding Korean labels:
1. Create `.ddlx` file for Metadata Extension
2. Add @UI.headerInfo for entity display
3. Add @UI.facet for page structure
4. Add field-level annotations (@UI.lineItem, @UI.identification, @UI.fieldGroup)
5. Add @EndUserText.label for all fields
6. Add @EndUserText.quickInfo for important fields
7. Use Korean throughout

## Example Usage

User: "Add Korean labels to ZC_EACODE"

Assistant should:
1. Create zc_eacode.ddlx.asddlxs file
2. Add header info with Korean labels
3. Define facets for sections
4. Add line items for list view
5. Add field groups for object page
6. Label all fields in Korean

## Important Notes

- Use @Metadata.layer: #CORE (or #CUSTOMER for customer extensions)
- Always add Korean labels to user-facing fields
- Hide technical fields with @UI.hidden: true
- Group related fields using field groups
- Set appropriate importance levels
- Add quick info for complex fields
- Follow consistent Korean terminology
- Use @UI.selectionField for filter fields
- Administrative fields should be in separate section
