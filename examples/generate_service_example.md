# Generate Service Definition and Binding Example

This example demonstrates how to use the `generate_service_definition` and `generate_service_binding` MCP tools to create SAP RAP Service Definitions and Service Bindings.

## Prerequisites

Before using these tools, you should have:
1. Generated CDS views using `generate_cds_views` tool
2. The CDS view output containing view metadata

## Example 1: Generate Service Definition

### Input

```json
{
  "cds_views": [
    {
      "view_name": "ZC_PRODUCT",
      "view_type": "consumption",
      "code": "@EndUserText.label: 'Product'\n@AccessControl.authorizationCheck: #CHECK\n...",
      "fields": [
        {
          "name": "ProductId",
          "data_type": "abap.char(10)",
          "is_key": true,
          "description": "Product ID"
        },
        {
          "name": "ProductName",
          "data_type": "abap.char(100)",
          "is_key": false,
          "description": "Product Name"
        },
        {
          "name": "Price",
          "data_type": "abap.curr(15,2)",
          "is_key": false,
          "description": "Price"
        }
      ],
      "associations": [
        {
          "name": "_Category",
          "target_entity": "ZI_CATEGORY",
          "cardinality": "[0..1]"
        }
      ]
    }
  ],
  "expose_associations": true
}
```

### Output

```json
{
  "status": "success",
  "service_definition": {
    "name": "Z_UI_PRODUCT_O4",
    "code": "@EndUserText.label: 'Product Service'\ndefine service Z_UI_PRODUCT_O4 {\n  expose ZC_PRODUCT as Product;\n  expose ZI_CATEGORY as Category;\n}",
    "entities": [
      {
        "view_name": "ZC_PRODUCT",
        "alias": "Product",
        "description": "Product"
      }
    ],
    "associations": [
      {
        "view_name": "ZI_CATEGORY",
        "alias": "Category",
        "description": ""
      }
    ],
    "description": "Product Service",
    "expose_associations": true
  },
  "summary": {
    "service_name": "Z_UI_PRODUCT_O4",
    "description": "Product Service",
    "total_entities": 1,
    "total_associations": 1,
    "entity_names": ["ZC_PRODUCT"],
    "expose_associations": true
  }
}
```

## Example 2: Generate Service Definition with Custom Name

### Input

```json
{
  "cds_views": [
    {
      "view_name": "ZC_COMMONCODE",
      "view_type": "consumption",
      "fields": [
        {
          "name": "CodeGroupId",
          "data_type": "abap.char(10)",
          "is_key": true
        },
        {
          "name": "CodeId",
          "data_type": "abap.char(10)",
          "is_key": true
        }
      ],
      "associations": []
    }
  ],
  "service_name": "Z_API_COMMONCODE_O4",
  "expose_associations": false,
  "description": "Common Code Management API"
}
```

### Output

```json
{
  "status": "success",
  "service_definition": {
    "name": "Z_API_COMMONCODE_O4",
    "code": "@EndUserText.label: 'Common Code Management API'\ndefine service Z_API_COMMONCODE_O4 {\n  expose ZC_COMMONCODE as CommonCode;\n}",
    "entities": [
      {
        "view_name": "ZC_COMMONCODE",
        "alias": "CommonCode",
        "description": ""
      }
    ],
    "associations": [],
    "description": "Common Code Management API",
    "expose_associations": false
  },
  "summary": {
    "service_name": "Z_API_COMMONCODE_O4",
    "description": "Common Code Management API",
    "total_entities": 1,
    "total_associations": 0,
    "entity_names": ["ZC_COMMONCODE"],
    "expose_associations": false
  }
}
```

## Example 3: Generate Service Binding (OData V4 UI)

### Input

```json
{
  "service_definition": {
    "name": "Z_UI_PRODUCT_O4",
    "code": "@EndUserText.label: 'Product Service'\ndefine service Z_UI_PRODUCT_O4 {\n  expose ZC_PRODUCT as Product;\n}",
    "entities": [
      {
        "view_name": "ZC_PRODUCT",
        "alias": "Product"
      }
    ]
  },
  "binding_type": "odata_v4_ui",
  "app_type": "list_report"
}
```

### Output

