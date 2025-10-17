# SAP RAP Development Standards Guide

**Generated:** 2025-10-17 16:29:12

This comprehensive guide documents SAP RAP (RESTful ABAP Programming) development standards, patterns, and best practices. It combines insights from official SAP patterns, custom project implementations, and Fiori UI patterns to provide a complete reference for development teams.


## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Naming Conventions](#naming-conventions)
   - Entity Naming Conventions
   - View Type Naming
   - Field Naming Conventions
3. [Pattern Catalog](#pattern-catalog)
   - CDS View Patterns
   - Behavior Definition Patterns
   - UI Annotation Patterns
4. [Best Practices](#best-practices)
   - CDS View Development
   - Behavior Definition Development
   - UI Annotation Development
   - General Development Practices
5. [Anti-Patterns to Avoid](#anti-patterns-to-avoid)
6. [Implementation Guidelines](#implementation-guidelines)


## Executive Summary

This guide is based on analysis of official SAP RAP patterns.

### Analysis Summary

**Official SAP Patterns:**
- Total files analyzed: 112
- CDS views: 0
- Behavior definitions: 0

### Key Recommendations

- Follow SAP standard naming conventions (I_*, C_*, Z prefix for custom)
- Use PascalCase for entity and field names
- Separate UI concerns into consumption views and metadata extensions
- Implement proper authorization checks on all views
- Use managed behavior for standard CRUD operations


## Naming Conventions

### Entity Naming Conventions

**Recommended Standard:**

- **Interface Views:** Use `ZI_` prefix for custom interface views (e.g., `ZI_TravelData`)
- **Consumption Views:** Use `ZC_` prefix for custom consumption views (e.g., `ZC_TravelList`)
- **Projection Views:** Use `ZP_` prefix for custom projection views (e.g., `ZP_TravelDetails`)
- **Entity Names:** Use PascalCase after the prefix (e.g., `ZI_SalesOrder`, not `ZI_SALES_ORDER`)

### View Type Naming

**Guidelines:**

- Interface views (`I_*` or `ZI_*`) should be used for basic data access and business logic
- Consumption views (`C_*` or `ZC_*`) should be used for UI consumption with annotations
- Ensure view prefix matches the view's purpose and layer in the architecture

### Field Naming Conventions

**Recommended Standard:**

- Use **PascalCase** for all field names (e.g., `TravelID`, `CustomerName`, `TotalAmount`)
- Key fields should clearly indicate their purpose (e.g., `TravelID`, not just `ID`)
- Association fields should start with underscore (e.g., `_Customer`, `_Agency`)
- Avoid abbreviations unless they are well-known (e.g., `ID` is acceptable, but avoid `Cust` for `Customer`)


## Pattern Catalog

This catalog documents common patterns found in SAP RAP development, organized by artifact type.

### CDS View Patterns

### Behavior Definition Patterns

### UI Annotation Patterns


## Best Practices

These best practices are derived from official SAP RAP patterns and successful project implementations.

### CDS View Development

1. **Use Appropriate View Types**
   - Use interface views (`I_*`) for data access and business logic
   - Use consumption views (`C_*`) for UI-specific projections with annotations
   - Keep interface views free of UI-specific annotations

2. **Annotation Organization**
   - Place metadata annotations at the view level (e.g., `@EndUserText.label`)
   - Use `@AccessControl.authorizationCheck` for all views
   - Group related annotations together for readability

3. **Association Management**
   - Define associations in interface views and expose them in consumption views
   - Use meaningful aliases starting with underscore (e.g., `_Customer`, `_Product`)
   - Specify appropriate cardinality (`[0..1]`, `[1]`, `[0..*]`)
   - Always define ON conditions explicitly

4. **Field Selection**
   - Only expose fields that are needed by consumers
   - Use meaningful field aliases in PascalCase
   - Mark key fields explicitly with `key` keyword
   - Include associations in the projection list when needed

### Behavior Definition Development

1. **Choose Appropriate Behavior Type**
   - Use `managed` for standard CRUD operations with draft support
   - Use `unmanaged` only when you need full control over data persistence
   - Implement behavior in dedicated behavior implementation classes

2. **Action Design**
   - Use descriptive action names that indicate their purpose
   - Mark internal actions with `internal` keyword
   - Use factory actions for entity creation with specific logic
   - Document action parameters and return values

3. **Validation Strategy**
   - Implement validations for business rule enforcement
   - Use `on save` for validations that should run before persistence
   - Provide clear, user-friendly validation messages
   - Validate related fields together when dependencies exist

4. **Determination Usage**
   - Use determinations for automatic field value calculation
   - Trigger determinations `on modify` or `on save` as appropriate
   - Keep determination logic focused and single-purpose

### UI Annotation Development

1. **List Report Design**
   - Use `@UI.lineItem` for defining columns in list reports
   - Set appropriate `position` values for column ordering
   - Use `importance` to control responsive behavior (#HIGH, #MEDIUM, #LOW)
   - Include key fields and most relevant information

2. **Object Page Layout**
   - Use `@UI.fieldGroup` to organize fields into logical sections
   - Define `@UI.facet` to structure the object page layout
   - Use `@UI.headerInfo` for object page header configuration
   - Group related fields using qualifiers

3. **Metadata Extensions**
   - Separate UI annotations into metadata extensions when possible
   - Use `@Metadata.layer` to support layering and extensibility
   - Keep consumption views clean by moving annotations to extensions

4. **User Experience**
   - Provide meaningful labels using `@EndUserText.label`
   - Use semantic annotations for better UI rendering (e.g., `@Semantics.amount`)
   - Configure search and filter capabilities appropriately
   - Test responsive behavior on different screen sizes

### General Development Practices

1. **Code Organization**
   - Follow a consistent package structure
   - Group related artifacts together (views, behaviors, services)
   - Use meaningful names that reflect business concepts

2. **Documentation**
   - Add `@EndUserText.label` to all views and fields
   - Document complex business logic in comments
   - Maintain a project-level naming convention guide

3. **Performance**
   - Avoid unnecessary associations in projections
   - Use appropriate WHERE clauses for data filtering
   - Consider using virtual elements for calculated fields
   - Test with realistic data volumes

4. **Maintainability**
   - Keep views focused and single-purpose
   - Reuse interface views across multiple consumption views
   - Follow the separation of concerns principle
   - Regularly review and refactor code


## Anti-Patterns to Avoid

These are common mistakes and anti-patterns that should be avoided in SAP RAP development.

### Naming Anti-Patterns

❌ **Inconsistent Prefixes**
   - Don't mix different prefix styles (e.g., `ZI_Entity` and `Z_I_Entity`)
   - Avoid using both `Z` and custom namespace prefixes inconsistently

❌ **Unclear Abbreviations**
   - Avoid cryptic abbreviations (e.g., `Cst` instead of `Customer`)
   - Don't use single-letter field names except for well-known cases

❌ **Mismatched View Type and Prefix**
   - Don't use `I_` prefix for consumption views or vice versa
   - Ensure view prefix matches its architectural layer

### CDS View Anti-Patterns

❌ **UI Annotations in Interface Views**
   - Don't add `@UI.*` annotations to interface views
   - Keep interface views UI-agnostic

❌ **Exposing All Fields**
   - Don't expose unnecessary fields in consumption views
   - Only project fields that are actually needed

❌ **Missing Access Control**
   - Never omit `@AccessControl.authorizationCheck`
   - Always implement proper authorization checks

❌ **Undefined Association Cardinality**
   - Always specify cardinality explicitly
   - Don't rely on default cardinality assumptions

### Behavior Definition Anti-Patterns

❌ **Overusing Unmanaged Behavior**
   - Don't use unmanaged behavior unless absolutely necessary
   - Managed behavior provides better framework support

❌ **Complex Validation Logic**
   - Don't put complex business logic directly in validations
   - Extract complex logic to separate methods or classes

❌ **Missing Error Messages**
   - Don't fail validations without clear error messages
   - Always provide user-friendly feedback

❌ **Action Overload**
   - Don't create too many actions for a single entity
   - Consider if standard operations can be used instead

### UI Annotation Anti-Patterns

❌ **Hardcoded Position Values**
   - Don't use arbitrary position numbers without gaps
   - Use increments of 10 to allow for future insertions

❌ **Missing Labels**
   - Don't leave fields without `@EndUserText.label`
   - Always provide user-friendly labels

❌ **Overusing High Importance**
   - Don't mark all fields as `#HIGH` importance
   - Use importance levels strategically for responsive design

❌ **Inconsistent Grouping**
   - Don't mix different grouping strategies
   - Use consistent qualifier naming across field groups


## Implementation Guidelines

### Getting Started with RAP Development

1. **Plan Your Data Model**
   - Identify business entities and their relationships
   - Define key fields and associations
   - Consider authorization requirements early

2. **Create Interface Views**
   - Start with basic interface views (I_* or ZI_*)
   - Define associations to related entities
   - Add semantic and metadata annotations
   - Implement authorization checks

3. **Define Behavior**
   - Choose managed or unmanaged behavior
   - Define standard operations (create, update, delete)
   - Add validations and determinations
   - Implement custom actions if needed

4. **Create Consumption Views**
   - Project interface views for UI consumption
   - Add UI annotations for Fiori Elements
   - Consider using metadata extensions
   - Test with Fiori Elements preview

5. **Expose as Service**
   - Create service definition
   - Create service binding (OData V2 or V4)
   - Test with service preview
   - Document API for consumers

### Development Workflow

```
1. Define database table (if needed)
2. Create interface view (ZI_*)
3. Create behavior definition
4. Implement behavior class
5. Create consumption view (ZC_*)
6. Add UI annotations
7. Create service definition
8. Create service binding
9. Test and refine
```

### Testing Strategy

- **Unit Testing:** Test behavior implementation methods
- **Integration Testing:** Test service endpoints with OData requests
- **UI Testing:** Test Fiori Elements app with preview
- **Authorization Testing:** Verify access control works correctly
- **Performance Testing:** Test with realistic data volumes

### Code Review Checklist

- [ ] Naming conventions followed consistently
- [ ] All views have `@AccessControl.authorizationCheck`
- [ ] UI annotations only in consumption views/metadata extensions
- [ ] Associations have explicit cardinality and ON conditions
- [ ] Key fields are marked with `key` keyword
- [ ] All fields have meaningful labels
- [ ] Validations provide clear error messages
- [ ] Code is documented with comments where needed
- [ ] No hardcoded values (use constants or configuration)
- [ ] Performance considerations addressed


---

## Additional Resources

- [SAP RAP Documentation](https://help.sap.com/docs/abap-cloud/abap-rap)
- [ABAP RESTful Application Programming Model](https://community.sap.com/topics/abap)
- [Fiori Elements Documentation](https://ui5.sap.com/)

---

*This guide was automatically generated by SAP RAP Pattern Analyzer*

*Last updated: 2025-10-17 16:29:12*