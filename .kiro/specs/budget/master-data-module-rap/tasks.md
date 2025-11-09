# Implementation Plan

## 개요

본 문서는 SAP RAP 마스터데이터 모듈의 구현 작업 목록입니다. 각 작업은 요구사항과 설계 문서를 기반으로 작성되었습니다.

## 작업 목록

- [ ] 1. 도메인 및 데이터 엘리먼트 생성

  - ZEA_DMO_MD 패키지 생성
  - 마스터데이터 모듈용 도메인 정의 (ZE*MD*\*)
  - 데이터 엘리먼트 정의 (한글 레이블 포함)
  - _Requirements: 모든 요구사항_

- [ ] 2. 데이터베이스 테이블 생성
- [ ] 2.1 회사코드 테이블 생성

  - ZEA_MD_COMPANY_CODE 테이블 생성
  - 필드 정의 및 외래키 설정
  - 유니크 제약조건 설정 (company_code)
  - _Requirements: 1.1, 1.4_

- [ ] 2.2 코스트센터 테이블 생성

  - ZEA_MD_COST_CENTER 테이블 생성
  - 필드 정의 및 외래키 설정
  - 복합 유니크 제약조건 설정 (cost_center_code, company_code)
  - _Requirements: 2.1, 2.3_

- [ ] 2.3 GL계정 테이블 생성

  - ZEA_MD_GL_ACCOUNT 테이블 생성
  - 필드 정의 및 외래키 설정
  - 복합 유니크 제약조건 설정 (gl_account_code, chart_of_accounts)
  - _Requirements: 3.1, 3.2_

- [ ] 2.4 프로핏센터 테이블 생성

  - ZEA_MD_PROFIT_CENTER 테이블 생성
  - 필드 정의 및 외래키 설정
  - 복합 유니크 제약조건 설정 (profit_center_code, controlling_area)
  - _Requirements: 4.1, 4.2_

- [ ] 2.5 WBS 요소 테이블 생성

  - ZEA_MD_WBS_ELEMENT 테이블 생성
  - 필드 정의 및 외래키 설정 (자기 참조 포함)
  - 유니크 제약조건 설정 (wbs_element_code)
  - _Requirements: 5.1, 5.3_

- [ ] 2.6 동기화 로그 테이블 생성

  - ZEA_SYNC_LOG 테이블 생성
  - 필드 정의 및 외래키 설정
  - _Requirements: 7.5, 8.7_

- [ ] 3. CDS Views 생성 - 회사코드
- [ ] 3.1 회사코드 Interface View 생성

  - ZI_EAMDCOMPANYCODE 생성
  - 테이블 필드 매핑
  - Association 정의 (\_Status)
  - Semantics 어노테이션 추가
  - _Requirements: 1.1, 1.4_

- [ ] 3.2 회사코드 Root View 생성

  - ZR_EAMDCOMPANYCODE 생성
  - Interface View 참조
  - @AccessControl.authorizationCheck 추가
  - _Requirements: 1.1_

- [ ] 3.3 회사코드 Consumption View 생성

  - ZC_EAMDCOMPANYCODE 생성
  - Root View Projection
  - @Search 어노테이션 추가
  - Association 리디렉션
  - _Requirements: 1.5, 1.6_

- [ ] 4. CDS Views 생성 - 코스트센터
- [ ] 4.1 코스트센터 Interface View 생성

  - ZI_EAMDCOSTCENTER 생성
  - 테이블 필드 매핑
  - Association 정의 (\_CompanyCode, \_Status)
  - _Requirements: 2.1, 2.3_

- [ ] 4.2 코스트센터 Root View 생성

  - ZR_EAMDCOSTCENTER 생성
  - Interface View 참조
  - _Requirements: 2.1_

- [ ] 4.3 코스트센터 Consumption View 생성

  - ZC_EAMDCOSTCENTER 생성
  - Root View Projection
  - @Search 어노테이션 추가
  - _Requirements: 2.4, 2.5_

