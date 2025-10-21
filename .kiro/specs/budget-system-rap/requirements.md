# Requirements Document

## Introduction

본 문서는 web_kiro 프로젝트의 예산 모듈을 SAP BTP RAP(RESTful ABAP Programming) 환경으로 변환하기 위한 요구사항을 정의합니다. 기존 eAccounting RAP 프로젝트의 예산 시스템 설계를 기반으로 하며, SAP HANA 데이터베이스, CDS Views, Fiori Elements UI를 활용한 엔터프라이즈급 예산 관리 시스템을 구축합니다.

### 모듈 의존성

본 스팩은 SAP RAP 환경에서 구현되므로, web_kiro의 다른 모듈과는 독립적입니다. 대신 다음 SAP 표준 기능을 활용합니다:

- **SAP 조직 구조**: 회사코드(BUKRS), 코스트센터(KOSTL), 부서 정보
- **SAP 권한 시스템**: 권한 객체(S_TABU_DIS, F_BKPF_BUK 등)를 통한 접근 제어
- **SAP 마스터 데이터**: GL계정(SAKNR), 계정과목표(KTOPL), WBS 요소
- **SAP 공통 기능**: 공통코드(도메인 고정값), 첨부파일(GOS), 로그(Application Log)

web_kiro 프로젝트의 다른 모듈(Common, Organization, Authority, Master Data)은 Next.js 기반이므로, 본 SAP RAP 스팩과는 별도로 관리됩니다.

## Glossary

- **BudgetSystem**: SAP BTP RAP 기반 예산 관리 시스템
- **GLAccount**: General Ledger Account, 총계정원장 계정
- **BudgetGroup**: 예산 항목을 그룹화하여 관리하는 단위
- **DepartmentBudget**: 부서별로 할당된 예산 항목
- **FiscalYear**: 회계연도
- **BudgetItem**: 개별 예산 항목
- **ApprovalStatus**: 예산 승인 상태 (PENDING, APPROVED, REJECTED)
- **BudgetStatus**: 예산 집행 상태 (OPEN, IN_USE, EXCEEDED, CLOSED)
- **CDS**: Core Data Services, SAP의 데이터 모델링 프레임워크
- **RAP**: RESTful ABAP Programming Model
- **Fiori**: SAP의 사용자 경험 디자인 시스템

## Requirements

### Requirement 1

**User Story:** As a budget administrator, I want to manage GL account master data, so that I can establish the foundation for budget classification and tracking

#### Acceptance Criteria

1. WHEN the budget administrator creates a new GL account, THE BudgetSystem SHALL store the account with chart of accounts, account type, account name, and validity period
2. WHEN the budget administrator updates GL account information, THE BudgetSystem SHALL validate the account type against predefined values (EXPENSE, REVENUE, ASSET, LIABILITY)
3. WHEN the budget administrator queries GL accounts, THE BudgetSystem SHALL display accounts with multi-language support based on user language preference
4. WHEN the budget administrator defines GL account hierarchy, THE BudgetSystem SHALL maintain parent-child relationships with node level information
5. WHERE multi-language support is enabled, THE BudgetSystem SHALL store account names and descriptions in Korean and English

### Requirement 2

**User Story:** As a budget administrator, I want to create and manage GL account groups, so that I can organize related accounts for efficient budget planning

#### Acceptance Criteria

1. WHEN the budget administrator creates a GL account group, THE BudgetSystem SHALL assign a unique group ID and associate it with a chart of accounts
2. WHEN the budget administrator adds GL accounts to a group, THE BudgetSystem SHALL validate that accounts belong to the same chart of accounts
3. WHEN the budget administrator defines group hierarchy, THE BudgetSystem SHALL maintain display order and node level for each group item
4. WHEN the budget administrator queries account groups, THE BudgetSystem SHALL display groups with their associated GL accounts in hierarchical structure
5. IF a GL account is assigned to multiple groups, THEN THE BudgetSystem SHALL allow the assignment and track all group memberships

### Requirement 3

**User Story:** As a budget administrator, I want to create budget groups with hierarchical structure, so that I can organize budget items by business function or cost center

#### Acceptance Criteria

1. WHEN the budget administrator creates a budget group, THE BudgetSystem SHALL store group name, display order, company code, and currency information
2. WHEN the budget administrator defines budget group items, THE BudgetSystem SHALL associate each item with a GL account and maintain planned amount and used amount
3. WHEN the budget administrator establishes group hierarchy, THE BudgetSystem SHALL link budget groups to GL account groups
4. WHEN the budget administrator queries budget groups, THE BudgetSystem SHALL display groups with aggregated planned and used amounts
5. WHILE a budget group is active, THE BudgetSystem SHALL calculate available budget as planned amount minus used amount

### Requirement 4

