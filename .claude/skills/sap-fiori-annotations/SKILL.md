---
name: SAP Fiori Annotations Reference
description: Advanced UI annotations for SAP Fiori Elements including charts, criticality, value helps, navigation, and complex UI patterns. Use when enhancing UI beyond basic labels or when user asks for advanced Fiori features.
---

# SAP Fiori Annotations Reference Skill

This skill provides comprehensive UI annotation patterns for SAP Fiori Elements.

## When to Use

- User wants advanced UI features beyond basic labels
- User asks about charts, criticality, or visual indicators
- Need complex value helps or navigation
- Implementing KPI tiles or analytical features
- User mentions Fiori Elements features

## 1. List Report Annotations

### Selection Variant (Pre-filter)
```cds
@UI.selectionVariant: [
  {
    qualifier: 'ActiveOnly',
    text: '활성 항목만',
    filter: 'IsActive eq true'
  },
  {
    qualifier: 'ThisMonth',
    text: '이번 달',
    filter: 'CreatedAt ge 2024-01-01'
  }
]
```

### Presentation Variant (Sorting & Visualization)
```cds
@UI.presentationVariant: [
  {
    sortOrder: [
      {
        by: 'Priority',
        direction: #DESC
      },
      {
        by: 'CreatedAt',
        direction: #DESC
      }
    ],
    visualizations: [
      {
        type: #AS_LINEITEM
      },
      {
        type: #AS_CHART,
        qualifier: 'StatusChart'
      }
    ],
    requestAtLeast: [ 'Status', 'Priority' ],
    maxItems: 50
  }
]
```

### Line Item with Actions
```cds
@UI.lineItem: [
  {
    position: 10,
    importance: #HIGH,
    label: '상태'
  },
  {
    type: #FOR_ACTION,
    dataAction: 'approve',
    label: '승인',
    position: 100
  },
  {
    type: #FOR_ACTION,
    dataAction: 'reject',
    label: '거부',
    position: 110,
    criticality: 'Criticality',
    criticalityRepresentation: #WITH_ICON
  }
]
Status;
```

## 2. Criticality (Status Colors)

### Field-Level Criticality
```cds
// Criticality values:
// 0 = Grey (Neutral)
// 1 = Red (Negative)
// 2 = Yellow (Critical)
// 3 = Green (Positive)
// 5 = Blue (Information)

@UI.lineItem: [
  {
    position: 20,
    criticality: 'Criticality',
    criticalityRepresentation: #WITH_ICON
  }
]
Status;

// Criticality field (virtual or calculated)
@UI.hidden: true
Criticality : Integer;
```

### Calculation-Based Criticality
```cds
@UI.lineItem: [
  {
    position: 30,
    criticality: 'StockCriticality',
    criticalityRepresentation: #WITH_ICON
  }
]
StockLevel;

// In CDS View
case
  when StockLevel < 10 then 1  // Red
  when StockLevel < 50 then 2  // Yellow
  else 3                        // Green
end as StockCriticality
```

### Data Point with Criticality
```cds
@UI.dataPoint: {
  title: '재고 수준',
  criticality: 'StockCriticality',
  criticalityCalculation: {
    improvementDirection: #MAXIMIZE,
    deviationRangeLowValue: 10,
    toleranceRangeLowValue: 50
  }
}
StockLevel;
```

## 3. Charts

### Basic Chart Definition
```cds
@UI.chart: [
  {
    qualifier: 'StatusChart',
    title: '상태별 분포',
    chartType: #DONUT,
    dimensions: [ 'Status' ],
    measures: [ 'Count' ],
    measureAttributes: [
      {
        measure: 'Count',
        role: #AXIS_1
      }
    ]
  }
]
```

### Chart Types
```cds
// Donut Chart
@UI.chart: [{
  chartType: #DONUT,
  dimensions: [ 'Category' ],
  measures: [ 'Amount' ]
}]

// Bar Chart
@UI.chart: [{
  chartType: #BAR,
  dimensions: [ 'Month' ],
  measures: [ 'Revenue', 'Cost' ]
}]

// Line Chart
@UI.chart: [{
  chartType: #LINE,
  dimensions: [ 'Date' ],
  measures: [ 'Sales' ]
}]

// Column Chart
@UI.chart: [{
  chartType: #COLUMN,
  dimensions: [ 'Product' ],
  measures: [ 'Quantity' ]
}]

// Bubble Chart
@UI.chart: [{
  chartType: #BUBBLE,
  dimensions: [ 'Region' ],
  measures: [ 'Revenue', 'Profit', 'Employees' ]
}]
```

## 4. Value Help (Advanced)