- [ ] 5. CDS Views 생성 - GL계정
- [ ] 5.1 GL계정 Interface View 생성

  - ZI_EAMDGLACCOUNT 생성
  - 테이블 필드 매핑
  - Association 정의 (\_AccountType, \_Status)
  - _Requirements: 3.1, 3.2_

- [ ] 5.2 GL계정 Root View 생성

  - ZR_EAMDGLACCOUNT 생성
  - Interface View 참조
  - _Requirements: 3.1_

- [ ] 5.3 GL계정 Consumption View 생성

  - ZC_EAMDGLACCOUNT 생성
  - Root View Projection
  - @Search 어노테이션 추가
  - _Requirements: 3.5_

- [ ] 6. CDS Views 생성 - 프로핏센터
- [ ] 6.1 프로핏센터 Interface View 생성

  - ZI_EAMDPROFITCENTER 생성
  - 테이블 필드 매핑
  - Association 정의 (\_Status)
  - _Requirements: 4.1, 4.2_

- [ ] 6.2 프로핏센터 Root View 생성

  - ZR_EAMDPROFITCENTER 생성
  - Interface View 참조
  - _Requirements: 4.1_

- [ ] 6.3 프로핏센터 Consumption View 생성

  - ZC_EAMDPROFITCENTER 생성
  - Root View Projection
  - @Search 어노테이션 추가
  - _Requirements: 4.3, 4.4_

- [ ] 7. CDS Views 생성 - WBS 요소
- [ ] 7.1 WBS 요소 Interface View 생성

  - ZI_EAMDWBSELEMENT 생성
  - 테이블 필드 매핑
  - Association 정의 (\_ParentWbs, \_Status)
  - _Requirements: 5.1, 5.3_

- [ ] 7.2 WBS 요소 Root View 생성

  - ZR_EAMDWBSELEMENT 생성
  - Interface View 참조
  - _Requirements: 5.1_

- [ ] 7.3 WBS 요소 Consumption View 생성

  - ZC_EAMDWBSELEMENT 생성
  - Root View Projection
  - 계층 구조 지원
  - _Requirements: 5.1, 5.4_

- [ ] 8. Behavior Definitions 생성
- [ ] 8.1 회사코드 Behavior Definition

  - ZR_EAMDCOMPANYCODE.bdef 생성
  - 읽기 전용 설정 (모든 필드 readonly)
  - Mapping 정의
  - _Requirements: 1.7_

- [ ] 8.2 코스트센터 Behavior Definition

  - ZR_EAMDCOSTCENTER.bdef 생성
  - 읽기 전용 설정
  - Mapping 정의
  - _Requirements: 2.1_

- [ ] 8.3 GL계정 Behavior Definition

  - ZR_EAMDGLACCOUNT.bdef 생성
  - 읽기 전용 설정
  - Mapping 정의
  - _Requirements: 3.1_

- [ ] 8.4 프로핏센터 Behavior Definition

  - ZR_EAMDPROFITCENTER.bdef 생성
  - 읽기 전용 설정
  - Mapping 정의
  - _Requirements: 4.1_

- [ ] 8.5 WBS 요소 Behavior Definition

  - ZR_EAMDWBSELEMENT.bdef 생성
  - 읽기 전용 설정
  - Mapping 정의
  - _Requirements: 5.1_

- [ ] 9. Metadata Extensions 생성
- [ ] 9.1 회사코드 Metadata Extension

  - ZC_EAMDCOMPANYCODE.ddlx 생성
  - UI Annotations 정의 (@UI.lineItem, @UI.identification)
  - 한글 레이블 추가
  - Facets 정의 (기본 정보, 동기화 정보)
  - _Requirements: 1.1, 1.4, 1.5_

- [ ] 9.2 코스트센터 Metadata Extension

  - ZC_EAMDCOSTCENTER.ddlx 생성
  - UI Annotations 정의
  - 한글 레이블 추가
  - Facets 정의 (기본 정보, 유효 기간, 동기화 정보)
  - _Requirements: 2.1, 2.3, 2.4_

