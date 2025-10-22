# 마스터데이터 모듈 설계 문서 (SAP RAP)

## 개요

본 문서는 SAP BTP ABAP Environment 기반 마스터데이터 모듈의 설계를 정의합니다.

SAP 시스템과 OData API 연동을 통해 회사코드, 코스트센터, GL계정, 프로핏센터, WBS 계층구조 등의 마스터데이터를 동기화하고 관리합니다.

### 설계 원칙

1. SAP as Single Source of Truth: SAP를 유일한 진실 공급원으로 사용
2. 읽기 전용 데이터: 마스터데이터는 조회만 가능 (생성/수정/삭제 불가)
3. 공통코드 중앙 관리: 모든 코드성 필드는 ZEA_CODE 테이블 참조
4. SAP RAP 3계층 아키텍처: Interface View -> Root View -> Consumption View
5. 한글 레이블: 모든 사용자 대면 필드는 한글 레이블 사용

### 기술 스택

- 플랫폼: SAP BTP ABAP Environment (Cloud)
- 개발 모델: RAP Managed Scenario
- 데이터베이스: SAP HANA Cloud
- UI: SAP Fiori Elements (OData V4)
- 언어: ABAP Cloud
- 연동: SAP OData API (V2/V4)

## 아키텍처

### SAP RAP 3계층 아키텍처

```
Database Table (ZEA_MD_*)
    |
    v
Interface View (ZI_EAMD*) - 재사용 가능한 데이터 모델
    - Associations (표준, 텍스트, Value Help)
    - 계산 필드
    - WHERE 절 필터링
    |
    v
Root View (ZR_EAMD*) - 트랜잭셔널 동작 레이어
    - Interface View 참조
    - Associations (참조 관계)
    - 비즈니스 로직 오케스트레이션
    |
    v
Consumption View (ZC_EAMD*) - UI 프로젝션
    - UI 전용 필드
    - 리다이렉트된 연관
```

### 패키지 구조

```
ZEACCOUNTING/src/
  ├── zea_dmo/                    # DMO (Domain Model Objects) 패키지
  │   └── zea_dmo_md/             # 마스터데이터 모듈 도메인 객체
  │       ├── domains/            # 도메인 정의 (ZE_MD_*)
  │       └── data_elements/      # 데이터 엘리먼트 (ZE_MD_*)
  │
  └── zea_md/                     # 마스터데이터 모듈 메인 패키지
      ├── tables/                 # 데이터베이스 테이블 (ZEA_MD_*)
      ├── views/                  # CDS Views (ZI_*, ZR_*, ZC_*)
      ├── behaviors/              # Behavior Definitions & Implementations
      ├── services/               # Service Definitions & Bindings
      ├── classes/                # SAP API 연동 클래스
      └── metadata/               # Metadata Extensions (UI Annotations)
```

## 데이터베이스 설계

### 테이블 명명 규칙

- Active 테이블: ZEA*MD*\* (예: ZEA_MD_COMPANY_CODE, ZEA_MD_COST_CENTER)
- 필드명: snake_case 사용
- 공통코드 참조: \*\_code_id (예: status_code_id)
- 플래그: is\_\* (예: is_active, is_balance_sheet_account)

### 테이블 목록

#### 1. ZEA_MD_COMPANY_CODE (회사코드)

목적: SAP 회사코드 마스터 데이터 관리

주요 필드:

- company_code_id (PK): 회사코드 ID (UUID)
- company_code: 회사코드 (SAP Key, 유니크)
- company_name: 회사명
- currency_code: 통화 코드
- country_code: 국가 코드
- city: 도시
- address: 주소
- status_code_id: 상태 코드 (공통코드 참조: MD_STATUS)
- sync_date: 동기화 일시
- sap_last_modified: SAP 최종 수정일

Draft 지원: 아니오 (읽기 전용)

외래키:

- status_code_id -> ZEA_CODE.code_id

유니크 제약조건:

- company_code (유니크)

#### 2. ZEA_MD_COST_CENTER (코스트센터)

목적: SAP 코스트센터 마스터 데이터 관리

주요 필드:

- cost_center_id (PK): 코스트센터 ID (UUID)
- cost_center_code: 코스트센터 코드 (SAP Key)
- cost_center_name: 코스트센터명
- company_code: 회사코드 (외래키)
- controlling_area: 관리영역
- valid_from: 유효시작일
- valid_to: 유효종료일
- status_code_id: 상태 코드 (공통코드 참조: MD_STATUS)
- responsible_person: 담당자
- description: 설명
- sync_date: 동기화 일시
- sap_last_modified: SAP 최종 수정일

Draft 지원: 아니오 (읽기 전용)

외래키:

- company_code -> ZEA_MD_COMPANY_CODE.company_code
- status_code_id -> ZEA_CODE.code_id

유니크 제약조건:

- (cost_center_code, company_code) 복합 유니크

#### 3. ZEA_MD_GL_ACCOUNT (GL계정)

목적: SAP GL계정 마스터 데이터 관리

주요 필드:

- gl_account_id (PK): GL계정 ID (UUID)
- gl_account_code: GL계정 코드 (SAP Key)
- gl_account_name: 계정명
- chart_of_accounts: 계정과목표
- gl_account_group: 계정그룹
- account_type_code_id: 계정 유형 코드 (공통코드 참조)
- external_account: 외부 계정
- is_balance_sheet_account: 대차대조표 계정 여부
- is_profit_loss_account: 손익계산서 계정 여부
- status_code_id: 상태 코드 (공통코드 참조: MD_STATUS)
- description: 설명
- sync_date: 동기화 일시
- sap_last_modified: SAP 최종 수정일

Draft 지원: 아니오 (읽기 전용)

외래키:

- account_type_code_id -> ZEA_CODE.code_id
- status_code_id -> ZEA_CODE.code_id

유니크 제약조건:

- (gl_account_code, chart_of_accounts) 복합 유니크

#### 4. ZEA_MD_PROFIT_CENTER (프로핏센터)

목적: SAP 프로핏센터 마스터 데이터 관리

주요 필드:

