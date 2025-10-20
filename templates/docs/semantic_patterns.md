# Semantic Patterns in CDS View Templates

## Overview

This document describes the semantic annotation patterns supported in the CDS view templates (`interface_view.cds.j2` and `root_view.cds.j2`). These patterns are based on the SAP Fiori Feature Showcase and enable rich UI functionality for communication fields, images, and timezone handling.

**Supported Templates**:

- `templates/cds/interface_view.cds.j2`
- `templates/cds/root_view.cds.j2`

**Reference**: SAP Fiori Feature Showcase - `/DMO/FSA_I_Root`, `/DMO/FSA_R_RootTP`

---

## Supported Semantic Patterns

### 1. Image URL (`@Semantics.imageUrl`)

**Purpose**: Display an image from a URL field in the UI.

**Use Case**: Profile pictures, product images, logos, etc.

**Field Configuration**:

```json
{
  "source_name": "profile_image_url",
  "cds_name": "ProfileImageUrl",
  "is_key": false,
  "data_type": "CHAR",
  "length": 255,
  "description": "Profile Image URL",
  "semantics_image_url": true
}
```

**Generated CDS**:

```cds
@Semantics.imageUrl: true
profile_image_url as ProfileImageUrl
```

**UI Behavior**:

- Renders as an image in List Report and Object Page
- Supports standard image formats (JPEG, PNG, GIF, SVG)
- Can be used in header images or field groups

---

### 2. Email Address (`@Semantics.eMail.address`)

**Purpose**: Render email fields as clickable mailto links.

**Use Case**: Contact emails, support addresses, notification emails.

**Field Configuration**:

```json
{
  "source_name": "email",
  "cds_name": "Email",
  "is_key": false,
  "data_type": "CHAR",
  "length": 255,
  "description": "Email Address",
  "semantics_email": true
}
```

**Generated CDS**:

```cds
@Semantics.eMail.address: true
email as Email
```

**UI Behavior**:

- Renders as a clickable email link
- Opens default email client when clicked
- Validates email format

---

### 3. Telephone Number (`@Semantics.telephone.type`)

**Purpose**: Render telephone fields as clickable tel links with type indicators.

**Use Case**: Contact phone numbers, support hotlines, emergency contacts.

**Supported Types**:

- `#CELL` - Mobile/Cell phone
- `#WORK` - Work phone
- `#HOME` - Home phone
- `#FAX` - Fax number
- `#PREF` - Preferred contact number

**Field Configuration (Single Type)**:

```json
{
  "source_name": "telephone",
  "cds_name": "Telephone",
  "is_key": false,
  "data_type": "CHAR",
  "length": 30,
  "description": "Mobile Phone",
  "semantics_telephone": {
    "types": ["CELL"]
  }
}
```

**Generated CDS**:

```cds
@Semantics.telephone.type: [#CELL]
telephone as Telephone
```

**Field Configuration (Multiple Types)**:

```json
{
  "source_name": "phone",
  "cds_name": "Phone",
  "is_key": false,
  "data_type": "CHAR",
  "length": 30,
  "description": "Primary Phone",
  "semantics_telephone": {
    "types": ["CELL", "PREF"]
  }
}
```

**Generated CDS**:

```cds
@Semantics.telephone.type: [#CELL, #PREF]
phone as Phone
```

**UI Behavior**:

- Renders as a clickable phone link
- Opens phone dialer on mobile devices
- Shows type indicator icon in UI

---

### 4. Timezone (`@Semantics.timeZone`)

**Purpose**: Mark a field as containing timezone information.

**Use Case**: User timezone preferences, event timezones, scheduling.

**Field Configuration**:

```json
{
  "source_name": "timezone",
  "cds_name": "Timezone",
  "is_key": false,
  "data_type": "CHAR",
  "length": 40,
  "description": "User Timezone",
  "semantics_timezone": true
}
```

**Generated CDS**:

```cds
@Semantics.timeZone: true
timezone as Timezone
```

**Typical Usage**:

- Store IANA timezone identifiers (e.g., "America/New_York", "Europe/Berlin")
- Can be used with value help to I_TimeZone
- Enables automatic timezone conversion in UI

---

### 5. Timezone Reference (`@Semantics.timeZoneReference`)

**Purpose**: Link a timestamp field to a timezone field for automatic conversion.

**Use Case**: Display timestamps in user's local timezone, event scheduling.

**Field Configuration**:

```json
{
  "source_name": "last_contact_time",
  "cds_name": "LastContactTime",
  "is_key": false,
  "data_type": "TIMESTAMPL",
  "description": "Last Contact Timestamp",
  "semantics_timezone_reference": {
    "field": "Timezone"
  }
}
```

**Generated CDS**:

```cds
@Semantics.timeZoneReference: 'Timezone'
last_contact_time as LastContactTime
```

**Requirements**:

- The referenced timezone field must exist in the same view
- The referenced field should have `@Semantics.timeZone: true`
- The timestamp field should be of type TIMESTAMPL or similar

**UI Behavior**:

- Automatically converts timestamp to the specified timezone
- Displays timezone-aware date/time in UI
- Handles daylight saving time transitions

---

## Complete Example

### Context JSON