**User Story:** As a department manager, I want to create and manage department-specific budget items, so that I can plan and control departmental expenses

#### Acceptance Criteria

1. WHEN the department manager creates a budget item, THE BudgetSystem SHALL associate it with department ID, GL account, budget group, and fiscal year
2. WHEN the department manager sets planned amount, THE BudgetSystem SHALL store the amount with currency code and initialize used amount to zero
3. WHEN the department manager defines budget thresholds, THE BudgetSystem SHALL store warning threshold (default 80%) and blocking threshold (default 100%)
4. WHEN the department manager queries budget items, THE BudgetSystem SHALL display items with calculated utilization percentage
5. IF budget utilization exceeds warning threshold, THEN THE BudgetSystem SHALL mark the item with warning status

### Requirement 5

**User Story:** As a department manager, I want to extend budget items with project-specific information, so that I can track project-related expenses separately

#### Acceptance Criteria

1. WHERE a budget item is project-related, THE BudgetSystem SHALL store project UUID, WBS element, and funding source
2. WHEN the department manager creates a project budget extension, THE BudgetSystem SHALL link it to the parent budget item via budget_item_uuid
3. WHEN the department manager queries project budgets, THE BudgetSystem SHALL display project information alongside budget item details
4. WHEN the department manager updates project budget, THE BudgetSystem SHALL maintain referential integrity with the parent budget item
5. IF the parent budget item is deleted, THEN THE BudgetSystem SHALL cascade delete the project budget extension

### Requirement 6

**User Story:** As a department manager, I want to extend budget items with investment-specific information, so that I can manage capital expenditure budgets

#### Acceptance Criteria

1. WHERE a budget item is investment-related, THE BudgetSystem SHALL store asset UUID and investment type (CAPITAL, OPERATIONAL)
2. WHEN the department manager creates an investment budget extension, THE BudgetSystem SHALL link it to the parent budget item
3. WHEN the department manager queries investment budgets, THE BudgetSystem SHALL display investment type and associated asset information
4. WHEN the department manager updates investment budget, THE BudgetSystem SHALL validate investment type against predefined values
5. IF the parent budget item is deleted, THEN THE BudgetSystem SHALL cascade delete the investment budget extension

### Requirement 7

**User Story:** As a department manager, I want to extend budget items with event-specific information, so that I can manage event and campaign budgets

#### Acceptance Criteria

1. WHERE a budget item is event-related, THE BudgetSystem SHALL store event ID, campaign code, and sponsor organization
2. WHEN the department manager creates an event budget extension, THE BudgetSystem SHALL link it to the parent budget item
3. WHEN the department manager queries event budgets, THE BudgetSystem SHALL display event and campaign information
4. WHEN the department manager updates event budget, THE BudgetSystem SHALL maintain referential integrity with the parent budget item
5. IF the parent budget item is deleted, THEN THE BudgetSystem SHALL cascade delete the event budget extension

### Requirement 8

**User Story:** As a budget controller, I want to track all changes to budget items, so that I can maintain audit trail and compliance

#### Acceptance Criteria

1. WHEN a budget item is created, THE BudgetSystem SHALL record the creation in budget item history with change type "CREATE"
2. WHEN a budget item is updated, THE BudgetSystem SHALL record changed fields, old data, and new data in budget item history
3. WHEN a budget item is deleted, THE BudgetSystem SHALL record the deletion in budget item history with change type "DELETE"
4. WHEN the budget controller queries budget history, THE BudgetSystem SHALL display changes in chronological order with user and timestamp
5. WHILE recording history, THE BudgetSystem SHALL store complete field-level change information for audit purposes

### Requirement 9

**User Story:** As a budget administrator, I want to map departments to GL accounts, so that I can control which accounts each department can use

#### Acceptance Criteria

1. WHEN the budget administrator creates a department-GL account mapping, THE BudgetSystem SHALL store department ID, GL account ID, and usage type
2. WHEN the budget administrator defines mapping validity, THE BudgetSystem SHALL store valid_from and valid_to dates
3. WHEN a department user creates a budget item, THE BudgetSystem SHALL validate that the selected GL account is mapped to their department
4. WHEN the budget administrator queries department mappings, THE BudgetSystem SHALL display active mappings based on current date
5. IF a mapping is expired, THEN THE BudgetSystem SHALL prevent new budget items from using that GL account for the department

### Requirement 10

**User Story:** As a budget administrator, I want to map companies to GL accounts, so that I can control account usage at company level

#### Acceptance Criteria

1. WHEN the budget administrator creates a company-GL account mapping, THE BudgetSystem SHALL store company code and GL account ID
2. WHEN the budget administrator defines mapping validity, THE BudgetSystem SHALL store valid_from and valid_to dates with status
3. WHEN a user creates a budget item, THE BudgetSystem SHALL validate that the GL account is mapped to the user's company
4. WHEN the budget administrator queries company mappings, THE BudgetSystem SHALL display active mappings with validity information
5. IF a mapping is inactive, THEN THE BudgetSystem SHALL prevent budget items from using that GL account for the company