- [ ] 9.3 GL계정 Metadata Extension

  - ZC_EAMDGLACCOUNT.ddlx 생성
  - UI Annotations 정의
  - 한글 레이블 추가
  - 대차대조표/손익계산서 배지 표시 설정
  - _Requirements: 3.1, 3.2, 3.3, 3.4_

- [ ] 9.4 프로핏센터 Metadata Extension

  - ZC_EAMDPROFITCENTER.ddlx 생성
  - UI Annotations 정의
  - 한글 레이블 추가
  - _Requirements: 4.1, 4.2_

- [ ] 9.5 WBS 요소 Metadata Extension

  - ZC_EAMDWBSELEMENT.ddlx 생성
  - UI Annotations 정의
  - 한글 레이블 추가
  - 계층 구조 표시 설정
  - _Requirements: 5.1, 5.4_

- [ ] 10. SAP OData API 연동 클래스 구현
- [ ] 10.1 SAP OData 클라이언트 클래스 생성

  - ZCL_SAP_ODATA_CLIENT 클래스 생성
  - HTTP 클라이언트 생성 메서드 구현
  - OData 요청 실행 메서드 구현
  - 재시도 로직 구현 (최대 3회)
  - _Requirements: 7.1, 7.3_

- [ ] 10.2 회사코드 동기화 메서드 구현

  - sync_company_codes 메서드 구현
  - SAP API 호출 (/API_COMPANYCODE_SRV)
  - JSON 응답 파싱
  - 데이터 검증
  - _Requirements: 1.2, 7.2_

- [ ] 10.3 코스트센터 동기화 메서드 구현

  - sync_cost_centers 메서드 구현
  - SAP API 호출 (/API_COSTCENTER_SRV)
  - 회사코드 필터링 지원
  - _Requirements: 2.2, 7.2_

- [ ] 10.4 GL계정 동기화 메서드 구현

  - sync_gl_accounts 메서드 구현
  - SAP API 호출 (/API_GLACCOUNT_SRV)
  - 계정과목표 필터링 지원
  - _Requirements: 3.9, 7.2_

- [ ] 10.5 프로핏센터 동기화 메서드 구현

  - sync_profit_centers 메서드 구현
  - SAP API 호출 (/API_PROFITCENTER_SRV)
  - _Requirements: 4.6, 7.2_

- [ ] 10.6 WBS 요소 동기화 메서드 구현

  - sync_wbs_elements 메서드 구현
  - SAP API 호출 (/API_ENTERPRISE_PROJECT_SRV)
  - 계층 구조 처리 로직
  - _Requirements: 5.2, 5.3_

- [ ] 11. 데이터 처리 로직 구현
- [ ] 11.1 배치 처리 로직 구현

  - 1000건 단위 배치 처리
  - 트랜잭션 보장
  - _Requirements: 7.4_

- [ ] 11.2 UPSERT 로직 구현

  - INSERT or UPDATE 로직
  - 중복 체크
  - _Requirements: 7.2_

- [ ] 11.3 동기화 로그 기록 로직 구현

  - ZEA_SYNC_LOG 테이블에 로그 기록
  - 성공/실패 건수 기록
  - 오류 메시지 기록
  - _Requirements: 7.5, 8.7_

- [ ] 12. Service Definition 및 Binding 생성
- [ ] 12.1 Service Definition 생성

  - ZUI_EAMD_O4 생성
  - 모든 Consumption View 노출
  - _Requirements: 모든 요구사항_

- [ ] 12.2 Service Binding 생성 및 Publish

  - ZUI_EAMD_O4 Service Binding 생성
  - OData V4 - UI 타입 선택
  - Publish 실행
  - _Requirements: 모든 요구사항_

- [ ] 13. 공통코드 데이터 생성
- [ ] 13.1 MD_STATUS 공통코드 생성

  - ACTIVE, INACTIVE, BLOCKED, DELETED 코드 생성
  - 한글/영문 이름 설정
  - _Requirements: 1.5, 2.4, 3.5, 4.3_

- [ ] 13.2 MD_SYNC_STATUS 공통코드 생성

  - SUCCESS, FAILED, IN_PROGRESS 코드 생성
  - _Requirements: 7.5_