```json
{
  "entity": {
    "view_name": "ZI_CONTACT",
    "description": "Contact Interface View",
    "table_name": "zcontact",
    "fields": [
      {
        "source_name": "contact_id",
        "cds_name": "ContactID",
        "is_key": true,
        "data_type": "CHAR",
        "length": 10
      },
      {
        "source_name": "name",
        "cds_name": "Name",
        "is_key": false,
        "data_type": "CHAR",
        "length": 100
      },
      {
        "source_name": "email",
        "cds_name": "Email",
        "is_key": false,
        "data_type": "CHAR",
        "length": 255,
        "semantics_email": true
      },
      {
        "source_name": "mobile_phone",
        "cds_name": "MobilePhone",
        "is_key": false,
        "data_type": "CHAR",
        "length": 30,
        "semantics_telephone": {
          "types": ["CELL", "PREF"]
        }
      },
      {
        "source_name": "work_phone",
        "cds_name": "WorkPhone",
        "is_key": false,
        "data_type": "CHAR",
        "length": 30,
        "semantics_telephone": {
          "types": ["WORK"]
        }
      },
      {
        "source_name": "profile_image_url",
        "cds_name": "ProfileImageUrl",
        "is_key": false,
        "data_type": "CHAR",
        "length": 255,
        "semantics_image_url": true
      },
      {
        "source_name": "timezone",
        "cds_name": "Timezone",
        "is_key": false,
        "data_type": "CHAR",
        "length": 40,
        "semantics_timezone": true,
        "consumption_value_help": {
          "entity": "I_TimeZone",
          "element": "TimeZoneID"
        }
      },
      {
        "source_name": "last_login",
        "cds_name": "LastLogin",
        "is_key": false,
        "data_type": "TIMESTAMPL",
        "semantics_timezone_reference": {
          "field": "Timezone"
        }
      }
    ]
  }
}
```

### Generated CDS View

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Contact Interface View'
define root view entity ZI_CONTACT
  as select from zcontact
{
  key contact_id as ContactID,

  name as Name,

  @Semantics.eMail.address: true
  email as Email,

  @Semantics.telephone.type: [#CELL, #PREF]
  mobile_phone as MobilePhone,

  @Semantics.telephone.type: [#WORK]
  work_phone as WorkPhone,

  @Semantics.imageUrl: true
  profile_image_url as ProfileImageUrl,

  @Consumption.valueHelpDefinition: [{ entity: { name: 'I_TimeZone', element: 'TimeZoneID' } }]
  @Semantics.timeZone: true
  timezone as Timezone,

  @Semantics.timeZoneReference: 'Timezone'
  last_login as LastLogin
}
```

---

## Pattern Combinations

### Email with Value Help

```json
{
  "source_name": "email",
  "cds_name": "Email",
  "semantics_email": true,
  "consumption_value_help": {
    "entity": "ZI_EMAIL_VH",
    "element": "Email"
  }
}
```

### Timezone with Timestamp

Always define both fields together:

```json
{
  "fields": [
    {
      "source_name": "timezone",
      "cds_name": "Timezone",
      "semantics_timezone": true,
      "consumption_value_help": {
        "entity": "I_TimeZone",
        "element": "TimeZoneID"
      }
    },
    {
      "source_name": "event_time",
      "cds_name": "EventTime",
      "data_type": "TIMESTAMPL",
      "semantics_timezone_reference": {
        "field": "Timezone"
      }
    }
  ]
}
```

### Multiple Phone Numbers

```json
{
  "fields": [
    {
      "source_name": "mobile",
      "cds_name": "Mobile",
      "semantics_telephone": {
        "types": ["CELL"]
      }
    },
    {
      "source_name": "work_phone",
      "cds_name": "WorkPhone",
      "semantics_telephone": {
        "types": ["WORK"]
      }
    },
    {
      "source_name": "home_phone",
      "cds_name": "HomePhone",
      "semantics_telephone": {
        "types": ["HOME"]
      }
    },
    {
      "source_name": "fax",
      "cds_name": "Fax",
      "semantics_telephone": {
        "types": ["FAX"]
      }
    }
  ]
}
```

---

## Best Practices

### 1. Email Fields

- Always validate email format in behavior validations
- Consider adding value help for frequently used email domains
- Use appropriate field length (255 characters recommended)

### 2. Telephone Fields

- Store phone numbers in international format (E.164)
- Use appropriate type indicators for context
- Consider multiple phone fields for different purposes
- Add validation for phone number format

### 3. Image URLs

- Validate URL format and accessibility
- Consider security implications of external URLs
- Provide default/placeholder images for missing URLs
- Support both absolute and relative URLs

### 4. Timezone Handling

- Always use IANA timezone identifiers
- Provide value help to I_TimeZone for user selection
- Link all relevant timestamps to timezone fields
- Consider user's default timezone in determinations

### 5. Field Naming

- Use descriptive field names (e.g., `ProfileImageUrl` not just `Image`)
- Follow SAP naming conventions (PascalCase for CDS fields)
- Include type in name for multiple similar fields (e.g., `MobilePhone`, `WorkPhone`)

---

## Testing

### Test File

See: `tests/test_semantic_patterns.py`

### Test Context

See: `tests/fixtures/template_contexts/semantic_patterns_context.json`

### Running Tests

```bash
python tests/test_semantic_patterns.py
```

---

## References

- **SAP Fiori Feature Showcase**: https://github.com/SAP-samples/abap-platform-fiori-feature-showcase
- **Fiori Patterns Document**: `templates/docs/fiori_feature_showcase_patterns.md`
- **SAP Help - Semantic Annotations**: https://help.sap.com/docs/SAP_NETWEAVER_AS_ABAP_FOR_SOH_740/cc0c305d2fab47bd808adcad3ca7ee9d/630ce9b386b84e80ba6b8f18a85a4211.html

---

**Document Created**: 2025-10-20  
**Last Updated**: 2025-10-20  
**Author**: Kiro AI Assistant