### Requirement 11

**User Story:** As a budget manager, I want to assign budget managers and approvers to budget items, so that I can establish clear ownership and approval workflow

#### Acceptance Criteria

1. WHEN the budget manager assigns a user to a budget item, THE BudgetSystem SHALL store user UUID, role type (MANAGER or APPROVER), and validity period
2. WHEN the budget manager defines multiple approvers, THE BudgetSystem SHALL allow multiple user assignments with APPROVER role type
3. WHEN a budget item requires approval, THE BudgetSystem SHALL identify assigned approvers based on current date and role type
4. WHEN the budget manager queries budget assignments, THE BudgetSystem SHALL display active assignments with user and role information
5. IF an assignment is expired, THEN THE BudgetSystem SHALL exclude the user from approval workflow for that budget item

### Requirement 12

**User Story:** As a budget user, I want to submit budget items for approval, so that I can obtain authorization before budget execution

#### Acceptance Criteria

1. WHEN a budget user submits a budget item for approval, THE BudgetSystem SHALL change approval_status to "PENDING"
2. WHEN an approver reviews a budget item, THE BudgetSystem SHALL allow approval or rejection with comments
3. WHEN an approver approves a budget item, THE BudgetSystem SHALL change approval_status to "APPROVED" and budget_status to "OPEN"
4. WHEN an approver rejects a budget item, THE BudgetSystem SHALL change approval_status to "REJECTED" and record rejection reason
5. IF a budget item is rejected, THEN THE BudgetSystem SHALL allow the budget user to modify and resubmit

### Requirement 13

**User Story:** As a budget controller, I want to monitor budget utilization in real-time, so that I can prevent budget overruns

#### Acceptance Criteria

1. WHEN a transaction posts against a budget item, THE BudgetSystem SHALL update used_amount and recalculate utilization percentage
2. WHEN utilization reaches warning threshold, THE BudgetSystem SHALL change budget_status to "WARNING" and notify budget manager
3. WHEN utilization reaches blocking threshold, THE BudgetSystem SHALL change budget_status to "EXCEEDED" and prevent further transactions
4. WHEN the budget controller queries budget utilization, THE BudgetSystem SHALL display real-time utilization with color-coded status
5. IF override is authorized, THEN THE BudgetSystem SHALL allow transactions beyond blocking threshold with recorded override reason

### Requirement 14

**User Story:** As a budget administrator, I want to implement RAP CDS views following SAP standards, so that I can ensure consistent and maintainable code structure

#### Acceptance Criteria

1. WHEN creating interface views (ZI\_\*), THE BudgetSystem SHALL define field mappings from database tables without associations
2. WHEN creating root views (ZR\_\*), THE BudgetSystem SHALL define all compositions and associations at this level only
3. WHEN creating consumption views (ZC\_\*), THE BudgetSystem SHALL use "redirected to" for all associations
4. WHEN defining CDS views, THE BudgetSystem SHALL exclude client field from all views and rely on system client handling
5. WHEN adding field labels, THE BudgetSystem SHALL use Korean language for all @UI.label and field comments

### Requirement 15

**User Story:** As a budget administrator, I want to implement RAP behavior definitions following SAP standards, so that I can provide consistent CRUD operations and validations

#### Acceptance Criteria

1. WHEN defining root entity behavior, THE BudgetSystem SHALL implement managed implementation with draft support
2. WHEN defining child entity behavior, THE BudgetSystem SHALL use association to parent for parent-child relationship
3. WHEN implementing validations, THE BudgetSystem SHALL define validation methods in behavior definition and implement in behavior pool class
4. WHEN implementing determinations, THE BudgetSystem SHALL define determination methods for automatic field calculations
5. WHEN defining actions, THE BudgetSystem SHALL implement custom actions for budget approval, rejection, and override operations

### Requirement 16

**User Story:** As a Fiori user, I want to access budget management through intuitive UI, so that I can efficiently perform budget operations

#### Acceptance Criteria

1. WHEN the user accesses budget item list, THE BudgetSystem SHALL display items with selection fields for department, fiscal year, and status
2. WHEN the user creates a new budget item, THE BudgetSystem SHALL provide value helps for department, GL account, and budget group
3. WHEN the user views budget item details, THE BudgetSystem SHALL display all fields organized in logical field groups
4. WHEN the user edits a budget item, THE BudgetSystem SHALL validate required fields and display error messages in Korean
5. WHEN the user saves a budget item, THE BudgetSystem SHALL show success message and refresh the list with updated data
