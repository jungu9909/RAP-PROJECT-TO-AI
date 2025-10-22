---
name: SAP Fiori Metadata Extension
description: Create Metadata Extensions with UI annotations for SAP Fiori Elements apps. Use when enhancing UI semantics, defining field labels, or configuring list reports and object pages.
---

# SAP Fiori Metadata Extension Skill

This skill helps create CDS Metadata Extensions for SAP Fiori Elements UI configuration based on official RAP100 workshop patterns.

## When to Use

- User asks to create Metadata Extension
- User wants to define UI annotations
- User needs to configure list report or object page layouts
- User requests to add field labels, header info, or facets
- User wants to enable search or define selection fields

## Metadata Extension Structure

### Basic Template
```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '엔티티명',
    typeNamePlural: '엔티티명 목록',
    title: {
      type: #STANDARD,
      value: 'KeyFieldName'
    }
  },
  presentationVariant: [{
    sortOrder: [{ by: 'FieldName', direction: #DESC }],
    visualizations: [{type: #AS_LINEITEM}]
  }]
}

annotate view ZC_ENTITY with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '일반정보',
      position: 10
    }
  ]

  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }],
    selectionField: [{ position: 10 }]
  }
  @EndUserText.label: '필드명'
  FieldName;
}
```

## UI Annotation Types (Based on RAP100)

### 1. Header Info
Defines the object page header layout

```cds
@UI.headerInfo: {
  typeName: '여행',
  typeNamePlural: '여행 목록',
  title: {
    type: #STANDARD,
    value: 'TravelID'
  },
  description: {
    type: #STANDARD,
    value: 'Description'
  },
  // Image URL for header
  imageUrl: 'Attachment'
}
```

### 2. Line Item (List Report Table)
Defines columns in the list report table

```cds
@UI.lineItem: [
  {
    position: 10,
    importance: #HIGH,      // #HIGH, #MEDIUM, #LOW
    label: 'Travel ID'
  },
  {
    position: 20,
    criticality: 'OverallStatusCriticality'  // Dynamic color
  },
  {
    position: 30,
    type: #FOR_ACTION,
    dataAction: 'copyTravel',
    label: 'Copy Travel'
  }
]
```

**Action Types in Line Item:**
```cds
// Non-factory action
{ type: #FOR_ACTION, dataAction: 'deductDiscount', label: 'Deduct Discount' }

// Factory action (copy)
{ type: #FOR_ACTION, dataAction: 'copyTravel', label: 'Copy Travel' }

// Status change actions
{ type: #FOR_ACTION, dataAction: 'acceptTravel', label: 'Accept Travel' }
{ type: #FOR_ACTION, dataAction: 'rejectTravel', label: 'Reject Travel' }
```

### 3. Identification (Object Page Actions)
Defines fields and actions on the object page header area

```cds
@UI.identification: [
  {
    position: 10,
    label: 'Travel ID'
  },
  {
    position: 20,
    type: #FOR_ACTION,
    dataAction: 'deductDiscount',
    label: 'Deduct Discount'
  }
]
```

### 4. Selection Fields (Filter Bar)
Defines fields in the filter bar on list report

```cds
@UI.selectionField: [{ position: 10 }]
```

### 5. Facets (Object Page Layout)
Defines the layout sections on object page

**Identification Reference (Field Group):**
```cds
@UI.facet: [
  {
    id: 'Travel',
    purpose: #STANDARD,
    type: #IDENTIFICATION_REFERENCE,
    label: '여행 정보',
    position: 10
  }
]
```

**Collection (Grouping Multiple Facets):**
```cds
@UI.facet: [
  {
    id: 'TravelData',
    purpose: #STANDARD,
    type: #COLLECTION,
    label: '여행 정보',
    position: 10
  },
  {
    id: 'GeneralInfo',
    purpose: #STANDARD,
    type: #FIELDGROUP_REFERENCE,
    parentId: 'TravelData',
    label: '일반 정보',
    targetQualifier: 'GeneralInfo',
    position: 10
  }
]

// Field group definition
@UI.fieldGroup: [
  {
    qualifier: 'GeneralInfo',
    position: 10
  }
]
Field1;
```

