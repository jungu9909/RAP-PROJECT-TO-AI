# Implementation Plan - Common Module RAP

## 📌 개요

이 문서는 Common Module RAP 구현을 의존성 순서에 따라 정리한 작업 계획입니다.

**중요 사항:**

- 모든 작업은 미완료 상태입니다
- 의존성 순서대로 실행해야 합니다
- 단독 개발자 기준으로 순차 실행을 권장합니다
- RAP110 고급 기능이 포함되어 있습니다

**작업 우선순위:**

- 🔴 Critical: 즉시 수행 필요
- 🟠 High: 다음 단계
- 🟡 Medium: 개선 사항
- ⚪ Optional: 선택적 구현 (테스트 등)

**참조 문서:**

- 전체 작업 계획: #[[file:tasks-reorganized.md]]
- 처음부터 구현 가이드: #[[file:tasks-from-scratch.md]]
- RAP110 개선사항: #[[file:IMPROVEMENTS_BASED_ON_RAP110.md]]
- 요구사항: #[[file:requirements.md]]
- 설계: #[[file:design.md]]

**작업 실행 방법:**

1. 이 파일(tasks.md)에서 Phase 0-1 작업 수행
2. Phase 2-7의 상세 작업은 tasks-reorganized.md 참조
3. 각 작업 완료 시 체크박스 체크
4. 상세 구현 내용은 design.md 참조

---

## Phase 0: 기반 작업

### 0.1 패키지 생성

- [ ] 0.1.2 ZEA_DMO 패키지 생성

  - Package Type: Development
  - Description: 도메인 및 데이터 엘리먼트 관리 최상위 패키지
  - Superpackage: ZEACCOUNTING

- [ ] 0.1.1 ZEA_DMO_CMM 패키지 생성 (Domain Objects)

  - Package Type: Development
  - Description: 공통 모듈 도메인 객체
  - Superpackage : ZEA_DMO
  - _Requirements: 모든 요구사항의 기반_

- [ ] 0.1.2 ZEA_CMM 패키지 생성 (Common Module)
  - Package Type: Development
  - Description: 공통 모듈
  - Superpackage: ZEACCOUNTING
  - _Requirements: 모든 요구사항의 기반_

### 0.2 도메인 및 데이터 엘리먼트 생성

- [ ] 0.2.1 기존 도메인 확인 및 활용 ( Package : ZEA_DMO_CMM )

  - 소속 Package : ZEA_DMO_CMM
  - ZE_CODE_GRP, ZE_CODE_VAL, ZE_CODE_NM 등 확인
  - _Requirements: 11.1_

- [ ] 0.2.2 신규 도메인 생성

  - ZE_SETTING_KEY, ZE_SETTING_VAL, ZE_SETTING_TYPE
  - ZE_LOG_LEVEL, ZE_LOG_MODULE
  - ZE_FILE_TYPE, ZE_SETTING_CATE
  - ZE_FILE_SIZE, ZE_FILE_PATH
  - ZE_FISCAL_STATUS
  - _Requirements: 2.1, 4.1, 5.1, 6.1_

- [ ] 0.2.3 데이터 엘리먼트 생성
  - 모든 도메인에 대응하는 데이터 엘리먼트 생성
  - 한글 레이블 정의 (SCRTEXT_S/M/L)
  - _Requirements: 11.5_

### 0.3 데이터베이스 테이블 생성 (Package : ZEA_CMM)

- [ ] 0.3.1 ZEA_CODE 테이블 생성

  - Active 테이블 정의
  - 필드: code_id (UUID), code_group, code_value, code_name_ko, code_name_en, code_desc, parent_code_id, sort_order, is_system, is_active
  - 관리 필드: created_by, created_at, last_changed_by, last_changed_at, local_last_changed_at
  - _Requirements: 1.1, 1.2_

<!-- - [ ] 0.3.2 ZEACODE_D Draft 테이블 생성

  - Draft 테이블 정의
  - %admin 필드 포함
  - _Requirements: 12.1_ -->

- [ ] 0.3.3 ZEA_SETTING 테이블 생성

  - Active 테이블 정의
  - 필드: setting_id (UUID), setting_key, setting_value, setting_type, setting_category, setting_desc, is_editable, is_public, is_active
  - _Requirements: 2.1, 2.2_

<!-- - [ ] 0.3.4 ZEA_SETTING_D Draft 테이블 생성

  - Draft 테이블 정의
  - _Requirements: 12.1_ -->

- [ ] 0.3.5 ZEA_FISCAL_YEAR 테이블 생성

  - Active 테이블 정의
  - 필드: fiscal_year_id (UUID), fiscal_year, start_date, end_date, fiscal_status, is_current, description
  - _Requirements: 6.1, 6.2_