- [ ] 13.3 MD_ENTITY_TYPE 공통코드 생성

  - COMPANY_CODE, COST_CENTER, GL_ACCOUNT, PROFIT_CENTER, WBS_ELEMENT 코드 생성
  - _Requirements: 8.1_

- [ ] 14. 인덱스 생성
- [ ] 14.1 회사코드 테이블 인덱스

  - company_code 유니크 인덱스
  - (status_code_id, sync_date) 복합 인덱스
  - _Requirements: 10.1_

- [ ] 14.2 코스트센터 테이블 인덱스

  - (cost_center_code, company_code) 복합 유니크 인덱스
  - (company_code, status_code_id) 복합 인덱스
  - (valid_from, valid_to) 복합 인덱스
  - _Requirements: 10.1_

- [ ] 14.3 GL계정 테이블 인덱스

  - (gl_account_code, chart_of_accounts) 복합 유니크 인덱스
  - (status_code_id, is_balance_sheet_account) 복합 인덱스
  - (status_code_id, is_profit_loss_account) 복합 인덱스
  - _Requirements: 10.1_

- [ ] 14.4 프로핏센터 테이블 인덱스

  - (profit_center_code, controlling_area) 복합 유니크 인덱스
  - (status_code_id, valid_from, valid_to) 복합 인덱스
  - _Requirements: 10.1_

- [ ] 14.5 WBS 요소 테이블 인덱스

  - wbs_element_code 유니크 인덱스
  - parent_wbs_element_id 인덱스
  - (wbs_level, status_code_id) 복합 인덱스
  - _Requirements: 10.1_

- [ ] 14.6 동기화 로그 테이블 인덱스

  - (entity_type_code_id, started_at) 복합 인덱스
  - sync_status_code_id 인덱스
  - _Requirements: 10.1_

- [ ] 15. Access Control 구현
- [ ] 15.1 Authorization Object 생성

  - ZEA_MD Authorization Object 생성
  - ACTVT, MD_ENTITY 필드 정의
  - _Requirements: 모든 요구사항_

- [ ] 15.2 Access Control 정의

  - 각 CDS View에 @AccessControl.authorizationCheck 추가
  - DCLS 파일 생성
  - _Requirements: 모든 요구사항_

- [ ] 16. 에러 메시지 클래스 생성
- [ ] 16.1 메시지 클래스 생성

  - ZEA_MD 메시지 클래스 생성
  - 한글 메시지 정의 (001-008)
  - _Requirements: 1.3, 2.8, 7.5, 7.7_

- [ ] 17. Fiori App 생성 및 테스트
- [ ] 17.1 회사코드 Fiori App 생성

  - List Report 생성
  - Object Page 생성
  - 필터 및 검색 테스트
  - _Requirements: 1.1, 1.5, 1.6_

- [ ] 17.2 코스트센터 Fiori App 생성

  - List Report 생성
  - Object Page 생성
  - 필터 및 검색 테스트
  - _Requirements: 2.1, 2.4, 2.5_

- [ ] 17.3 GL계정 Fiori App 생성

  - List Report 생성
  - Object Page 생성
  - 필터 및 검색 테스트
  - _Requirements: 3.1, 3.5_

- [ ] 17.4 프로핏센터 Fiori App 생성

  - List Report 생성
  - Object Page 생성
  - 필터 및 검색 테스트
  - _Requirements: 4.1, 4.3, 4.4_

- [ ] 17.5 WBS 요소 Fiori App 생성

  - List Report 생성 (Tree Table)
  - Object Page 생성
  - 계층 구조 테스트
  - _Requirements: 5.1, 5.4, 5.5_

- [ ] 18. 동기화 기능 테스트
- [ ] 18.1 회사코드 동기화 테스트

  - SAP API 연동 테스트
  - 데이터 저장 확인
  - 동기화 로그 확인
  - _Requirements: 1.2, 1.3_

- [ ] 18.2 코스트센터 동기화 테스트

  - SAP API 연동 테스트
  - 회사코드 필터링 테스트
  - _Requirements: 2.2, 2.8_