- profit_center_id (PK): 프로핏센터 ID (UUID)
- profit_center_code: 프로핏센터 코드 (SAP Key)
- profit_center_name: 프로핏센터명
- controlling_area: 관리영역
- segment: 세그먼트
- valid_from: 유효시작일
- valid_to: 유효종료일
- status_code_id: 상태 코드 (공통코드 참조: MD_STATUS)
- responsible_person: 담당자
- description: 설명
- sync_date: 동기화 일시
- sap_last_modified: SAP 최종 수정일

Draft 지원: 아니오 (읽기 전용)

외래키:

- status_code_id -> ZEA_CODE.code_id

유니크 제약조건:

- (profit_center_code, controlling_area) 복합 유니크

#### 5. ZEA_MD_WBS_ELEMENT (WBS 요소)

목적: SAP WBS 요소 마스터 데이터 관리

주요 필드:

- wbs_element_id (PK): WBS 요소 ID (UUID)
- wbs_element_code: WBS 요소 코드 (SAP Key)
- wbs_element_internal_id: 내부 ID
- wbs_element_external_id: 외부 ID
- project_internal_id: 프로젝트 내부 ID
- project_external_id: 프로젝트 외부 ID
- wbs_description: WBS 설명
- parent_wbs_element_id: 상위 WBS 요소 ID (자기 참조)
- wbs_level: 계층 레벨
- wbs_path: 계층 경로 (Materialized Path)
- company_code: 회사코드
- controlling_area: 관리영역
- profit_center: 프로핏센터
- functional_area: 기능영역
- responsible_cost_center: 책임 코스트센터
- applicant_name: 신청자
- plant: 플랜트
- project_type: 프로젝트 유형
- is_statistical_wbs: 통계 WBS 여부
- is_billing_element: 청구 요소 여부
- status_code_id: 상태 코드 (공통코드 참조: MD_STATUS)
- sync_date: 동기화 일시
- sap_last_modified: SAP 최종 수정일

Draft 지원: 아니오 (읽기 전용)

외래키:

- parent_wbs_element_id -> ZEA_MD_WBS_ELEMENT.wbs_element_id
- status_code_id -> ZEA_CODE.code_id

유니크 제약조건:

- wbs_element_code (유니크)

#### 6. ZEA_SYNC_LOG (동기화 로그)

목적: SAP 동기화 이력 추적

주요 필드:

- sync_log_id (PK): 동기화 로그 ID (UUID)
- entity_type_code_id: 엔티티 타입 코드 (공통코드 참조: MD_ENTITY_TYPE)
- sync_status_code_id: 동기화 상태 코드 (공통코드 참조: MD_SYNC_STATUS)
- total_records: 총 레코드 수
- success_count: 성공 건수
- failed_count: 실패 건수
- duration_seconds: 소요 시간 (초)
- error_message: 오류 메시지
- error_detail: 오류 상세 (JSON)
- started_by: 시작자
- started_at: 시작 시간
- completed_at: 완료 시간

Draft 지원: 아니오 (읽기 전용)

외래키:

- entity_type_code_id -> ZEA_CODE.code_id
- sync_status_code_id -> ZEA_CODE.code_id

## 도메인 및 데이터 엘리먼트 설계

### 도메인 정의

| 도메인명                | 데이터 타입 | 길이 | 설명             |
| ----------------------- | ----------- | ---- | ---------------- |
| ZE_MD_COMPANY_CODE      | CHAR        | 4    | 회사코드         |
| ZE_MD_COMPANY_NAME      | CHAR        | 100  | 회사명           |
| ZE_MD_CURRENCY_CODE     | CHAR        | 3    | 통화 코드        |
| ZE_MD_COUNTRY_CODE      | CHAR        | 2    | 국가 코드        |
| ZE_MD_CITY              | CHAR        | 50   | 도시             |
| ZE_MD_ADDRESS           | CHAR        | 200  | 주소             |
| ZE_MD_COST_CENTER_CODE  | CHAR        | 10   | 코스트센터 코드  |
| ZE_MD_COST_CENTER_NAME  | CHAR        | 100  | 코스트센터명     |
| ZE_MD_CONTROLLING_AREA  | CHAR        | 4    | 관리영역         |
| ZE_MD_RESPONSIBLE       | CHAR        | 50   | 담당자           |
| ZE_MD_GL_ACCOUNT_CODE   | CHAR        | 10   | GL계정 코드      |
| ZE_MD_GL_ACCOUNT_NAME   | CHAR        | 100  | GL계정명         |
| ZE_MD_CHART_OF_ACCOUNTS | CHAR        | 4    | 계정과목표       |
| ZE_MD_ACCOUNT_GROUP     | CHAR        | 10   | 계정그룹         |
| ZE_MD_EXTERNAL_ACCOUNT  | CHAR        | 10   | 외부 계정        |
| ZE_MD_PROFIT_CENTER     | CHAR        | 10   | 프로핏센터 코드  |
| ZE_MD_PROFIT_CENTER_NM  | CHAR        | 100  | 프로핏센터명     |
| ZE_MD_SEGMENT           | CHAR        | 10   | 세그먼트         |
| ZE_MD_WBS_ELEMENT       | CHAR        | 24   | WBS 요소 코드    |
| ZE_MD_WBS_INTERNAL_ID   | CHAR        | 8    | WBS 내부 ID      |
| ZE_MD_WBS_EXTERNAL_ID   | CHAR        | 24   | WBS 외부 ID      |
| ZE_MD_PROJECT_ID        | CHAR        | 24   | 프로젝트 ID      |
| ZE_MD_WBS_DESCRIPTION   | CHAR        | 60   | WBS 설명         |
| ZE_MD_WBS_LEVEL         | INT1        | -    | WBS 레벨 (1-10)  |
| ZE_MD_WBS_PATH          | CHAR        | 500  | WBS 경로         |
| ZE_MD_FUNCTIONAL_AREA   | CHAR        | 16   | 기능영역         |
| ZE_MD_PLANT             | CHAR        | 4    | 플랜트           |
| ZE_MD_PROJECT_TYPE      | CHAR        | 4    | 프로젝트 유형    |
| ZE_MD_APPLICANT_NAME    | CHAR        | 50   | 신청자           |
| ZE_MD_SYNC_DATE         | TIMESTAMPL  | -    | 동기화 일시      |
| ZE_MD_SAP_LAST_MODIFIED | TIMESTAMPL  | -    | SAP 최종 수정일  |
| ZE_MD_TOTAL_RECORDS     | INT4        | -    | 총 레코드 수     |
| ZE_MD_SUCCESS_COUNT     | INT4        | -    | 성공 건수        |
| ZE_MD_FAILED_COUNT      | INT4        | -    | 실패 건수        |
| ZE_MD_DURATION_SECONDS  | INT4        | -    | 소요 시간 (초)   |
| ZE_MD_ERROR_MESSAGE     | CHAR        | 500  | 오류 메시지      |
| ZE_MD_ERROR_DETAIL      | STRING      | 0    | 오류 상세 (JSON) |