- [ ] 0.3.6 ZEA_LOG 테이블 생성 (선택적)

  - 로그 테이블 정의
  - 필드: log_id (UUID), log_level, log_module, log_message, log_detail, user_id, created_at
  - _Requirements: 5.1_

- [ ] 0.3.7 ZEA_FILE 테이블 생성 (선택적)
  - 첨부파일 테이블 정의
  - 필드: file_id (UUID), file_name, file_type, file_size, file_path, mime_type, entity_type, entity_id
  - _Requirements: 4.1_

---

## Phase 1: 공통코드 (ZEA_CODE) RAP 구현 🔴

### 1.1 ADT Generate ABAP Repository Objects

- [ ] 1.1.1 ZEA_CODE 테이블 선택

  - ADT에서 ZEA_CODE 테이블 우클릭
  - Generate ABAP Repository Objects 선택
  - _Requirements: 11.6_

- [ ] 1.1.2 Generator 설정

  - Generator: ABAP RESTful Application Programming Model: UI Service
  - Package: ZEA_CMM
  - Data Definition Name: ZR_EACODE
  - Description: 공통코드 Root View
  - Behavior Definition: ✅ 체크
  - Service Definition: ✅ 체크
  - Service Binding Type: OData V4 - UI
  - Service Binding Name: ZUI_EACODE_O4
  - _Requirements: 11.6_

- [ ] 1.1.3 생성된 오브젝트 확인
  - ZR_EACODE (Root View)
  - ZC_EACODE (Consumption View)
  - ZR_EACODE.bdef (Behavior Definition)
  - ZBP_R_EACODE (Behavior Implementation)
  - ZUI_EACODE_O4 (Service Definition)
  - ZUI_EACODE_O4 (Service Binding)
  - ZC_EACODE.ddlx (Metadata Extension)
  - Access Control (DCLS)
  - _Requirements: 11.6_

### 1.2 Interface View 생성 (수동)

- [ ] 1.2.1 ZI_EACODE Interface View 생성

  - New → Data Definition
  - Name: ZI_EACODE
  - Description: 공통코드 - 인터페이스 뷰
  - @VDM.viewType: #BASIC
  - @AccessControl.authorizationCheck: #CHECK
  - _Requirements: 11.1, 11.8_

- [ ] 1.2.2 필드 매핑 정의

  - ZEA_CODE 테이블 기반 필드 1:1 매핑
  - 필드명 변환 (snake_case → PascalCase)
  - 한글 주석 추가
  - _Requirements: 11.1, 11.5_

- [ ] 1.2.3 Association 정의

  - \_ParentCode: 상위 코드 연관관계
  - \_Text: 다국어 텍스트 연관관계 (선택적)
  - _Requirements: 11.1, 11.7_

- [ ] 1.2.4 @Semantics 어노테이션 추가

  - @Semantics.user.createdBy: true
  - @Semantics.systemDateTime.createdAt: true
  - @Semantics.user.lastChangedBy: true
  - @Semantics.systemDateTime.lastChangedAt: true
  - @Semantics.systemDateTime.localInstanceLastChangedAt: true
  - _Requirements: 11.1_

- [ ] 1.2.5 활성화 및 검증
  - Ctrl+F3로 활성화
  - 에러 없이 활성화 확인
  - _Requirements: 11.1_

### 1.3 Root View 수정

- [ ] 1.3.1 ZR_EACODE 수정

  - 테이블 직접 참조 제거: `as select from ZEA_CODE` 삭제
  - Interface View 참조로 변경: `as select from ZI_EACODE`
  - _Requirements: 11.2_

- [ ] 1.3.2 Association 추가

  - \_ParentCode: 상위 코드 연관관계 정의
  - `association [0..1] to ZR_EACODE as _ParentCode on $projection.ParentCodeId = _ParentCode.CodeId`
  - _Requirements: 11.2_

- [ ] 1.3.3 활성화 및 검증
  - Ctrl+F3로 활성화
  - _Requirements: 11.2_

### 1.4 Consumption View 수정

- [ ] 1.4.1 ZC_EACODE 수정

  - @Search.searchable: true 추가
  - _Requirements: 11.3, 13.1_

- [ ] 1.4.2 @Search 어노테이션 추가

  - CodeGroup: @Search.defaultSearchElement: true, @Search.fuzzinessThreshold: 0.8
  - CodeValue: @Search.defaultSearchElement: true, @Search.fuzzinessThreshold: 0.8
  - CodeNameKo: @Search.defaultSearchElement: true, @Search.fuzzinessThreshold: 0.8
  - _Requirements: 3.1, 14.5_

- [ ] 1.4.3 Association redirected to 구문 사용

  - `_ParentCode : redirected to ZC_EACODE`
  - _Requirements: 11.3_

- [ ] 1.4.4 활성화 및 검증
  - _Requirements: 11.3_