- [ ] 18.3 GL계정 동기화 테스트

  - SAP API 연동 테스트
  - 계정과목표 필터링 테스트
  - _Requirements: 3.9_

- [ ] 18.4 프로핏센터 동기화 테스트

  - SAP API 연동 테스트
  - _Requirements: 4.6, 4.7_

- [ ] 18.5 WBS 요소 동기화 테스트

  - SAP API 연동 테스트
  - 계층 구조 처리 확인
  - _Requirements: 5.2, 5.3, 5.6_

- [ ] 19. 성능 테스트
- [ ] 19.1 대용량 데이터 조회 테스트

  - 10,000건 이상 데이터 조회 테스트
  - 응답 시간 측정 (2초 이내 목표)
  - _Requirements: 10.1_

- [ ] 19.2 동기화 성능 테스트

  - 10,000건 동기화 테스트
  - 소요 시간 측정 (30초 이내 목표)
  - _Requirements: 10.1_

- [ ] 19.3 ValueHelp 성능 테스트

  - ValueHelp 조회 테스트
  - 응답 시간 측정 (1초 이내 목표)
  - _Requirements: 6.1, 6.2, 6.3, 10.1_

- [ ] 20. 문서화
- [ ] 20.1 사용자 가이드 작성

  - 마스터데이터 조회 방법
  - 동기화 실행 방법
  - 필터 및 검색 사용 방법
  - _Requirements: 모든 요구사항_

- [ ] 20.2 기술 문서 작성
  - SAP API 연동 방법
  - 데이터 모델 설명
  - 동기화 프로세스 설명
  - _Requirements: 모든 요구사항_

---

## History Pattern Implementation

### Overview

All Master Data module entities must implement the History pattern for audit trail and change tracking. This is critical for tracking both SAP synchronization changes and manual modifications.

**Reference**: `C:\neo\sap_rap_mcp\.kiro\specs\budget\common-module-rap\tasks-reorganized.md` - Section "📜 RAP History 패턴 가이드"

### Entities Requiring History Tables

1. **ZEA_MD_COMPANY_CODE** → **ZEA_MD_COMPANY_CODE_HIST**
2. **ZEA_MD_COST_CENTER** → **ZEA_MD_COST_CENTER_HIST**
3. **ZEA_MD_GL_ACCOUNT** → **ZEA_MD_GL_ACCOUNT_HIST**
4. **ZEA_MD_PROFIT_CENTER** → **ZEA_MD_PROFIT_CENTER_HIST**
5. **ZEA_MD_WBS_ELEMENT** → **ZEA_MD_WBS_ELEMENT_HIST**

**Note**: ZEA_SYNC_LOG is a log table and does not require history tracking.

### Implementation Tasks

- [ ] 21. Implement History Pattern for Master Data Module

  - Create history tables for all master data entities
  - Implement Saver Class with save_modified method
  - Track both SAP sync and manual modifications
  - _Requirements: Audit and compliance requirements_
  - _Reference: C:\neo\sap_rap_mcp\Export\zea_core\zea_cmm\zbp_r_eacode.clas.locals_imp.abap_

#### 21.1 Company Code History

- [ ] 21.1.1 Create ZEA_MD_COMPANY_CODE_HIST table

  - Include all fields from ZEA_MD_COMPANY_CODE
  - Add history_uuid (PK), change_type ('C'/'U'/'D'/'S')
  - Add created_at, created_by for audit trail
  - Add sync_source field to track if change came from SAP sync or manual entry
  - Reference: `common-module-rap/tasks-reorganized.md` - History 테이블 구조 템플릿

- [ ] 21.1.2 Implement Saver Class for Company Code
  - Create lsc_zr_eamdcompanycode class
  - Implement save_modified method for CREATE/UPDATE/DELETE
  - Track source of change (SAP sync vs manual)
  - Reference: `zbp_r_eacode.clas.locals_imp.abap:441`

#### 21.2 Cost Center History

- [ ] 21.2.1 Create ZEA_MD_COST_CENTER_HIST table

  - Include all fields from ZEA_MD_COST_CENTER
  - Add history fields (history_uuid, change_type, created_at, created_by)
  - Add sync_source field