```json
{
  "status": "success",
  "service_binding": {
    "name": "Z_UI_PRODUCT_O4",
    "code": "@EndUserText.label: 'List Report - OData V4 UI Binding'\ndefine service binding Z_UI_PRODUCT_O4 {\n  service: Z_UI_PRODUCT_O4;\n  binding type: ODATA_V4_UI;\n  app type: LIST_REPORT;\n}",
    "service_name": "Z_UI_PRODUCT_O4",
    "binding_type": "odata_v4_ui",
    "app_type": "list_report",
    "description": "List Report - OData V4 UI Binding"
  },
  "summary": {
    "binding_name": "Z_UI_PRODUCT_O4",
    "service_name": "Z_UI_PRODUCT_O4",
    "binding_type": "odata_v4_ui",
    "app_type": "list_report",
    "description": "List Report - OData V4 UI Binding"
  }
}
```

## Example 4: Generate Service Binding (OData V2 Web API)

### Input

```json
{
  "service_definition": {
    "name": "Z_UI_PRODUCT_O4",
    "code": "@EndUserText.label: 'Product Service'\ndefine service Z_UI_PRODUCT_O4 {\n  expose ZC_PRODUCT as Product;\n}",
    "entities": [
      {
        "view_name": "ZC_PRODUCT",
        "alias": "Product"
      }
    ]
  },
  "binding_type": "odata_v2_web_api",
  "app_type": null,
  "binding_name": "Z_API_PRODUCT_O2",
  "description": "Product Web API V2"
}
```

### Output

```json
{
  "status": "success",
  "service_binding": {
    "name": "Z_API_PRODUCT_O2",
    "code": "@EndUserText.label: 'Product Web API V2'\ndefine service binding Z_API_PRODUCT_O2 {\n  service: Z_UI_PRODUCT_O4;\n  binding type: ODATA_V2_WEB_API;\n}",
    "service_name": "Z_UI_PRODUCT_O4",
    "binding_type": "odata_v2_web_api",
    "app_type": null,
    "description": "Product Web API V2"
  },
  "summary": {
    "binding_name": "Z_API_PRODUCT_O2",
    "service_name": "Z_UI_PRODUCT_O4",
    "binding_type": "odata_v2_web_api",
    "app_type": null,
    "description": "Product Web API V2"
  }
}
```

## Example 5: Complete Workflow

Here's a complete workflow from table design to service binding:

### Step 1: Generate Table Design

```json
{
  "requirements": "Product management system with product ID, name, price, and category"
}
```

### Step 2: Generate CDS Views

```json
{
  "table_design": { /* output from step 1 */ },
  "view_type": "both",
  "include_ui_annotations": true
}
```

### Step 3: Generate Service Definition

```json
{
  "cds_views": [ /* consumption view from step 2 */ ],
  "expose_associations": true
}
```

### Step 4: Generate Service Binding

```json
{
  "service_definition": { /* output from step 3 */ },
  "binding_type": "odata_v4_ui",
  "app_type": "list_report"
}
```

## Binding Types

### UI Bindings (for Fiori Apps)

- **odata_v2_ui**: OData V2 protocol for Fiori UI applications
- **odata_v4_ui**: OData V4 protocol for Fiori UI applications (recommended)

### Web API Bindings (for Integration)

- **odata_v2_web_api**: OData V2 protocol for external API consumption
- **odata_v4_web_api**: OData V4 protocol for external API consumption

## App Types (UI Bindings Only)

- **list_report**: Fiori List Report application (default)
- **object_page**: Fiori Object Page application
- **freestyle**: Freestyle Fiori application

## Best Practices

1. **Service Naming**: Use descriptive names with proper prefixes
   - UI Services: `Z_UI_<ENTITY>_O4`
   - API Services: `Z_API_<ENTITY>_O4`

2. **Entity Aliases**: Keep aliases simple and meaningful
   - Remove technical prefixes (ZI_, ZC_)
   - Use PascalCase for readability

3. **Association Exposure**: 
   - Set `expose_associations: true` for UI services
   - Set `expose_associations: false` for minimal API services

4. **Binding Types**:
   - Use OData V4 for new developments
   - Use OData V2 only for legacy compatibility

5. **App Types**:
   - List Report: For searchable lists with filters
   - Object Page: For detailed single-object views
   - Freestyle: For custom UI requirements

## Error Handling

### Validation Errors

```json
{
  "status": "error",
  "service_definition": {},
  "summary": {},
  "error": "Validation error: cds_views cannot be empty"
}
```

### Generation Errors

```json
{
  "status": "error",
  "service_definition": {},
  "summary": {},
  "error": "Service definition generation failed: Invalid view structure"
}
```

## Notes

- Service definitions are automatically formatted with proper indentation
- Entity aliases are generated by removing ZI_/ZC_ prefixes
- Associations are automatically detected and can be exposed
- Binding types are validated against SAP standards
- App types are only applicable for UI bindings
