# Semantic Patterns Example

This example demonstrates how to use semantic annotations in CDS view templates to create rich UI experiences for communication fields, images, and timezone handling.

## Scenario

We're building a Contact Management application with the following requirements:

1. Display contact profile images
2. Enable clickable email links
3. Support multiple phone numbers (mobile, work, home)
4. Handle timezone-aware timestamps for last contact time
5. Show user's preferred timezone

## Step 1: Define the Database Table

```abap
@EndUserText.label : 'Contact Table'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zcontact {
  key client         : abap.clnt not null;
  key contact_id     : abap.char(10) not null;
  name               : abap.char(100);
  email              : abap.char(255);
  mobile_phone       : abap.char(30);
  work_phone         : abap.char(30);
  home_phone         : abap.char(30);
  profile_image_url  : abap.char(255);
  timezone           : abap.char(40);
  last_contact_time  : abap.dec(21,7);
  created_by         : abp_creation_user;
  created_at         : abp_creation_tstmpl;
  local_last_changed_by : abp_locinst_lastchange_user;
  local_last_changed_at : abp_locinst_lastchange_tstmpl;
  last_changed_at    : abp_lastchange_tstmpl;
}
```

## Step 2: Create Context JSON for Interface View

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
        "length": 10,
        "description": "Contact ID"
      },
      {
        "source_name": "name",
        "cds_name": "Name",
        "is_key": false,
        "data_type": "CHAR",
        "length": 100,
        "description": "Contact Name"
      },
      {
        "source_name": "email",
        "cds_name": "Email",
        "is_key": false,
        "data_type": "CHAR",
        "length": 255,
        "description": "Email Address",
        "semantics_email": true
      },
      {
        "source_name": "mobile_phone",
        "cds_name": "MobilePhone",
        "is_key": false,
        "data_type": "CHAR",
        "length": 30,
        "description": "Mobile Phone",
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
        "description": "Work Phone",
        "semantics_telephone": {
          "types": ["WORK"]
        }
      },
      {
        "source_name": "home_phone",
        "cds_name": "HomePhone",
        "is_key": false,
        "data_type": "CHAR",
        "length": 30,
        "description": "Home Phone",
        "semantics_telephone": {
          "types": ["HOME"]
        }
      },
      {
        "source_name": "profile_image_url",
        "cds_name": "ProfileImageUrl",
        "is_key": false,
        "data_type": "CHAR",
        "length": 255,
        "description": "Profile Image URL",
        "semantics_image_url": true
      },
      {
        "source_name": "timezone",
        "cds_name": "Timezone",
        "is_key": false,
        "data_type": "CHAR",
        "length": 40,
        "description": "User Timezone",
        "semantics_timezone": true,
        "consumption_value_help": {
          "entity": "I_TimeZone",
          "element": "TimeZoneID",
          "use_for_validation": true
        }
      },
      {
        "source_name": "last_contact_time",
        "cds_name": "LastContactTime",
        "is_key": false,
        "data_type": "TIMESTAMPL",
        "description": "Last Contact Time",
        "semantics_timezone_reference": {
          "field": "Timezone"
        }
      }
    ],
    "associations": []
  }
}
```

## Step 3: Generate Interface View

Using the `interface_view.cds.j2` template with the above context generates:

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Contact Interface View'
define root view entity ZI_CONTACT
  as select from zcontact
{
  key contact_id as ContactID, // Contact ID

  name as Name, // Contact Name

  @Semantics.eMail.address: true
  email as Email, // Email Address

  @Semantics.telephone.type: [#CELL, #PREF]
  mobile_phone as MobilePhone, // Mobile Phone

  @Semantics.telephone.type: [#WORK]
  work_phone as WorkPhone, // Work Phone

  @Semantics.telephone.type: [#HOME]
  home_phone as HomePhone, // Home Phone

  @Semantics.imageUrl: true
  profile_image_url as ProfileImageUrl, // Profile Image URL

  @Consumption.valueHelpDefinition: [{ entity: { name: 'I_TimeZone', element: 'TimeZoneID' },
                                       useForValidation: true }]
  @Semantics.timeZone: true
  timezone as Timezone, // User Timezone

  @Semantics.timeZoneReference: 'Timezone'
  last_contact_time as LastContactTime // Last Contact Time
}
```

## Step 4: Create Root View

For the root view, use the same context but change the view name:

```json
{
  "entity": {
    "view_name": "ZR_CONTACT",
    "description": "Contact Root View",
    "table_name": "zcontact",
    "vdm_type": "TRANSACTIONAL",
    "fields": [
      // ... same fields as interface view
    ]
  }
}
```

This generates:

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Contact Root View'
@VDM.viewType: #TRANSACTIONAL