### 데이터 엘리먼트 정의

| 데이터 엘리먼트         | 도메인                  | 필드 레이블 (한글) | 필드 레이블 (영문) |
| ----------------------- | ----------------------- | ------------------ | ------------------ |
| ZE_MD_COMPANY_CODE      | ZE_MD_COMPANY_CODE      | 회사코드           | Company Code       |
| ZE_MD_COMPANY_NAME      | ZE_MD_COMPANY_NAME      | 회사명             | Company Name       |
| ZE_MD_CURRENCY_CODE     | ZE_MD_CURRENCY_CODE     | 통화 코드          | Currency Code      |
| ZE_MD_COUNTRY_CODE      | ZE_MD_COUNTRY_CODE      | 국가 코드          | Country Code       |
| ZE_MD_CITY              | ZE_MD_CITY              | 도시               | City               |
| ZE_MD_ADDRESS           | ZE_MD_ADDRESS           | 주소               | Address            |
| ZE_MD_COST_CENTER_CODE  | ZE_MD_COST_CENTER_CODE  | 코스트센터 코드    | Cost Center Code   |
| ZE_MD_COST_CENTER_NAME  | ZE_MD_COST_CENTER_NAME  | 코스트센터명       | Cost Center Name   |
| ZE_MD_CONTROLLING_AREA  | ZE_MD_CONTROLLING_AREA  | 관리영역           | Controlling Area   |
| ZE_MD_RESPONSIBLE       | ZE_MD_RESPONSIBLE       | 담당자             | Responsible Person |
| ZE_MD_GL_ACCOUNT_CODE   | ZE_MD_GL_ACCOUNT_CODE   | GL계정 코드        | GL Account Code    |
| ZE_MD_GL_ACCOUNT_NAME   | ZE_MD_GL_ACCOUNT_NAME   | GL계정명           | GL Account Name    |
| ZE_MD_CHART_OF_ACCOUNTS | ZE_MD_CHART_OF_ACCOUNTS | 계정과목표         | Chart of Accounts  |
| ZE_MD_ACCOUNT_GROUP     | ZE_MD_ACCOUNT_GROUP     | 계정그룹           | Account Group      |
| ZE_MD_EXTERNAL_ACCOUNT  | ZE_MD_EXTERNAL_ACCOUNT  | 외부 계정          | External Account   |
| ZE_MD_PROFIT_CENTER     | ZE_MD_PROFIT_CENTER     | 프로핏센터 코드    | Profit Center Code |
| ZE_MD_PROFIT_CENTER_NM  | ZE_MD_PROFIT_CENTER_NM  | 프로핏센터명       | Profit Center Name |
| ZE_MD_SEGMENT           | ZE_MD_SEGMENT           | 세그먼트           | Segment            |
| ZE_MD_WBS_ELEMENT       | ZE_MD_WBS_ELEMENT       | WBS 요소 코드      | WBS Element Code   |
| ZE_MD_WBS_INTERNAL_ID   | ZE_MD_WBS_INTERNAL_ID   | WBS 내부 ID        | WBS Internal ID    |
| ZE_MD_WBS_EXTERNAL_ID   | ZE_MD_WBS_EXTERNAL_ID   | WBS 외부 ID        | WBS External ID    |
| ZE_MD_PROJECT_ID        | ZE_MD_PROJECT_ID        | 프로젝트 ID        | Project ID         |
| ZE_MD_WBS_DESCRIPTION   | ZE_MD_WBS_DESCRIPTION   | WBS 설명           | WBS Description    |
| ZE_MD_WBS_LEVEL         | ZE_MD_WBS_LEVEL         | WBS 레벨           | WBS Level          |
| ZE_MD_WBS_PATH          | ZE_MD_WBS_PATH          | WBS 경로           | WBS Path           |
| ZE_MD_FUNCTIONAL_AREA   | ZE_MD_FUNCTIONAL_AREA   | 기능영역           | Functional Area    |
| ZE_MD_PLANT             | ZE_MD_PLANT             | 플랜트             | Plant              |
| ZE_MD_PROJECT_TYPE      | ZE_MD_PROJECT_TYPE      | 프로젝트 유형      | Project Type       |
| ZE_MD_APPLICANT_NAME    | ZE_MD_APPLICANT_NAME    | 신청자             | Applicant Name     |
| ZE_MD_SYNC_DATE         | ZE_MD_SYNC_DATE         | 동기화 일시        | Sync Date          |
| ZE_MD_SAP_LAST_MODIFIED | ZE_MD_SAP_LAST_MODIFIED | SAP 최종 수정일    | SAP Last Modified  |
| ZE_MD_TOTAL_RECORDS     | ZE_MD_TOTAL_RECORDS     | 총 레코드 수       | Total Records      |
| ZE_MD_SUCCESS_COUNT     | ZE_MD_SUCCESS_COUNT     | 성공 건수          | Success Count      |
| ZE_MD_FAILED_COUNT      | ZE_MD_FAILED_COUNT      | 실패 건수          | Failed Count       |
| ZE_MD_DURATION_SECONDS  | ZE_MD_DURATION_SECONDS  | 소요 시간 (초)     | Duration (Seconds) |
| ZE_MD_ERROR_MESSAGE     | ZE_MD_ERROR_MESSAGE     | 오류 메시지        | Error Message      |
| ZE_MD_ERROR_DETAIL      | ZE_MD_ERROR_DETAIL      | 오류 상세          | Error Detail       |

