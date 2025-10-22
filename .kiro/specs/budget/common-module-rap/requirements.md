# Requirements Document

## Introduction

본 문서는 web_kiro 프로젝트의 공통 모듈(Common Module)을 SAP BTP RAP(RESTful ABAP Programming) 환경으로 변환하기 위한 요구사항을 정의합니다. 공통 모듈은 시스템 전반에서 사용되는 기반 기능을 제공하며, 공통코드 관리, 시스템 설정, Value Help, 첨부파일 관리, 로그 관리 등의 핵심 기능을 포함합니다.

### SAP RAP 환경에서의 구현 방식

web_kiro의 Common Module 기능을 SAP RAP 환경에 맞게 다음과 같이 변환합니다:

| web_kiro 기능  | SAP RAP 구현 방식                              |
| -------------- | ---------------------------------------------- |
| 공통코드 관리  | 도메인 고정값 + 커스텀 테이블                  |
| 시스템 설정    | 커스텀 설정 테이블 + Customizing               |
| ValueHelp 팝업 | CDS View + @Consumption.valueHelpDefinition    |
| 첨부파일 관리  | GOS (Generic Object Services) 또는 커스텀 구현 |
| 통합 로그 관리 | Application Log (BAL) + 커스텀 로그 테이블     |
| 회계연도 관리  | 회계연도 마스터 테이블                         |
| 배치 작업      | Background Job + 배치 처리 클래스              |
| 공통 템플릿    | Fiori Elements 표준 템플릿                     |

## Glossary

- **CommonSystem**: SAP BTP RAP 기반 공통 모듈 시스템
- **CommonCode**: 시스템 전반에서 사용되는 공통 코드값 (예: 상태코드, 유형코드)
- **SystemSetting**: 시스템 전역 설정값 (예: 기본 통화, 기본 언어)
- **ValueHelp**: 사용자가 데이터를 검색하고 선택할 수 있는 팝업 UI
- **GOS**: Generic Object Services, SAP 표준 첨부파일 관리 서비스
- **BAL**: Business Application Log, SAP 표준 애플리케이션 로그 시스템
- **FiscalYear**: 회계연도
- **Domain**: ABAP Dictionary의 데이터 타입 정의
- **FixedValue**: 도메인에 정의된 고정값 목록
- **Customizing**: SAP 시스템 설정 테이블 (SE16에서 관리)

## Requirements

### Requirement 1

**User Story:** As a system administrator, I want to manage common codes centrally, so that the entire system can use consistent code values

#### Acceptance Criteria

1. WHEN the administrator creates a new common code, THE CommonSystem SHALL validate code group and code value uniqueness
2. WHEN the administrator creates a common code, THE CommonSystem SHALL store code group, code value, code name (Korean and English), and sort order
3. WHEN the administrator updates a common code, THE CommonSystem SHALL record change history with user and timestamp
4. WHEN the administrator attempts to delete a system code (is_system=true), THE CommonSystem SHALL reject the deletion with appropriate error message
5. WHEN the administrator attempts to delete a parent code with child codes, THE CommonSystem SHALL reject the deletion
6. WHEN users query common codes, THE CommonSystem SHALL return results sorted by sort_order
7. WHEN users filter by code group, THE CommonSystem SHALL display only codes belonging to that group
8. WHEN users apply active/inactive filter, THE CommonSystem SHALL filter based on is_active flag
9. WHERE multi-language support is enabled, THE CommonSystem SHALL display code names in user's language preference
10. WHEN common code data contains XSS attack patterns, THE CommonSystem SHALL automatically sanitize the input

### Requirement 2

**User Story:** As a system administrator, I want to manage system-wide settings dynamically, so that I can change configurations without application restart

#### Acceptance Criteria

1. WHEN the administrator accesses system settings, THE CommonSystem SHALL display settings grouped by category
2. WHEN the administrator creates a new setting, THE CommonSystem SHALL validate setting_key uniqueness
3. WHEN the administrator updates a setting value, THE CommonSystem SHALL validate the value based on setting type (string, number, boolean, json)
4. WHEN setting type is number, THE CommonSystem SHALL validate numeric format
5. WHEN setting type is boolean, THE CommonSystem SHALL accept only true/false values
6. WHEN setting type is json, THE CommonSystem SHALL validate JSON format
7. WHEN the administrator attempts to modify non-editable settings (is_editable=false), THE CommonSystem SHALL reject the modification
8. WHEN the administrator attempts to delete protected system settings (SYSTEM_INITIALIZED, DEFAULT_LANGUAGE), THE CommonSystem SHALL reject the deletion
9. WHEN a setting value is changed, THE CommonSystem SHALL automatically record change history
10. WHEN public settings (is_public=true) are queried, THE CommonSystem SHALL allow access without authentication
11. WHEN private settings (is_public=false) are queried, THE CommonSystem SHALL verify administrator privileges

### Requirement 3

**User Story:** As a user, I want to use standardized search/selection popups, so that I can select data with consistent UX