### Text Arrangement
```cds
@UI.textArrangement: #TEXT_FIRST  // "Code Name (CODE)"
@UI.textArrangement: #TEXT_LAST   // "Code (CODE) Name"
@UI.textArrangement: #TEXT_ONLY   // "Code Name"
@UI.textArrangement: #TEXT_SEPARATE  // Separate columns
@ObjectModel.text.element: ['CodeName']
CodeValue;
```

### Value Help with Additional Binding
```cds
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZI_CUSTOMER_VH',
      element: 'CustomerId'
    },
    additionalBinding: [
      {
        localElement: 'CustomerName',
        element: 'Name',
        usage: #RESULT
      },
      {
        localElement: 'Country',
        element: 'Country',
        usage: #FILTER_AND_RESULT
      }
    ],
    label: '고객 선택'
  }
]
CustomerId;
```

### Dependent Value Helps
```cds
// Parent field
@Consumption.valueHelpDefinition: [{
  entity: { name: 'ZI_COUNTRY_VH', element: 'Country' }
}]
Country;

// Child field (depends on Country)
@Consumption.valueHelpDefinition: [
  {
    entity: { name: 'ZI_CITY_VH', element: 'City' },
    additionalBinding: [
      {
        localElement: 'Country',
        element: 'Country',
        usage: #FILTER
      }
    ]
  }
]
City;
```

## 5. Object Page Structure

### Facets with Collections
```cds
@UI.facet: [
  // Header facet (above content)
  {
    id: 'HeaderInfo',
    purpose: #HEADER,
    type: #DATAPOINT_REFERENCE,
    targetQualifier: 'Priority',
    position: 10
  },

  // Collection facet (grouping)
  {
    id: 'BasicInfoCollection',
    purpose: #STANDARD,
    type: #COLLECTION,
    label: '기본 정보',
    position: 10
  },

  // Identification inside collection
  {
    id: 'BasicInfo',
    parentId: 'BasicInfoCollection',
    purpose: #STANDARD,
    type: #IDENTIFICATION_REFERENCE,
    position: 10
  },

  // Field group inside collection
  {
    id: 'AdditionalInfo',
    parentId: 'BasicInfoCollection',
    purpose: #STANDARD,
    type: #FIELDGROUP_REFERENCE,
    targetQualifier: 'Additional',
    label: '추가 정보',
    position: 20
  },

  // Child items (composition/association)
  {
    id: 'Items',
    purpose: #STANDARD,
    type: #LINEITEM_REFERENCE,
    label: '항목',
    targetElement: '_Items',
    position: 20
  },

  // Contact facet
  {
    id: 'Contact',
    purpose: #STANDARD,
    type: #CONTACT_REFERENCE,
    targetElement: '_Contact',
    position: 30
  }
]
```

### Header Facets (KPIs)
```cds
// Header data point
@UI.facet: [{
  id: 'HeaderAmount',
  purpose: #HEADER,
  type: #DATAPOINT_REFERENCE,
  targetQualifier: 'Amount',
  position: 10
}]

// Data point definition
@UI.dataPoint: {
  qualifier: 'Amount',
  title: '총액',
  criticality: 'AmountCriticality',
  criticalityRepresentation: #WITH_ICON,
  visualization: #NUMBER
}
TotalAmount;
```

### Micro Chart in Header
```cds
@UI.facet: [{
  id: 'HeaderChart',
  purpose: #HEADER,
  type: #CHART_REFERENCE,
  targetQualifier: 'TrendChart',
  position: 20
}]

@UI.chart: [{
  qualifier: 'TrendChart',
  title: '추세',
  chartType: #LINE,
  dimensions: [ 'Month' ],
  measures: [ 'Amount' ]
}]
```

## 6. Navigation

### External Navigation
```cds
@UI.lineItem: [
  {
    position: 90,
    type: #FOR_INTENT_BASED_NAVIGATION,
    semanticObjectAction: 'manage',
    label: '상세보기'
  }
]
@Consumption.semanticObject: 'Customer'
CustomerId;
```

### Internal Navigation
```cds
// Association-based navigation
association [1..1] to ZC_CUSTOMER as _Customer
  on $projection.CustomerId = _Customer.CustomerId;

@UI.lineItem: [{
  position: 15,
  type: #WITH_INTENT_BASED_NAVIGATION,
  label: '고객'
}]
@Consumption.semanticObject: 'Customer'
CustomerId;
```

## 7. Field Properties

### Hidden Fields
```cds
@UI.hidden: true
TechnicalField;
```

### Read-Only Fields
```cds
@UI.readonly: true
CalculatedField;
```