## CDS View 설계

### 명명 규칙

- Interface View: ZI_EAMD\* (예: ZI_EAMDCOMPANYCODE, ZI_EAMDCOSTCENTER)
- Root View: ZR_EAMD\* (예: ZR_EAMDCOMPANYCODE, ZR_EAMDCOSTCENTER)
- Consumption View: ZC_EAMD\* (예: ZC_EAMDCOMPANYCODE, ZC_EAMDCOSTCENTER)

### 1. 회사코드 CDS Views

#### ZI_EAMDCOMPANYCODE (Interface View)

```cds
@EndUserText.label: '회사코드 - Interface'
define view entity ZI_EAMDCOMPANYCODE
  as select from zea_md_company_code
  association [0..1] to ZI_EACODE as _Status on $projection.StatusCodeId = _Status.CodeId
{
  key company_code_id as CompanyCodeId,
  company_code as CompanyCode,
  company_name as CompanyName,
  currency_code as CurrencyCode,
  country_code as CountryCode,
  city as City,
  address as Address,
  status_code_id as StatusCodeId,
  sync_date as SyncDate,
  sap_last_modified as SapLastModified,

  // Associations
  _Status,

  // Administrative fields
  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,
  @Semantics.user.lastChangedBy: true
  last_changed_by as LastChangedBy,
  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt,
  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt
}
```

#### ZR_EAMDCOMPANYCODE (Root View)

```cds
@EndUserText.label: '회사코드 - Root'
@AccessControl.authorizationCheck: #CHECK
define root view entity ZR_EAMDCOMPANYCODE
  provider contract transactional_query
  as projection on ZI_EAMDCOMPANYCODE
{
  key CompanyCodeId,
  CompanyCode,
  CompanyName,
  CurrencyCode,
  CountryCode,
  City,
  Address,
  StatusCodeId,
  SyncDate,
  SapLastModified,
  CreatedBy,
  CreatedAt,
  LastChangedBy,
  LastChangedAt,
  LocalLastChangedAt,

  // Associations
  _Status
}
```

#### ZC_EAMDCOMPANYCODE (Consumption View)

```cds
@EndUserText.label: '회사코드 - Consumption'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_EAMDCOMPANYCODE
  provider contract transactional_query
  as projection on ZR_EAMDCOMPANYCODE
{
  key CompanyCodeId,
  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: 0.8
  CompanyCode,
  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: 0.8
  CompanyName,
  CurrencyCode,
  CountryCode,
  City,
  Address,
  StatusCodeId,
  SyncDate,
  SapLastModified,
  CreatedBy,
  CreatedAt,
  LastChangedBy,
  LastChangedAt,
  LocalLastChangedAt,

  // Redirected Associations
  _Status : redirected to ZC_EACODE
}
```

### 2. 코스트센터 CDS Views

#### ZI_EAMDCOSTCENTER (Interface View)

```cds
@EndUserText.label: '코스트센터 - Interface'
define view entity ZI_EAMDCOSTCENTER
  as select from zea_md_cost_center
  association [0..1] to ZI_EAMDCOMPANYCODE as _CompanyCode on $projection.CompanyCode = _CompanyCode.CompanyCode
  association [0..1] to ZI_EACODE as _Status on $projection.StatusCodeId = _Status.CodeId
{
  key cost_center_id as CostCenterId,
  cost_center_code as CostCenterCode,
  cost_center_name as CostCenterName,
  company_code as CompanyCode,
  controlling_area as ControllingArea,
  valid_from as ValidFrom,
  valid_to as ValidTo,
  status_code_id as StatusCodeId,
  responsible_person as ResponsiblePerson,
  description as Description,
  sync_date as SyncDate,
  sap_last_modified as SapLastModified,

  // Associations
  _CompanyCode,
  _Status,

  // Administrative fields
  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,
  @Semantics.user.lastChangedBy: true
  last_changed_by as LastChangedBy,
  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt,
  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt
}
```

### 3. GL계정 CDS Views

#### ZI_EAMDGLACCOUNT (Interface View)

```cds
@EndUserText.label: 'GL계정 - Interface'
define view entity ZI_EAMDGLACCOUNT
  as select from zea_md_gl_account
  association [0..1] to ZI_EACODE as _AccountType on $projection.AccountTypeCodeId = _AccountType.CodeId
  association [0..1] to ZI_EACODE as _Status on $projection.StatusCodeId = _Status.CodeId
{
  key gl_account_id as GlAccountId,
  gl_account_code as GlAccountCode,
  gl_account_name as GlAccountName,
  chart_of_accounts as ChartOfAccounts,
  gl_account_group as GlAccountGroup,
  account_type_code_id as AccountTypeCodeId,
  external_account as ExternalAccount,
  is_balance_sheet_account as IsBalanceSheetAccount,
  is_profit_loss_account as IsProfitLossAccount,
  status_code_id as StatusCodeId,
  description as Description,
  sync_date as SyncDate,
  sap_last_modified as SapLastModified,

  // Associations
  _AccountType,
  _Status,

  // Administrative fields
  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,
  @Semantics.user.lastChangedBy: true
  last_changed_by as LastChangedBy,
  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt,
  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt
}
```

### 4. 프로핏센터 CDS Views

#### ZI_EAMDPROFITCENTER (Interface View)

```cds
@EndUserText.label: '프로핏센터 - Interface'
define view entity ZI_EAMDPROFITCENTER
  as select from zea_md_profit_center
  association [0..1] to ZI_EACODE as _Status on $projection.StatusCodeId = _Status.CodeId
{
  key profit_center_id as ProfitCenterId,
  profit_center_code as ProfitCenterCode,
  profit_center_name as ProfitCenterName,
  controlling_area as ControllingArea,
  segment as Segment,
  valid_from as ValidFrom,
  valid_to as ValidTo,
  status_code_id as StatusCodeId,
  responsible_person as ResponsiblePerson,
  description as Description,
  sync_date as SyncDate,
  sap_last_modified as SapLastModified,

  // Associations
  _Status,

  // Administrative fields
  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,
  @Semantics.user.lastChangedBy: true
  last_changed_by as LastChangedBy,
  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt,
  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt
}
```

### 5. WBS 요소 CDS Views