#### Acceptance Criteria

1. WHEN the user clicks a ValueHelp button, THE CommonSystem SHALL display a popup with CDS View data based on configured entity type
2. WHEN the user enters a search term, THE CommonSystem SHALL apply debounce (300ms) before calling the API
3. WHEN search results are displayed, THE CommonSystem SHALL show data according to configured column structure
4. WHEN the user selects an item in single-selection mode, THE CommonSystem SHALL return the selected item and close the popup
5. WHEN the user selects items in multi-selection mode, THE CommonSystem SHALL allow checkbox selection of multiple items
6. WHEN search results exceed page size, THE CommonSystem SHALL provide pagination
7. WHEN the user applies filters, THE CommonSystem SHALL display only results matching filter conditions
8. WHEN the user clicks a sortable column, THE CommonSystem SHALL sort by that column
9. WHEN ValueHelp API response time exceeds 2 seconds, THE CommonSystem SHALL display a loading indicator
10. WHEN data access is restricted by user permissions, THE CommonSystem SHALL display only data within permission scope

### Requirement 4

**User Story:** As a user, I want to upload and manage files securely, so that I can store documents and supporting materials in the system

#### Acceptance Criteria

1. WHEN the user uploads a file, THE CommonSystem SHALL validate file size (maximum 10MB)
2. WHEN the user uploads a file, THE CommonSystem SHALL accept only allowed file types (PDF, DOC, DOCX, XLS, XLSX, JPG, PNG)
3. WHEN a file is uploaded, THE CommonSystem SHALL store it in SAP Content Server or custom storage and record metadata in database
4. WHEN a file is uploaded, THE CommonSystem SHALL perform virus scan
5. WHEN the user downloads a file, THE CommonSystem SHALL verify access permissions
6. WHEN the user deletes a file, THE CommonSystem SHALL delete from both storage and database
7. WHEN a file is linked to a specific entity (e.g., approval document), THE CommonSystem SHALL record the link information
8. WHEN file versioning is enabled, THE CommonSystem SHALL manage multiple versions of the same file
9. WHEN file upload fails, THE CommonSystem SHALL display a clear error message
10. WHEN files are uploaded via drag-and-drop, THE CommonSystem SHALL process multiple files simultaneously

### Requirement 5

**User Story:** As a system administrator, I want to manage system-wide logs centrally, so that I can track and analyze issues when they occur

#### Acceptance Criteria

1. WHEN a system error occurs, THE CommonSystem SHALL automatically record an error log
2. WHEN user activity occurs, THE CommonSystem SHALL record an activity log
3. WHEN a security event occurs, THE CommonSystem SHALL record a security log
4. WHEN logs are queried, THE CommonSystem SHALL allow filtering by log level (ERROR, WARN, INFO, DEBUG)
5. WHEN logs are queried, THE CommonSystem SHALL allow filtering by date range
6. WHEN logs are queried, THE CommonSystem SHALL allow filtering by user
7. WHEN logs are queried, THE CommonSystem SHALL allow filtering by module
8. WHEN logs are older than 90 days, THE CommonSystem SHALL automatically archive them
9. WHEN logs containing personal information are queried, THE CommonSystem SHALL automatically mask the data
10. WHEN administrators query logs, THE CommonSystem SHALL provide read-only access (no modification/deletion)

### Requirement 6

**User Story:** As a budget manager, I want to manage fiscal years, so that I can separate budget data by year

#### Acceptance Criteria

1. WHEN the user creates a fiscal year, THE CommonSystem SHALL validate year uniqueness
2. WHEN creating a fiscal year, THE CommonSystem SHALL accept start date and end date
3. WHEN fiscal year end date is before start date, THE CommonSystem SHALL reject the creation
4. WHEN setting the current fiscal year, THE CommonSystem SHALL automatically deactivate the previous current year
5. WHEN a fiscal year ends, THE CommonSystem SHALL automatically change status to CLOSED
6. WHEN users query fiscal year list, THE CommonSystem SHALL display results sorted by most recent year first

### Requirement 7

**User Story:** As a developer, I want to use a generic batch API, so that I can efficiently process large volumes of data

#### Acceptance Criteria

1. WHEN a batch job is requested, THE CommonSystem SHALL process the job according to CRUDQ architecture
2. WHEN a batch job includes multiple operations (create, update, delete), THE CommonSystem SHALL process them in a transaction
3. WHEN any operation in a batch job fails, THE CommonSystem SHALL rollback the entire job (if atomic=true)
4. WHEN a batch job completes, THE CommonSystem SHALL return success/failure results for each operation
5. WHEN batch job processing time exceeds 30 seconds, THE CommonSystem SHALL return a timeout error
6. WHEN a batch job includes more than 1000 records, THE CommonSystem SHALL process in chunks
7. WHEN dryRun option is enabled, THE CommonSystem SHALL perform validation only without actual save

### Requirement 8