### Multi-Line Text
```cds
@UI.multiLineText: true
Description;
```

### Field Grouping
```cds
@UI.fieldGroup: [
  {
    qualifier: 'Pricing',
    position: 10,
    label: '단가'
  }
]
Price;

@UI.fieldGroup: [
  {
    qualifier: 'Pricing',
    position: 20,
    label: '수량'
  }
]
Quantity;

@UI.fieldGroup: [
  {
    qualifier: 'Pricing',
    position: 30,
    label: '합계'
  }
]
Total;
```

## 8. Contact Information
```cds
@UI.facet: [{
  id: 'ContactInfo',
  purpose: #STANDARD,
  type: #CONTACT_REFERENCE,
  targetElement: '_Contact',
  label: '연락처'
}]

// Contact annotation in associated entity
@Communication.contact: {
  fn: 'Name',
  tel: [
    {
      type: #WORK,
      uri: 'PhoneNumber'
    }
  ],
  email: [
    {
      type: #WORK,
      address: 'Email'
    }
  ],
  adr: [
    {
      type: #WORK,
      street: 'Street',
      locality: 'City',
      code: 'PostalCode',
      country: 'Country'
    }
  ]
}
annotate entity ZC_CONTACT with { }
```

## 9. Semantic Object Mapping

```cds
@Consumption.semanticObject: 'SalesOrder'
annotate entity ZC_ORDER with {
  @ObjectModel.semanticKey: [ 'OrderId' ]
  OrderId;

  @Consumption.semanticObjectMapping: [
    {
      localElement: 'CustomerId',
      element: 'BusinessPartner'
    }
  ]
  CustomerId;
}
```

## 10. Quick View

```cds
@UI.lineItem: [{
  position: 20,
  type: #AS_FIELDGROUP,
  qualifier: 'QuickView'
}]
CustomerId;

@UI.fieldGroup: [
  {
    qualifier: 'QuickView',
    label: '고객 정보',
    type: #AS_CONTACT,
    value: '_Customer'
  }
]
annotate view ZC_ORDER with { }
```

## 11. Rating & Progress

### Rating Indicator
```cds
@UI.dataPoint: {
  title: '평점',
  visualization: #RATING,
  targetValue: 5
}
Rating;
```

### Progress Indicator
```cds
@UI.dataPoint: {
  title: '진행률',
  visualization: #PROGRESS,
  targetValue: 100
}
CompletionPercentage;
```

## 12. Placeholder Text

```cds
@UI.placeholder: '값을 입력하세요'
InputField;
```

## 13. Importance Levels

```cds
importance: #HIGH    " Always visible
importance: #MEDIUM  " Visible in standard view
importance: #LOW     " Hidden by default, user can show
```

## 14. Complete Metadata Extension Example

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '주문',
    typeNamePlural: '주문 목록',
    title: {
      type: #STANDARD,
      value: 'OrderId'
    },
    description: {
      type: #STANDARD,
      value: 'CustomerName'
    }
  },
  presentationVariant: [{
    sortOrder: [{
      by: 'OrderDate',
      direction: #DESC
    }],
    visualizations: [{
      type: #AS_LINEITEM
    }]
  }]
}
annotate view ZC_ORDER with
{
  // Selection fields
  @UI.selectionField: [{ position: 10 }]
  @Consumption.valueHelpDefinition: [{ entity: { name: 'ZI_CUSTOMER_VH', element: 'CustomerId' } }]
  CustomerId;

  @UI.selectionField: [{ position: 20 }]
  OrderDate;

  @UI.selectionField: [{ position: 30 }]
  Status;

  // Line items
  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  @UI.identification: [{ position: 10 }]
  OrderId;

  @UI.lineItem: [{
    position: 20,
    importance: #HIGH,
    criticality: 'StatusCriticality',
    criticalityRepresentation: #WITH_ICON
  }]
  @UI.identification: [{ position: 20 }]
  Status;

  @UI.lineItem: [{ position: 30, importance: #MEDIUM }]
  @UI.dataField: [{ position: 30 }]
  TotalAmount;

  // Facets
  @UI.facet: [
    {
      id: 'BasicInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    },
    {
      id: 'Items',
      purpose: #STANDARD,
      type: #LINEITEM_REFERENCE,
      label: '주문 항목',
      targetElement: '_Items',
      position: 20
    }
  ]
}
```

## Important Notes

- Test annotations in Fiori Elements App Preview
- Use criticality for visual feedback
- Provide value helps for better UX
- Group related fields with facets
- Use charts for analytical insights
- Follow consistent naming patterns
- Always provide Korean labels

## Reference

Based on: `abap-platform-fiori-feature-showcase` project