#### ZI_EAMDWBSELEMENT (Interface View)

```cds
@EndUserText.label: 'WBS 요소 - Interface'
define view entity ZI_EAMDWBSELEMENT
  as select from zea_md_wbs_element
  association [0..1] to ZI_EAMDWBSELEMENT as _ParentWbs on $projection.ParentWbsElementId = _ParentWbs.WbsElementId
  association [0..1] to ZI_EACODE as _Status on $projection.StatusCodeId = _Status.CodeId
{
  key wbs_element_id as WbsElementId,
  wbs_element_code as WbsElementCode,
  wbs_element_internal_id as WbsElementInternalId,
  wbs_element_external_id as WbsElementExternalId,
  project_internal_id as ProjectInternalId,
  project_external_id as ProjectExternalId,
  wbs_description as WbsDescription,
  parent_wbs_element_id as ParentWbsElementId,
  wbs_level as WbsLevel,
  wbs_path as WbsPath,
  company_code as CompanyCode,
  controlling_area as ControllingArea,
  profit_center as ProfitCenter,
  functional_area as FunctionalArea,
  responsible_cost_center as ResponsibleCostCenter,
  applicant_name as ApplicantName,
  plant as Plant,
  project_type as ProjectType,
  is_statistical_wbs as IsStatisticalWbs,
  is_billing_element as IsBillingElement,
  status_code_id as StatusCodeId,
  sync_date as SyncDate,
  sap_last_modified as SapLastModified,

  // Associations
  _ParentWbs,
  _Status,

  // Administrative fields
  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,
  @Semantics.user.lastChangedBy: true
  last_changed_by as LastChangedBy,
  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt,
  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt
}
```

## Behavior 설계

### 1. 회사코드 Behavior (ZR_EAMDCOMPANYCODE)

```cds
managed;
strict ( 2 );

define behavior for ZR_EAMDCOMPANYCODE alias CompanyCode
persistent table zea_md_company_code
lock master total etag LastChangedAt
authorization master ( global )
etag master LocalLastChangedAt
{
  // 읽기 전용 - 생성/수정/삭제 불가
  field ( readonly )
    CompanyCodeId,
    CompanyCode,
    CompanyName,
    CurrencyCode,
    CountryCode,
    City,
    Address,
    StatusCodeId,
    SyncDate,
    SapLastModified,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,
    LocalLastChangedAt;

  mapping for zea_md_company_code
  {
    CompanyCodeId = company_code_id;
    CompanyCode = company_code;
    CompanyName = company_name;
    CurrencyCode = currency_code;
    CountryCode = country_code;
    City = city;
    Address = address;
    StatusCodeId = status_code_id;
    SyncDate = sync_date;
    SapLastModified = sap_last_modified;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### 2. 코스트센터 Behavior (ZR_EAMDCOSTCENTER)

```cds
managed;
strict ( 2 );