**Line Item (Child Entity Table):**
```cds
@UI.facet: [
  {
    id: 'Bookings',
    purpose: #STANDARD,
    type: #LINEITEM_REFERENCE,
    label: '예약 정보',
    position: 20,
    targetElement: '_Booking'
  }
]
```

## Complete Example (Based on RAP100 Exercise 2)

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '여행',
    typeNamePlural: '여행 목록',
    title: {
      type: #STANDARD,
      value: 'TravelID'
    },
    description: {
      type: #STANDARD,
      value: 'Description'
    },
    imageUrl: 'Attachment'
  },
  presentationVariant: [{
    sortOrder: [{
      by: 'TravelID',
      direction: #DESC
    }],
    visualizations: [{type: #AS_LINEITEM}]
  }]
}

annotate view ZC_TRAVELTP_### with
{
  // Facet definition (Object Page Layout)
  @UI.facet: [
    {
      id: 'Travel',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: 'Travel',
      position: 10
    }
  ]

  // Travel ID
  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }],
    selectionField: [{ position: 10 }]
  }
  @EndUserText.label: 'Travel ID'
  TravelID;

  // Agency ID with text arrangement
  @UI: {
    lineItem: [{ position: 20, importance: #HIGH }],
    identification: [{ position: 20 }],
    selectionField: [{ position: 20 }],
    textArrangement: #TEXT_ONLY
  }
  @EndUserText.label: 'Agency'
  AgencyID;

  // Customer ID with text arrangement
  @UI: {
    lineItem: [{ position: 30, importance: #HIGH }],
    identification: [{ position: 30 }],
    selectionField: [{ position: 30 }],
    textArrangement: #TEXT_ONLY
  }
  @EndUserText.label: 'Customer'
  CustomerID;

  // Begin Date
  @UI: {
    lineItem: [{ position: 40, importance: #HIGH }],
    identification: [{ position: 40 }]
  }
  @EndUserText.label: 'Begin Date'
  BeginDate;

  // End Date
  @UI: {
    lineItem: [{ position: 50, importance: #HIGH }],
    identification: [{ position: 50 }]
  }
  @EndUserText.label: 'End Date'
  EndDate;

  // Booking Fee (Object page only)
  @UI.identification: [{ position: 60 }]
  @EndUserText.label: 'Booking Fee'
  BookingFee;

  // Total Price (Object page only)
  @UI.identification: [{ position: 70 }]
  @EndUserText.label: 'Total Price'
  TotalPrice;

  // Description (Object page only)
  @UI.identification: [{ position: 80 }]
  @EndUserText.label: 'Description'
  Description;

  // Overall Status with criticality
  @UI: {
    lineItem: [
      { position: 100, importance: #HIGH },
      { type: #FOR_ACTION, dataAction: 'copyTravel', label: 'Copy Travel' },
      { type: #FOR_ACTION, dataAction: 'acceptTravel', label: 'Accept Travel' },
      { type: #FOR_ACTION, dataAction: 'rejectTravel', label: 'Reject Travel' }
    ],
    identification: [
      { position: 100 },
      { type: #FOR_ACTION, dataAction: 'deductDiscount', label: 'Deduct Discount' },
      { type: #FOR_ACTION, dataAction: 'acceptTravel', label: 'Accept Travel' },
      { type: #FOR_ACTION, dataAction: 'rejectTravel', label: 'Reject Travel' }
    ],
    textArrangement: #TEXT_ONLY
  }
  @EndUserText.label: 'Status'
  OverallStatus;

  // Attachment (Object page only)
  @UI.identification: [{ position: 110 }]
  @EndUserText.label: 'Attachment'
  Attachment;

  // Hide MimeType and FileName
  @UI.hidden: true
  MimeType;

  @UI.hidden: true
  FileName;
}
```

## Field Display Control

### Importance Levels
```cds
importance: #HIGH    // Always visible
importance: #MEDIUM  // Visible on medium screens
importance: #LOW     // Visible only on large screens
```

### Text Arrangement
```cds
textArrangement: #TEXT_ONLY          // Show only text (hide code)
textArrangement: #TEXT_FIRST         // Text (Code)
textArrangement: #TEXT_LAST          // Code (Text)
textArrangement: #TEXT_SEPARATE      // Text in separate column
```

### Hide Fields
```cds
@UI.hidden: true
FieldName;
```

## Criticality (Dynamic Colors)

### In CDS View
```cds
case OverallStatus
  when 'A' then 3  // Green (Positive)
  when 'O' then 2  // Yellow (Critical)
  when 'X' then 1  // Red (Negative)
  else 0           // Gray (Neutral)
end as OverallStatusCriticality
```

### In Metadata Extension
```cds
@UI.lineItem: [{
  position: 10,
  criticality: 'OverallStatusCriticality'
}]
OverallStatus;
```

## Search Annotations

Enable search in Consumption View (not Metadata Extension):
```cds
@Search.searchable: true
define view entity ZC_ENTITY
{
  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: 0.90
  key FieldName;
}
```

## Common Patterns from RAP100

### Pattern 1: ID Field (High Priority, Filter, Search)
```cds
@UI: {
  lineItem: [{ position: 10, importance: #HIGH }],
  identification: [{ position: 10 }],
  selectionField: [{ position: 10 }]
}
@Search.defaultSearchElement: true
@Search.fuzzinessThreshold: 0.90
TravelID;
```

### Pattern 2: Text-Associated Field (Value Help)
```cds
@UI: {
  lineItem: [{ position: 20, importance: #HIGH }],
  identification: [{ position: 20 }],
  selectionField: [{ position: 20 }],
  textArrangement: #TEXT_ONLY
}
@ObjectModel.text.element: ['AgencyName']
@Consumption.valueHelpDefinition: [{
  entity: { name: '/DMO/I_Agency_StdVH', element: 'AgencyID' },
  useForValidation: true
}]
AgencyID;
```

### Pattern 3: Amount Field (Object Page Only)
```cds
@UI.identification: [{ position: 60 }]
@Semantics.amount.currencyCode: 'CurrencyCode'
BookingFee;
```

### Pattern 4: Status with Actions
```cds
@UI: {
  lineItem: [
    { position: 100, importance: #HIGH },
    { type: #FOR_ACTION, dataAction: 'approve', label: 'Approve' },
    { type: #FOR_ACTION, dataAction: 'reject', label: 'Reject' }
  ],
  identification: [
    { position: 100 },
    { type: #FOR_ACTION, dataAction: 'approve', label: 'Approve' }
  ],
  textArrangement: #TEXT_ONLY
}
@ObjectModel.text.element: ['StatusText']
Status;
```

## Best Practices

1. **Position Numbering**: Use increments of 10 (10, 20, 30...) for easy insertion
2. **Korean Labels**: Always use Korean in @EndUserText.label
3. **Text Arrangement**: Use #TEXT_ONLY for cleaner UI when text is available
4. **Importance**: Mark key fields as #HIGH for responsive design
5. **Actions Placement**:
   - List actions → @UI.lineItem
   - Object page actions → @UI.identification
6. **Hide Technical Fields**: Use @UI.hidden: true for MimeType, FileName, etc.
7. **Selection Fields**: Limit to 3-5 most important filter fields

## Output Format

When generating Metadata Extension:
1. Create `.ddlx` file
2. Use @Metadata.layer: #CORE
3. Start with headerInfo and presentationVariant
4. Define facets for object page layout
5. Annotate each field with UI semantics
6. Use Korean labels consistently
7. Follow position numbering (10, 20, 30...)

## Important Notes

- Metadata Extension requires @Metadata.allowExtensions: true in Consumption View
- Use `annotate view` statement, not `extend view`
- Actions must be exposed in Behavior Projection first
- Text arrangement requires @ObjectModel.text.element in CDS view
- Criticality field must be defined in CDS view

## Reference

Based on:
- `abap-platform-rap-workshops/rap1xx/rap100/exercises/ex02` (Enhance UI semantics)
- `abap-platform-rap-workshops/rap1xx/rap100/exercises/ex06` (Actions on UI)
