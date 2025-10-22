---
name: SAP OData Streams (Large Objects)
description: Enable handling of large objects (LOBs/OData streams) for file upload/download in SAP Fiori apps. Use when implementing attachment or image upload features.
---

# SAP OData Streams (Large Objects) Skill

This skill helps implement OData stream handling for file attachments based on official RAP100 workshop Exercise 2.

## When to Use

- User asks to add file upload/download functionality
- User wants to enable image attachments
- User mentions "OData streams" or "large objects"
- User requests attachment or document management features

## Overview

**OData Streams** allow handling of large binary objects (LOBs) such as:
- Images (PNG, JPEG, GIF)
- PDFs
- Office documents
- Any binary file

## Implementation Steps (Based on RAP100)

### Step 1: Database Table Fields

Add three fields to your table:

```abap
define table ztable {
  key id : abap.char(10);

  // Stream fields
  attachment : /dmo/attachment;    // Binary data (rawstring)
  mime_type  : /dmo/mime_type;     // Content type
  file_name  : /dmo/filename;      // File name

  // other fields...
}
```

**Field Types:**
- **Attachment**: Binary data storage (e.g., `abap.rawstring` or `/dmo/attachment`)
- **MimeType**: Content type indicator (e.g., `abap.char(128)` or `/dmo/mime_type`)
- **FileName**: File name storage (e.g., `abap.char(256)` or `/dmo/filename`)

### Step 2: CDS View Annotations (Interface View)

Annotate the fields with semantic annotations in your Interface View (ZI_*):

```cds
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Travel Interface View'
@VDM.viewType:#BASIC

define view entity ZI_TRAVEL
  as select from ztravel
{
  key travel_id as TravelID,

      description as Description,

      // Stream field annotations
      @Semantics.mimeType: true
      mime_type as MimeType,

      @Semantics.largeObject: {
        mimeType: 'MimeType',          // Field name (case-sensitive!)
        fileName: 'FileName',          // Field name (case-sensitive!)
        acceptableMimeTypes: ['image/png', 'image/jpeg'],
        contentDispositionPreference: #ATTACHMENT
      }
      attachment as Attachment,

      file_name as FileName
}
```

**Important Annotations:**

#### @Semantics.mimeType
```cds
@Semantics.mimeType: true
mime_type as MimeType;
```
Marks the field as a MIME type indicator.

#### @Semantics.largeObject
```cds
@Semantics.largeObject: {
  mimeType: 'MimeType',                               // MUST match field name exactly (case-sensitive!)
  fileName: 'FileName',                               // MUST match field name exactly (case-sensitive!)
  acceptableMimeTypes: ['image/png', 'image/jpeg'],  // Allowed file types
  contentDispositionPreference: #ATTACHMENT          // or #INLINE
}
attachment as Attachment;
```

**Parameters:**
- **mimeType**: Name of the field containing MIME type (⚠️ case-sensitive!)
- **fileName**: Name of the field containing file name (⚠️ case-sensitive!)
- **acceptableMimeTypes**: Array of allowed MIME types
  - `['image/png', 'image/jpeg']` - Images only
  - `['application/pdf']` - PDFs only
  - `['*']` - All types (use with caution!)
- **contentDispositionPreference**:
  - `#ATTACHMENT` - Download and save locally
  - `#INLINE` - Display in browser (for images, PDFs)

### Step 3: Root View (ZR_*)

Simply expose the fields from Interface View:

```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Travel Root View'

define root view entity ZR_TRAVEL
  as select from ZI_TRAVEL
{
  key TravelID,

      Description,

      // Stream fields
      Attachment,
      MimeType,
      FileName
}
```

### Step 4: Consumption View (ZC_*)

Project the fields as-is:

```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Travel Consumption View'
@Metadata.allowExtensions: true

define view entity ZC_TRAVEL
  as projection on ZR_TRAVEL
{
  key TravelID,

      Description,

      // Stream fields
      Attachment,
      MimeType,
      FileName
}
```

### Step 5: Metadata Extension (UI Annotations)

Configure UI display in Metadata Extension:

```cds
@Metadata.layer: #CORE
annotate view ZC_TRAVEL with
{
  // Attachment - Show on object page only
  @UI.identification: [{ position: 110 }]
  @EndUserText.label: '첨부파일'
  Attachment;

  // Hide technical fields
  @UI.hidden: true
  MimeType;

  @UI.hidden: true
  FileName;
}
```

**UI Best Practices:**
- Show **Attachment** field on object page (not list report)
- **Hide** MimeType and FileName (technical fields)
- Use Korean label (e.g., '첨부파일', '이미지')

### Step 6: Header Info (Optional - for Images)

Display uploaded image in object page header:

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
  imageUrl: 'Attachment'  // Show attachment as header image
}
annotate view ZC_TRAVEL with { }
```

## Complete Example (from RAP100)

### Database Table
```abap
@EndUserText.label : 'Travel data'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED

define table zrap100_atrav### {
  key client            : abap.clnt not null;
  key travel_id         : /dmo/travel_id not null;

      agency_id         : /dmo/agency_id;
      customer_id       : /dmo/customer_id;
      description       : /dmo/description;

      // Stream fields
      attachment        : /dmo/attachment;
      mime_type         : /dmo/mime_type;
      file_name         : /dmo/filename;

      // other fields...
}
```

### Interface View
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Travel Interface View'

define view entity ZI_TRAVELTP_###
  as select from zrap100_atrav###
  association [0..1] to /DMO/I_Agency as _Agency
    on $projection.AgencyID = _Agency.AgencyID
{
  key travel_id as TravelID,

      agency_id as AgencyID,
      customer_id as CustomerID,
      description as Description,

      @Semantics.mimeType: true
      mime_type as MimeType,

      @Semantics.largeObject: {
        mimeType: 'MimeType',
        fileName: 'FileName',
        acceptableMimeTypes: ['image/png', 'image/jpeg'],
        contentDispositionPreference: #ATTACHMENT
      }
      attachment as Attachment,

      file_name as FileName,

      // Associations
      _Agency
}
```

### Metadata Extension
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
  }
}

annotate view ZC_TRAVELTP_### with
{
  @UI.facet: [
    {
      id: 'Travel',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: 'Travel',
      position: 10
    }
  ]

  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }]
  }
  TravelID;

  @UI.identification: [{ position: 80 }]
  Description;

  @UI.identification: [{ position: 110 }]
  @EndUserText.label: '첨부파일'
  Attachment;

  @UI.hidden: true
  MimeType;

  @UI.hidden: true
  FileName;
}
```

## Supported MIME Types

### Images
```cds
acceptableMimeTypes: ['image/png', 'image/jpeg', 'image/gif', 'image/bmp']
```

### Documents
```cds
acceptableMimeTypes: [
  'application/pdf',
  'application/msword',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  'application/vnd.ms-excel',
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
]
```

### All Types (⚠️ Use with caution)
```cds
acceptableMimeTypes: ['*']
```

## Content Disposition

### #ATTACHMENT (Download)
```cds
contentDispositionPreference: #ATTACHMENT
```
- Browser prompts to download and save file
- Best for: Documents, PDFs, Office files

### #INLINE (Display in Browser)
```cds
contentDispositionPreference: #INLINE
```
- Browser displays file inline (if supported)
- Best for: Images, PDFs, Text files

## Common Issues and Solutions

### Issue 1: Field Name Case Sensitivity
**Problem:** Attachment not working
```cds
@Semantics.largeObject: {
  mimeType: 'mimetype',  // ❌ Wrong case
  fileName: 'filename'   // ❌ Wrong case
}
attachment as Attachment;
```

**Solution:** Match exact field name
```cds
@Semantics.largeObject: {
  mimeType: 'MimeType',  // ✅ Exact match
  fileName: 'FileName'   // ✅ Exact match
}
attachment as Attachment;
```

### Issue 2: Missing MimeType Annotation
**Problem:** Upload not working

**Solution:** Always annotate MimeType field
```cds
@Semantics.mimeType: true
mime_type as MimeType;
```

### Issue 3: File Size Limits
**Problem:** Large files fail to upload

**Solution:** Check database field size
```abap
attachment : /dmo/attachment;  // rawstring with sufficient size
```

## Testing in Fiori Elements

### Upload Test:
1. Navigate to object page
2. Click on Attachment field
3. Select file (PNG, JPEG within acceptableMimeTypes)
4. Upload completes
5. File icon or image preview appears

### Download Test:
1. Click uploaded attachment
2. File downloads or displays (based on contentDispositionPreference)

### Header Image Test (if configured):
1. Upload image
2. Image appears in object page header

## Best Practices

1. **Always hide technical fields** (MimeType, FileName)
2. **Use specific MIME types** instead of '*' for security
3. **Set appropriate contentDispositionPreference**:
   - Images → #INLINE (for preview)
   - Documents → #ATTACHMENT (for download)
4. **Field names are case-sensitive** in @Semantics.largeObject
5. **Show attachment on object page**, not list report
6. **Use Korean labels** for UI fields
7. **Consider database field size** for large files

## No Additional Behavior Code Required

Unlike other RAP features, OData streams **do not require**:
- ❌ Behavior pool implementation
- ❌ Special actions or determinations
- ❌ EML statements

The RAP framework handles upload/download automatically based on CDS annotations.

## Important Notes

- ⚠️ **Field name matching is case-sensitive!**
- ✅ Annotations go in **Interface View** (ZI_*), not Root or Consumption
- ✅ UI configuration goes in **Metadata Extension**
- ✅ Framework handles all upload/download logic automatically
- ✅ No behavior implementation needed
- ⚠️ Database field must be large enough for files
- ⚠️ Consider security: validate MIME types, file sizes

## Reference

Based on:
- `abap-platform-rap-workshops/rap1xx/rap100/exercises/ex02` (Enable OData Streams)
- SAP Help: [Working with Large Objects](https://help.sap.com/docs/BTP/923180ddb98240829d935862025004d6/10a3eb645b83413cbbebe4fc1d879a62.html)