define behavior for ZR_EAMDCOSTCENTER alias CostCenter
persistent table zea_md_cost_center
lock master total etag LastChangedAt
authorization master ( global )
etag master LocalLastChangedAt
{
  // 읽기 전용
  field ( readonly )
    CostCenterId,
    CostCenterCode,
    CostCenterName,
    CompanyCode,
    ControllingArea,
    ValidFrom,
    ValidTo,
    StatusCodeId,
    ResponsiblePerson,
    Description,
    SyncDate,
    SapLastModified,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,
    LocalLastChangedAt;

  mapping for zea_md_cost_center
  {
    CostCenterId = cost_center_id;
    CostCenterCode = cost_center_code;
    CostCenterName = cost_center_name;
    CompanyCode = company_code;
    ControllingArea = controlling_area;
    ValidFrom = valid_from;
    ValidTo = valid_to;
    StatusCodeId = status_code_id;
    ResponsiblePerson = responsible_person;
    Description = description;
    SyncDate = sync_date;
    SapLastModified = sap_last_modified;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### 3. GL계정 Behavior (ZR_EAMDGLACCOUNT)

```cds
managed;
strict ( 2 );

define behavior for ZR_EAMDGLACCOUNT alias GlAccount
persistent table zea_md_gl_account
lock master total etag LastChangedAt
authorization master ( global )
etag master LocalLastChangedAt
{
  // 읽기 전용
  field ( readonly )
    GlAccountId,
    GlAccountCode,
    GlAccountName,
    ChartOfAccounts,
    GlAccountGroup,
    AccountTypeCodeId,
    ExternalAccount,
    IsBalanceSheetAccount,
    IsProfitLossAccount,
    StatusCodeId,
    Description,
    SyncDate,
    SapLastModified,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,
    LocalLastChangedAt;

  mapping for zea_md_gl_account
  {
    GlAccountId = gl_account_id;
    GlAccountCode = gl_account_code;
    GlAccountName = gl_account_name;
    ChartOfAccounts = chart_of_accounts;
    GlAccountGroup = gl_account_group;
    AccountTypeCodeId = account_type_code_id;
    ExternalAccount = external_account;
    IsBalanceSheetAccount = is_balance_sheet_account;
    IsProfitLossAccount = is_profit_loss_account;
    StatusCodeId = status_code_id;
    Description = description;
    SyncDate = sync_date;
    SapLastModified = sap_last_modified;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### 4. 프로핏센터 Behavior (ZR_EAMDPROFITCENTER)

```cds
managed;
strict ( 2 );

define behavior for ZR_EAMDPROFITCENTER alias ProfitCenter
persistent table zea_md_profit_center
lock master total etag LastChangedAt
authorization master ( global )
etag master LocalLastChangedAt
{
  // 읽기 전용
  field ( readonly )
    ProfitCenterId,
    ProfitCenterCode,
    ProfitCenterName,
    ControllingArea,
    Segment,
    ValidFrom,
    ValidTo,
    StatusCodeId,
    ResponsiblePerson,
    Description,
    SyncDate,
    SapLastModified,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,
    LocalLastChangedAt;

  mapping for zea_md_profit_center
  {
    ProfitCenterId = profit_center_id;
    ProfitCenterCode = profit_center_code;
    ProfitCenterName = profit_center_name;
    ControllingArea = controlling_area;
    Segment = segment;
    ValidFrom = valid_from;
    ValidTo = valid_to;
    StatusCodeId = status_code_id;
    ResponsiblePerson = responsible_person;
    Description = description;
    SyncDate = sync_date;
    SapLastModified = sap_last_modified;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### 5. WBS 요소 Behavior (ZR_EAMDWBSELEMENT)

```cds
managed;
strict ( 2 );

define behavior for ZR_EAMDWBSELEMENT alias WbsElement
persistent table zea_md_wbs_element
lock master total etag LastChangedAt
authorization master ( global )
etag master LocalLastChangedAt
{
  // 읽기 전용
  field ( readonly )
    WbsElementId,
    WbsElementCode,
    WbsElementInternalId,
    WbsElementExternalId,
    ProjectInternalId,
    ProjectExternalId,
    WbsDescription,
    ParentWbsElementId,
    WbsLevel,
    WbsPath,
    CompanyCode,
    ControllingArea,
    ProfitCenter,
    FunctionalArea,
    ResponsibleCostCenter,
    ApplicantName,
    Plant,
    ProjectType,
    IsStatisticalWbs,
    IsBillingElement,
    StatusCodeId,
    SyncDate,
    SapLastModified,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,
    LocalLastChangedAt;

  mapping for zea_md_wbs_element
  {
    WbsElementId = wbs_element_id;
    WbsElementCode = wbs_element_code;
    WbsElementInternalId = wbs_element_internal_id;
    WbsElementExternalId = wbs_element_external_id;
    ProjectInternalId = project_internal_id;
    ProjectExternalId = project_external_id;
    WbsDescription = wbs_description;
    ParentWbsElementId = parent_wbs_element_id;
    WbsLevel = wbs_level;
    WbsPath = wbs_path;
    CompanyCode = company_code;
    ControllingArea = controlling_area;
    ProfitCenter = profit_center;
    FunctionalArea = functional_area;
    ResponsibleCostCenter = responsible_cost_center;
    ApplicantName = applicant_name;
    Plant = plant;
    ProjectType = project_type;
    IsStatisticalWbs = is_statistical_wbs;
    IsBillingElement = is_billing_element;
    StatusCodeId = status_code_id;
    SyncDate = sync_date;
    SapLastModified = sap_last_modified;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

## UI Annotations 설계

### 1. 회사코드 UI (ZC_EAMDCOMPANYCODE.ddlx)

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '회사코드',
    typeNamePlural: '회사코드 목록',
    title: { type: #STANDARD, value: 'CompanyName' }
  },
  presentationVariant: [{
    sortOrder: [{ by: 'CompanyCode', direction: #ASC }],
    visualizations: [{type: #AS_LINEITEM}]
  }]
}
annotate view ZC_EAMDCOMPANYCODE with
{
  @UI.facet: [
    {
      id: 'BasicInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    },
    {
      id: 'SyncInfo',
      purpose: #STANDARD,
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'SyncInfo',
      label: '동기화 정보',
      position: 20
    }
  ]

  @UI.hidden: true
  CompanyCodeId;

  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }],
    selectionField: [{ position: 10 }]
  }
  @EndUserText.label: '회사코드'
  CompanyCode;

  @UI: {
    lineItem: [{ position: 20, importance: #HIGH }],
    identification: [{ position: 20 }]
  }
  @EndUserText.label: '회사명'
  CompanyName;

  @UI: {
    lineItem: [{ position: 30, importance: #MEDIUM }],
    identification: [{ position: 30 }],
    selectionField: [{ position: 20 }]
  }
  @EndUserText.label: '통화'
  CurrencyCode;

  @UI: {
    lineItem: [{ position: 40, importance: #MEDIUM }],
    identification: [{ position: 40 }]
  }
  @EndUserText.label: '국가'
  CountryCode;

  @UI: {
    identification: [{ position: 50 }]
  }
  @EndUserText.label: '도시'
  City;

  @UI: {
    identification: [{ position: 60 }]
  }
  @EndUserText.label: '주소'
  Address;

  @UI: {
    lineItem: [{ position: 50, importance: #HIGH }],
    identification: [{ position: 70 }],
    selectionField: [{ position: 30 }]
  }
  @EndUserText.label: '상태'
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZI_EACODE', element: 'CodeId' }
  }]
  StatusCodeId;

  @UI: {
    fieldGroup: [{ qualifier: 'SyncInfo', position: 10 }]
  }
  @EndUserText.label: '동기화 일시'
  SyncDate;

  @UI: {
    fieldGroup: [{ qualifier: 'SyncInfo', position: 20 }]
  }
  @EndUserText.label: 'SAP 최종 수정일'
  SapLastModified;
}
```

### 2. 코스트센터 UI (ZC_EAMDCOSTCENTER.ddlx)

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '코스트센터',
    typeNamePlural: '코스트센터 목록',
    title: { type: #STANDARD, value: 'CostCenterName' }
  },
  presentationVariant: [{
    sortOrder: [{ by: 'CostCenterCode', direction: #ASC }],
    visualizations: [{type: #AS_LINEITEM}]
  }]
}
annotate view ZC_EAMDCOSTCENTER with
{
  @UI.facet: [
    {
      id: 'BasicInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    },
    {
      id: 'ValidityInfo',
      purpose: #STANDARD,
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'ValidityInfo',
      label: '유효 기간',
      position: 20
    },
    {
      id: 'SyncInfo',
      purpose: #STANDARD,
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'SyncInfo',
      label: '동기화 정보',
      position: 30
    }
  ]

  @UI.hidden: true
  CostCenterId;

  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }],
    selectionField: [{ position: 10 }]
  }
  @EndUserText.label: '코스트센터 코드'
  CostCenterCode;

  @UI: {
    lineItem: [{ position: 20, importance: #HIGH }],
    identification: [{ position: 20 }]
  }
  @EndUserText.label: '코스트센터명'
  CostCenterName;

  @UI: {
    lineItem: [{ position: 30, importance: #MEDIUM }],
    identification: [{ position: 30 }],
    selectionField: [{ position: 20 }]
  }
  @EndUserText.label: '회사코드'
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZC_EAMDCOMPANYCODE', element: 'CompanyCode' }
  }]
  CompanyCode;

  @UI: {
    identification: [{ position: 40 }],
    selectionField: [{ position: 30 }]
  }
  @EndUserText.label: '관리영역'
  ControllingArea;

  @UI: {
    fieldGroup: [{ qualifier: 'ValidityInfo', position: 10 }]
  }
  @EndUserText.label: '유효시작일'
  ValidFrom;

  @UI: {
    fieldGroup: [{ qualifier: 'ValidityInfo', position: 20 }]
  }
  @EndUserText.label: '유효종료일'
  ValidTo;

  @UI: {
    lineItem: [{ position: 40, importance: #HIGH }],
    identification: [{ position: 50 }],
    selectionField: [{ position: 40 }]
  }
  @EndUserText.label: '상태'
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZI_EACODE', element: 'CodeId' }
  }]
  StatusCodeId;

  @UI: {
    identification: [{ position: 60 }]
  }
  @EndUserText.label: '담당자'
  ResponsiblePerson;

  @UI: {
    identification: [{ position: 70 }]
  }
  @EndUserText.label: '설명'
  Description;

  @UI: {
    fieldGroup: [{ qualifier: 'SyncInfo', position: 10 }]
  }
  @EndUserText.label: '동기화 일시'
  SyncDate;
}
```

## SAP OData API 연동 설계

### SAP API 클라이언트 클래스

#### ZCL_SAP_ODATA_CLIENT (SAP OData 클라이언트)

```abap
CLASS zcl_sap_odata_client DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    TYPES:
      BEGIN OF ty_sync_result,
        total_records    TYPE i,
        success_count    TYPE i,
        failed_count     TYPE i,
        duration_seconds TYPE i,
        error_message    TYPE string,
      END OF ty_sync_result.

    METHODS constructor
      IMPORTING
        iv_base_url TYPE string
        iv_username TYPE string
        iv_password TYPE string.

    METHODS sync_company_codes
      RETURNING VALUE(rs_result) TYPE ty_sync_result.

    METHODS sync_cost_centers
      IMPORTING iv_company_code  TYPE ze_md_company_code OPTIONAL
      RETURNING VALUE(rs_result) TYPE ty_sync_result.

    METHODS sync_gl_accounts
      IMPORTING iv_chart_of_accounts TYPE ze_md_chart_of_accounts OPTIONAL
      RETURNING VALUE(rs_result)     TYPE ty_sync_result.

    METHODS sync_profit_centers
      IMPORTING iv_controlling_area TYPE ze_md_controlling_area OPTIONAL
      RETURNING VALUE(rs_result)    TYPE ty_sync_result.

    METHODS sync_wbs_elements
      IMPORTING iv_project_id    TYPE ze_md_project_id OPTIONAL
      RETURNING VALUE(rs_result) TYPE ty_sync_result.

  PRIVATE SECTION.
    DATA:
      mv_base_url TYPE string,
      mv_username TYPE string,
      mv_password TYPE string,
      mo_http_client TYPE REF TO if_web_http_client.

    METHODS create_http_client
      RETURNING VALUE(ro_client) TYPE REF TO if_web_http_client.

    METHODS execute_odata_request
      IMPORTING
        iv_entity_set      TYPE string
        iv_filter          TYPE string OPTIONAL
        iv_select          TYPE string OPTIONAL
      RETURNING
        VALUE(rv_response) TYPE string
      RAISING
        cx_web_http_client_error.

    METHODS parse_company_code_response
      IMPORTING iv_json_response TYPE string
      RETURNING VALUE(rt_data)   TYPE STANDARD TABLE.

    METHODS upsert_company_codes
      IMPORTING it_data TYPE STANDARD TABLE.

    METHODS log_sync_result
      IMPORTING
        iv_entity_type TYPE sysuuid_x16
        iv_status      TYPE sysuuid_x16
        is_result      TYPE ty_sync_result.
ENDCLASS.

CLASS zcl_sap_odata_client IMPLEMENTATION.
  METHOD constructor.
    mv_base_url = iv_base_url.
    mv_username = iv_username.
    mv_password = iv_password.
  ENDMETHOD.

  METHOD sync_company_codes.
    DATA: lv_start_time TYPE timestampl,
          lv_end_time   TYPE timestampl,
          lv_response   TYPE string,
          lt_data       TYPE STANDARD TABLE.

    TRY.
        " 시작 시간 기록
        GET TIME STAMP FIELD lv_start_time.

        " SAP OData API 호출
        lv_response = execute_odata_request(
          iv_entity_set = 'A_CompanyCode'
          iv_select     = 'CompanyCode,CompanyCodeName,Currency,Country,CityName,StreetName'
        ).

        " JSON 파싱
        lt_data = parse_company_code_response( lv_response ).

        " 데이터베이스 저장 (UPSERT)
        upsert_company_codes( lt_data ).

        " 종료 시간 기록
        GET TIME STAMP FIELD lv_end_time.

        " 결과 설정
        rs_result-total_records = lines( lt_data ).
        rs_result-success_count = lines( lt_data ).
        rs_result-failed_count = 0.
        rs_result-duration_seconds = lv_end_time - lv_start_time.

      CATCH cx_web_http_client_error INTO DATA(lx_error).
        rs_result-error_message = lx_error->get_text( ).
        rs_result-failed_count = 1.
    ENDTRY.

    " 동기화 로그 기록
    log_sync_result(
      iv_entity_type = 'COMPANY_CODE'  " 공통코드 참조
      iv_status      = 'SUCCESS'       " 공통코드 참조
      is_result      = rs_result
    ).
  ENDMETHOD.

  METHOD create_http_client.
    " HTTP 클라이언트 생성 로직
    " SAP BTP 환경에서 Destination 사용
  ENDMETHOD.

  METHOD execute_odata_request.
    " OData 요청 실행 로직
    " 재시도 로직 포함 (최대 3회)
  ENDMETHOD.
ENDCLASS.
```

### SAP API 엔드포인트

| 엔티티     | SAP API 엔드포인트          | OData 버전 |
| ---------- | --------------------------- | ---------- |
| 회사코드   | /API_COMPANYCODE_SRV        | V2         |
| 코스트센터 | /API_COSTCENTER_SRV         | V2         |
| GL계정     | /API_GLACCOUNT_SRV          | V2         |
| 프로핏센터 | /API_PROFITCENTER_SRV       | V2         |
| WBS 요소   | /API_ENTERPRISE_PROJECT_SRV | V2         |

### 동기화 프로세스

```
1. SAP API 호출
   ↓
2. JSON 응답 파싱
   ↓
3. 데이터 검증 (필수 필드 체크)
   ↓
4. 배치 처리 (1000건 단위)
   ↓
5. UPSERT (INSERT or UPDATE)
   ↓
6. 동기화 로그 기록
```

## Service 설계

### Service Definition (ZUI_EAMD_O4)

```cds
@EndUserText.label: '마스터데이터 서비스'
define service ZUI_EAMD_O4 {
  expose ZC_EAMDCOMPANYCODE as CompanyCode;
  expose ZC_EAMDCOSTCENTER as CostCenter;
  expose ZC_EAMDGLACCOUNT as GlAccount;
  expose ZC_EAMDPROFITCENTER as ProfitCenter;
  expose ZC_EAMDWBSELEMENT as WbsElement;
  expose ZC_EACODE as Code;
}
```

### Service Binding

- 이름: ZUI_EAMD_O4
- 타입: OData V4 - UI
- Service Definition: ZUI_EAMD_O4

## 에러 처리

### 에러 메시지 클래스

메시지 클래스: ZEA_MD

주요 메시지:

| 메시지 번호 | 메시지 텍스트                                    | 타입 |
| ----------- | ------------------------------------------------ | ---- |
| 001         | SAP 동기화 중 오류가 발생했습니다: &1            | E    |
| 002         | SAP 시스템 연결 시간이 초과되었습니다            | E    |
| 003         | &1건의 마스터데이터가 동기화되었습니다           | S    |
| 004         | 동기화 중 &1건 성공, &2건 실패                   | W    |
| 005         | SAP API 인증에 실패했습니다                      | E    |
| 006         | 필수 필드가 누락되었습니다: &1                   | E    |
| 007         | 대량 데이터 내보내기는 시간이 소요될 수 있습니다 | I    |
| 008         | 동기화가 24시간 이상 되지 않았습니다             | W    |

## 성능 최적화

### 인덱스 전략

1. ZEA_MD_COMPANY_CODE

   - company_code (유니크 인덱스)
   - (status_code_id, sync_date) 복합 인덱스

2. ZEA_MD_COST_CENTER

   - (cost_center_code, company_code) 복합 유니크 인덱스
   - (company_code, status_code_id) 복합 인덱스
   - (valid_from, valid_to) 복합 인덱스

3. ZEA_MD_GL_ACCOUNT

   - (gl_account_code, chart_of_accounts) 복합 유니크 인덱스
   - (status_code_id, is_balance_sheet_account) 복합 인덱스
   - (status_code_id, is_profit_loss_account) 복합 인덱스

4. ZEA_MD_PROFIT_CENTER

   - (profit_center_code, controlling_area) 복합 유니크 인덱스
   - (status_code_id, valid_from, valid_to) 복합 인덱스

5. ZEA_MD_WBS_ELEMENT

   - wbs_element_code (유니크 인덱스)
   - parent_wbs_element_id (인덱스)
   - (wbs_level, status_code_id) 복합 인덱스

6. ZEA_SYNC_LOG
   - (entity_type_code_id, started_at) 복합 인덱스
   - sync_status_code_id (인덱스)

### 캐싱 전략

- 마스터데이터는 SAP HANA 캐싱 활용
- 자주 조회되는 회사코드, 코스트센터는 애플리케이션 레벨 캐싱
- 캐시 TTL: 1시간

### 배치 처리

- SAP API 호출 시 1000건 단위 배치 처리
- 데이터베이스 UPSERT 시 1000건 단위 배치 처리
- 트랜잭션 보장

## 보안 설계

### Authorization Object

- ZEA_MD: 마스터데이터 모듈 접근 제어
  - ACTVT: 활동 (03=표시)
  - MD_ENTITY: 엔티티 타입

### Access Control

모든 CDS View에 Access Control 적용:

```cds
@AccessControl.authorizationCheck: #CHECK
@MappingRole: true
define role ZEA_MD_ROLE {
  grant select on ZC_EAMDCOMPANYCODE
    where ( StatusCodeId = 'ACTIVE' );
}
```

## 공통코드 그룹 정의

### MD_STATUS (마스터데이터 상태)

| 코드 값  | 코드 이름 (한글) | 코드 이름 (영문) | 설명        |
| -------- | ---------------- | ---------------- | ----------- |
| ACTIVE   | 활성             | Active           | 활성 상태   |
| INACTIVE | 비활성           | Inactive         | 비활성 상태 |
| BLOCKED  | 차단             | Blocked          | 차단 상태   |
| DELETED  | 삭제             | Deleted          | 삭제 상태   |

### MD_SYNC_STATUS (동기화 상태)

| 코드 값     | 코드 이름 (한글) | 코드 이름 (영문) | 설명           |
| ----------- | ---------------- | ---------------- | -------------- |
| SUCCESS     | 성공             | Success          | 동기화 성공    |
| FAILED      | 실패             | Failed           | 동기화 실패    |
| IN_PROGRESS | 진행 중          | In Progress      | 동기화 진행 중 |

### MD_ENTITY_TYPE (엔티티 타입)

| 코드 값       | 코드 이름 (한글) | 코드 이름 (영문) | 설명              |
| ------------- | ---------------- | ---------------- | ----------------- |
| COMPANY_CODE  | 회사코드         | Company Code     | 회사코드 엔티티   |
| COST_CENTER   | 코스트센터       | Cost Center      | 코스트센터 엔티티 |
| GL_ACCOUNT    | GL계정           | GL Account       | GL계정 엔티티     |
| PROFIT_CENTER | 프로핏센터       | Profit Center    | 프로핏센터 엔티티 |
| WBS_ELEMENT   | WBS 요소         | WBS Element      | WBS 요소 엔티티   |

---

작성일: 2025-01-22
작성자: Kiro AI Assistant
버전: 1.0.0