- [ ] 21.2.2 Implement Saver Class for Cost Center
  - Create lsc_zr_eamdcostcenter class
  - Implement save_modified method
  - Track both sync and manual changes

#### 21.3 GL Account History

- [ ] 21.3.1 Create ZEA_MD_GL_ACCOUNT_HIST table

  - Include all fields from ZEA_MD_GL_ACCOUNT
  - Add history fields
  - Add sync_source field

- [ ] 21.3.2 Implement Saver Class for GL Account
  - Create lsc_zr_eamdglaccount class
  - Implement save_modified method
  - Track chart of accounts changes

#### 21.4 Profit Center History

- [ ] 21.4.1 Create ZEA_MD_PROFIT_CENTER_HIST table

  - Include all fields from ZEA_MD_PROFIT_CENTER
  - Add history fields
  - Add sync_source field

- [ ] 21.4.2 Implement Saver Class for Profit Center
  - Create lsc_zr_eamdprofitcenter class
  - Implement save_modified method

#### 21.5 WBS Element History

- [ ] 21.5.1 Create ZEA_MD_WBS_ELEMENT_HIST table

  - Include all fields from ZEA_MD_WBS_ELEMENT
  - Add history fields
  - Add sync_source field
  - Track hierarchy changes

- [ ] 21.5.2 Implement Saver Class for WBS Element
  - Create lsc_zr_eamdwbselement class
  - Implement save_modified method
  - Track parent-child relationship changes

### Special Considerations for Master Data

**Change Type 'S' for SAP Sync**:

In addition to standard change types (C/U/D/A), master data history uses:

- **'S'** = SAP Sync (changes from SAP system synchronization)

This allows differentiation between:

- Manual changes by users (C/U/D)
- Automated changes from SAP sync (S)

**Implementation Pattern for Sync Operations**:

```abap
METHOD synchronize_from_sap.
  " ... sync logic ...

  " After successful sync, log history
  DATA: lt_sync_history TYPE STANDARD TABLE OF zea_md_[entity]_hist.

  LOOP AT lt_synced_data INTO DATA(ls_data).
    APPEND VALUE #(
      history_uuid  = cl_system_uuid=>create_uuid_x16_static( )
      [entity_id]   = ls_data-[entity_id]
      change_type   = 'S'  " SAP Sync
      sync_source   = 'SAP_API'
      " ... all fields ...
      created_at    = lv_timestamp
      created_by    = 'SAP_SYNC_USER'
    ) TO lt_sync_history.
  ENDLOOP.

  IF lt_sync_history IS NOT INITIAL.
    INSERT zea_md_[entity]_hist FROM TABLE @lt_sync_history.
  ENDIF.
ENDMETHOD.
```

### History Pattern Guidelines

**Reference Document**: `C:\neo\sap_rap_mcp\.kiro\specs\budget\common-module-rap\tasks-reorganized.md` - Section "📜 RAP History 패턴 가이드"

**Key Principles for Master Data**:

1. **Change Types**:
   - 'C' = Create (manual)
   - 'U' = Update (manual)
   - 'D' = Delete (manual)
   - 'S' = SAP Sync
   - 'A' = Action (if applicable)

2. **Sync Source Tracking**:
   - Add sync_source field to history tables
   - Values: 'MANUAL', 'SAP_API', 'SAP_RFC', 'BATCH_JOB'

3. **Hierarchy Changes**:
   - For WBS Element and Cost Center, track hierarchy changes
   - Log parent_id changes separately for audit purposes

### Testing Requirements

- [ ] 21.6 Test History Implementation
  - Test manual CREATE/UPDATE/DELETE operations log correctly
  - Test SAP sync operations log with change_type = 'S'
  - Test sync_source field captures correct source
  - Verify hierarchy change tracking for WBS and Cost Center
  - Validate timestamps and user tracking
  - Test performance with large sync batches (10,000+ records)

---

작성일: 2025-01-22
작성자: Kiro AI Assistant
버전: 1.1.0 (History Pattern 추가)