**User Story:** As a developer, I want to use common template components, so that I can quickly implement consistent UI/UX

#### Acceptance Criteria

1. WHEN using Fiori Elements List Report template, THE CommonSystem SHALL provide standard page layout
2. WHEN using Fiori Elements Object Page template, THE CommonSystem SHALL provide standard detail page layout
3. WHEN using CDS View with @UI annotations, THE CommonSystem SHALL automatically generate UI based on annotations
4. WHEN filtering is enabled in template, THE CommonSystem SHALL automatically display filter bar
5. WHEN Excel upload is enabled in template, THE CommonSystem SHALL provide upload button and processing logic
6. WHEN infinite scroll is enabled in template, THE CommonSystem SHALL automatically load next page
7. WHEN non-deletable rows are configured in template, THE CommonSystem SHALL block deletion of those rows
8. WHEN dropdown options are provided in template, THE CommonSystem SHALL automatically display dropdown

### Requirement 9

**User Story:** As a security officer, I want all input data to be validated, so that system security can be maintained

#### Acceptance Criteria

1. WHEN users input data, THE CommonSystem SHALL validate types using ABAP type system
2. WHEN string data is input, THE CommonSystem SHALL remove XSS attack patterns
3. WHEN data containing HTML tags is input, THE CommonSystem SHALL remove or escape the tags
4. WHEN SQL Injection patterns are detected, THE CommonSystem SHALL reject the input
5. WHEN using parameterized queries, THE CommonSystem SHALL prevent SQL Injection
6. WHEN API requests are received, THE CommonSystem SHALL verify authentication tokens
7. WHEN performing operations requiring permissions, THE CommonSystem SHALL verify user permissions
8. WHEN logging sensitive data, THE CommonSystem SHALL automatically mask it

### Requirement 10

**User Story:** As a user, I want the system to respond quickly, so that I can improve work efficiency

#### Acceptance Criteria

1. WHEN calling APIs, THE CommonSystem SHALL respond within an average of 200ms
2. WHEN querying large volumes of data, THE CommonSystem SHALL apply pagination
3. WHEN frequently queried data is accessed, THE CommonSystem SHALL apply caching (TTL 5 minutes)
4. WHEN using search functionality, THE CommonSystem SHALL apply debounce to prevent unnecessary API calls
5. WHEN using infinite scroll, THE CommonSystem SHALL load data only when entering viewport
6. WHEN displaying images, THE CommonSystem SHALL apply lazy loading
7. WHEN processing large Excel files, THE CommonSystem SHALL use streaming approach
8. WHEN calling multiple APIs simultaneously, THE CommonSystem SHALL apply parallel processing

### Requirement 11

**User Story:** As a developer, I want to implement RAP CDS views following SAP 3-layer architecture, so that I can ensure proper separation of concerns and maintainability

#### Acceptance Criteria

1. WHEN creating interface views (ZI\_\*), THE CommonSystem SHALL define field mappings from database tables without associations or business logic
2. WHEN creating root views (ZR\_\*), THE CommonSystem SHALL reference interface views (not tables directly) and define all compositions and associations at this level only
3. WHEN creating consumption views (ZC\_\*), THE CommonSystem SHALL use "redirected to" for all associations
4. WHEN defining CDS views, THE CommonSystem SHALL exclude client field from all views and rely on system client handling
5. WHEN adding field labels, THE CommonSystem SHALL use Korean language for all @UI.label and field comments
6. WHEN using ADT Generate function, THE CommonSystem SHALL create interface views manually after auto-generation and modify root views to reference them
7. WHEN defining parent-child relationships, THE CommonSystem SHALL define foreign key associations in interface views

### Requirement 12

**User Story:** As a developer, I want to implement RAP behavior definitions following SAP standards, so that I can provide consistent CRUD operations and validations

#### Acceptance Criteria

1. WHEN defining root entity behavior, THE CommonSystem SHALL implement managed implementation with draft support
2. WHEN defining child entity behavior, THE CommonSystem SHALL use association to parent for parent-child relationship
3. WHEN implementing validations, THE CommonSystem SHALL define validation methods in behavior definition and implement in behavior pool class
4. WHEN implementing determinations, THE CommonSystem SHALL define determination methods for automatic field calculations
5. WHEN defining actions, THE CommonSystem SHALL implement custom actions as needed

### Requirement 13

**User Story:** As a Fiori user, I want to access common module functions through intuitive UI, so that I can efficiently perform operations

#### Acceptance Criteria

1. WHEN the user accesses common code list, THE CommonSystem SHALL display codes with selection fields for code group and status
2. WHEN the user creates a new common code, THE CommonSystem SHALL provide value helps for code group
3. WHEN the user views common code details, THE CommonSystem SHALL display all fields organized in logical field groups
4. WHEN the user edits a common code, THE CommonSystem SHALL validate required fields and display error messages in Korean
5. WHEN the user saves a common code, THE CommonSystem SHALL show success message and refresh the list with updated data