define root view entity ZR_CONTACT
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

  @Semantics.telephone.type: [#HOME]
  home_phone as HomePhone,

  @Semantics.imageUrl: true
  profile_image_url as ProfileImageUrl,

  @Consumption.valueHelpDefinition: [{ entity: { name: 'I_TimeZone', element: 'TimeZoneID' },
                                       useForValidation: true }]
  @Semantics.timeZone: true
  timezone as Timezone,

  @Semantics.timeZoneReference: 'Timezone'
  last_contact_time as LastContactTime,

  // ABP Standard Fields
  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,
  @Semantics.user.lastChangedBy: true
  local_last_changed_by as LocalLastChangedBy,
  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt,
  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt
}
```

## Step 5: UI Behavior

### Email Field

- Renders as: `john.doe@example.com` (clickable link)
- Click behavior: Opens default email client with "To: john.doe@example.com"

### Phone Fields

- Mobile: `+1-555-0123` (with mobile icon, clickable)
- Work: `+1-555-0456` (with work phone icon, clickable)
- Home: `+1-555-0789` (with home phone icon, clickable)
- Click behavior: Opens phone dialer on mobile devices

### Profile Image

- Renders as: Image thumbnail in list, full image in object page header
- Supports: JPEG, PNG, GIF, SVG formats
- Fallback: Default avatar if URL is empty or invalid

### Timezone & Timestamp

- Timezone field: Dropdown with value help showing all IANA timezones
- Last Contact Time: Automatically converted to user's selected timezone
- Display: "2025-10-20 14:30:00 America/New_York"

## Step 6: Add UI Annotations (Consumption View)

For the consumption view, add UI annotations to control field display:

```json
{
  "entity": {
    "view_name": "ZC_CONTACT",
    "description": "Contact Consumption View",
    "interface_view": "ZR_CONTACT",
    "fields": [
      {
        "cds_name": "ContactID",
        "ui_line_item": {
          "position": 10,
          "importance": "HIGH"
        },
        "ui_identification": {
          "position": 10
        }
      },
      {
        "cds_name": "ProfileImageUrl",
        "ui_line_item": {
          "position": 20,
          "importance": "HIGH"
        },
        "ui_header_info": {
          "image_url": true
        }
      },
      {
        "cds_name": "Name",
        "ui_line_item": {
          "position": 30,
          "importance": "HIGH"
        },
        "ui_identification": {
          "position": 20
        }
      },
      {
        "cds_name": "Email",
        "ui_line_item": {
          "position": 40,
          "importance": "MEDIUM"
        },
        "ui_field_group": {
          "group": "ContactInfo",
          "position": 10
        }
      },
      {
        "cds_name": "MobilePhone",
        "ui_field_group": {
          "group": "ContactInfo",
          "position": 20
        }
      },
      {
        "cds_name": "WorkPhone",
        "ui_field_group": {
          "group": "ContactInfo",
          "position": 30
        }
      },
      {
        "cds_name": "Timezone",
        "ui_field_group": {
          "group": "Preferences",
          "position": 10
        }
      },
      {
        "cds_name": "LastContactTime",
        "ui_line_item": {
          "position": 50,
          "importance": "LOW"
        },
        "ui_field_group": {
          "group": "Timestamps",
          "position": 10
        }
      }
    ]
  }
}
```

## Step 7: Testing

### Test Data

```sql
INSERT INTO zcontact VALUES (
  '001',                                    -- client
  'CONT001',                                -- contact_id
  'John Doe',                               -- name
  'john.doe@example.com',                   -- email
  '+1-555-0123',                            -- mobile_phone
  '+1-555-0456',                            -- work_phone
  '+1-555-0789',                            -- home_phone
  'https://example.com/images/john.jpg',    -- profile_image_url
  'America/New_York',                       -- timezone
  '20251020143000.0000000',                 -- last_contact_time
  'SYSTEM',                                 -- created_by
  '20251020120000.0000000',                 -- created_at
  'SYSTEM',                                 -- local_last_changed_by
  '20251020120000.0000000',                 -- local_last_changed_at
  '20251020120000.0000000'                  -- last_changed_at
);
```

### Expected UI Rendering

**List Report**:

```
┌──────────┬────────────┬──────────┬─────────────────────────┬──────────────────────┐
│ ID       │ Image      │ Name     │ Email                   │ Last Contact         │
├──────────┼────────────┼──────────┼─────────────────────────┼──────────────────────┤
│ CONT001  │ [📷]       │ John Doe │ 📧 john.doe@example.com │ 2025-10-20 14:30:00  │
└──────────┴────────────┴──────────┴─────────────────────────┴──────────────────────┘
```

**Object Page Header**:

```
┌─────────────────────────────────────────────────────────────┐
│  [Profile Image]                                            │
│                                                             │
│  John Doe                                                   │
│  Contact ID: CONT001                                        │
└─────────────────────────────────────────────────────────────┘
```

**Contact Info Section**:

```
Contact Information
├─ Email:        📧 john.doe@example.com (clickable)
├─ Mobile:       📱 +1-555-0123 (clickable)
├─ Work Phone:   ☎️ +1-555-0456 (clickable)
└─ Home Phone:   🏠 +1-555-0789 (clickable)
```

**Preferences Section**:

```
Preferences
└─ Timezone:     America/New_York [🔽 dropdown]
```

**Timestamps Section**:

```
Timestamps
└─ Last Contact: 2025-10-20 14:30:00 (America/New_York)
```

## Benefits

1. **Enhanced User Experience**

   - Clickable email and phone links
   - Visual profile images
   - Timezone-aware timestamps

2. **Mobile-Friendly**

   - Phone links open native dialer
   - Email links open native email app
   - Responsive image display

3. **Data Validation**

   - Email format validation
   - Phone number format validation
   - Timezone validation via value help

4. **Internationalization**
   - Automatic timezone conversion
   - Localized date/time display
   - Support for international phone formats

## Related Examples

- **Value Help Patterns**: `examples/advanced_value_help_example.md`
- **Large Object Patterns**: See consumption view template documentation
- **UI Annotations**: See Fiori Feature Showcase patterns

## References

- **Template Documentation**: `templates/docs/semantic_patterns.md`
- **Test File**: `tests/test_semantic_patterns.py`
- **Test Context**: `tests/fixtures/template_contexts/semantic_patterns_context.json`
- **SAP Fiori Feature Showcase**: https://github.com/SAP-samples/abap-platform-fiori-feature-showcase

---

**Created**: 2025-10-20  
**Author**: Kiro AI Assistant
