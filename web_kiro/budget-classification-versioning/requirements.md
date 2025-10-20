# Requirements Document

## Introduction

예산분류 체계(/budget/classifications) 페이지에 통합된 저장 기능과 변경 이력 관리 기능을 구현합니다. 사용자가 데이터를 수정하거나 엑셀을 업로드할 때 모든 변경사항을 하나의 저장 버튼으로 통합하여 관리하고, 변경 이력을 로그 테이블에 저장하는 시스템을 구축합니다. 기존의 버전 관리 시스템은 제거하고 변경 이력 추적 방식으로 변경합니다.

## Requirements

### Requirement 1

**User Story:** As a budget manager, I want to save all modifications (manual edits and Excel uploads) through a unified save button with change history tracking, so that I can review all changes before committing and maintain data integrity.

#### Acceptance Criteria

1. WHEN user modifies any row in the classification table OR uploads Excel data THEN system SHALL enable the save button
2. WHEN user clicks the save button THEN system SHALL display a confirmation popup showing detailed information about changes (additions, modifications, deletions) with counts and details in a textarea
3. WHEN user confirms the save action THEN system SHALL apply all changes directly to the main table and record each change in the history log table
4. WHEN save operation is in progress THEN system SHALL display a progress indicator showing the unified CRUD process status
5. WHEN no modifications are present THEN system SHALL keep the save button disabled
6. WHEN save operation completes successfully THEN system SHALL close the popup layer and clear all temporary changes

### Requirement 2

**User Story:** As a budget manager, I want to upload Excel files that are temporarily loaded into the table for review and editing, so that I can validate and modify the data before final save.

#### Acceptance Criteria

1. WHEN user uploads an Excel file THEN system SHALL validate the file format and load data into the table as temporary editable rows
2. WHEN Excel data is loaded THEN system SHALL mark these rows as pending changes and enable the save button
3. WHEN Excel data contains errors THEN system SHALL display validation errors but still allow data to be loaded for correction
4. WHEN user wants to modify Excel-loaded data THEN system SHALL allow editing of temporary rows before save
5. IF user cancels or refreshes before saving THEN system SHALL discard all temporary Excel data

### Requirement 3

**User Story:** As a budget manager, I want to add and delete classifications through the unified save process, so that all changes are handled consistently in batch operations.

#### Acceptance Criteria

1. WHEN user clicks the "분류추가" (Add Classification) button THEN system SHALL add a new node to the tree and set it to edit mode without immediately saving to database
2. WHEN user adds a new classification THEN system SHALL mark it as a pending addition and enable the save button
3. WHEN user deletes classifications THEN system SHALL mark them as pending deletions without immediately removing from database
4. WHEN user saves changes THEN system SHALL process all additions and deletions in batch along with other modifications
5. WHEN classification is added THEN system SHALL automatically set the new row to editing state for immediate data entry

### Requirement 4

**User Story:** As a budget manager, I want to view detailed change information in a save confirmation popup, so that I can review exactly what will be changed before confirming.

#### Acceptance Criteria

1. WHEN user clicks save button THEN system SHALL display a popup layer with detailed change information
2. WHEN popup opens THEN system SHALL show separate counts for additions, modifications, and deletions
3. WHEN popup displays details THEN system SHALL show specific information about each change in a textarea format
4. WHEN save process is running THEN system SHALL display progress indicator for the unified CRUD operations
5. WHEN save completes successfully THEN system SHALL automatically close the popup layer

### Requirement 5

**User Story:** As a budget manager, I want all changes to be recorded in a change history log, so that I can track what was modified, when, and by whom.

#### Acceptance Criteria

1. WHEN any change is saved THEN system SHALL record the change details in a history log table
2. WHEN recording changes THEN system SHALL capture operation type (CREATE, UPDATE, DELETE), old values, new values, timestamp, and user information
3. WHEN multiple changes are saved together THEN system SHALL group them with a common batch identifier
4. WHEN change history is stored THEN system SHALL maintain referential integrity with the main classification table
5. IF history logging fails THEN system SHALL still complete the main operation but log the error for investigation

### Requirement 6

**User Story:** As a system administrator, I want proper database schema for change history tracking without version tables, so that data integrity and audit trails are maintained.

#### Acceptance Criteria

1. WHEN system initializes THEN database SHALL have a change history log table created (without version tables)
2. WHEN main classification table is updated THEN system SHALL remove version_id column and related version table references
3. WHEN change history is stored THEN system SHALL maintain referential integrity with the main table
4. WHEN database operations are performed THEN system SHALL ensure transactional consistency between main table and history log
5. IF database operations fail THEN system SHALL rollback all related transactions and maintain data consistency
