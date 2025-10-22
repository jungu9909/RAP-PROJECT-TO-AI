# 예산 모듈 테이블 설계 (SAP RAP) - 데이터 엘리먼트 적용

## 문서 정보
- **문서명**: 예산 모듈 테이블 설계서 (데이터 엘리먼트 기반)
- **작성일**: 2025-10-20
- **작성자**: eAccounting 개발팀
- **버전**: v2.0
- **상태**: 작성 중
- **참조 문서**: COMMON_STD_RAP_DEVELOPMENT_v2.0.md, BUDG_DOMAIN_DATAELEMENT_v1.0.md

## 변경 이력
| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| v1.0 | 2025-10-20 | eAccounting 개발팀 | web_kiro design.md 기반 최초 작성 |
| v2.0 | 2025-10-20 | eAccounting 개발팀 | 도메인 및 데이터 엘리먼트 적용 |

---

## 1. 개요

SAP RAP에서 테이블 필드는 반드시 데이터 엘리먼트를 통해 정의되어야 합니다.
본 문서는 도메인과 데이터 엘리먼트를 명시적으로 정의한 테이블 설계입니다.

**참조 문서**:
- `BUDG_DOMAIN_DATAELEMENT_v1.0.md` (도메인 및 데이터 엘리먼트 정의)
- `eAccountingDevGuide/ZEACCOUNTING/src/zea_dmo/` (기존 도메인/데이터 엘리먼트)

---

## 2. 테이블 설계

### 2.1 예산 분류체계 (ZEA_BUDG_CLASS)

#### 2.1.1 테이블 정의 (데이터 엘리먼트 기반)

```abap
@EndUserText.label : '예산 분류'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_class {
  key client              : mandt not null;
  key class_id            : ze_budg_class_id not null;
  class_level             : ze_budg_class_lvl not null;
  class_code              : ze_budg_class_code not null;
  class_name              : ze_budg_class_name not null;
  class_name_en           : ze_budg_class_name;
  parent_id               : ze_budg_class_id;
  gl_account              : saknr;
  gl_group_id             : ze_code_id;
  is_active               : ze_flag not null;
  hierarchy_path          : ze_budg_hier_path;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

#### 2.1.2 필드 정의 (데이터 엘리먼트 상세)

| 필드명 | 데이터 엘리먼트 | 도메인 | 타입 | 길이 | 필수 | 설명 |
|--------|----------------|--------|------|------|------|------|
| client | MANDT | CLNT | CLNT | 3 | Y | 클라이언트 |
| class_id | ZE_BUDG_CLASS_ID | SYSUUID_X16 | RAW | 16 | Y | 분류 ID (UUID) |
| class_level | ZE_BUDG_CLASS_LVL | ZE_BUDG_CLASS_LVL | INT1 | 3 | Y | 분류 레벨 (1-4) |
| class_code | ZE_BUDG_CLASS_CODE | ZE_CODE_ID | CHAR | 20 | Y | 분류 코드 |
| class_name | ZE_BUDG_CLASS_NAME | ZE_DESC | CHAR | 100 | Y | 분류명 (한글) |
| class_name_en | ZE_BUDG_CLASS_NAME | ZE_DESC | CHAR | 100 | N | 분류명 (영문) |
| parent_id | ZE_BUDG_CLASS_ID | SYSUUID_X16 | RAW | 16 | N | 상위 분류 ID |
| gl_account | SAKNR | SAKNR | CHAR | 10 | N | GL 계정 |
| gl_group_id | ZE_CODE_ID | ZE_CODE_ID | CHAR | 20 | N | GL 계정 그룹 |
| is_active | ZE_FLAG | ZE_FLAG | CHAR | 1 | Y | 활성 여부 |
| hierarchy_path | ZE_BUDG_HIER_PATH | ZE_BUDG_HIER_PATH | CHAR | 500 | N | 계층 경로 |
| created_by | ABP_CREATION_USER | ABP_CREATION_USER | CHAR | 12 | N | 생성자 |
| created_at | ABP_CREATION_TSTMPL | ABP_CREATION_TSTMPL | DEC | 21,7 | N | 생성일시 |
| last_changed_by | ABP_LOCINST_LASTCHANGE_USER | ABP_LOCINST_LASTCHANGE_USER | CHAR | 12 | N | 최종 변경자 |
| last_changed_at | ABP_LASTCHANGE_TSTMPL | ABP_LASTCHANGE_TSTMPL | DEC | 21,7 | N | 최종 변경일시 |
| local_last_changed_at | ABP_LOCINST_LASTCHANGE_TSTMPL | ABP_LOCINST_LASTCHANGE_TSTMPL | DEC | 21,7 | N | 로컬 최종 변경일시 (ETag) |

#### 2.1.3 인덱스

```abap
@AbapCatalog.index: [
  { name: 'ZEA_BUDG_CLASS~01',
    unique: true,
    elements: ['class_level', 'class_code'] },
  { name: 'ZEA_BUDG_CLASS~02',
    elements: ['parent_id'] },
  { name: 'ZEA_BUDG_CLASS~03',
    elements: ['is_active'] }
]
```

#### 2.1.4 Foreign Key

```abap
@AbapCatalog.foreignKey: [
  { name: 'ZEA_BUDG_CLASS_FK1',
    checkTable: 'ZEA_BUDG_CLASS',
    foreignKeyField: 'parent_id',
    keyType: #NON_KEY }
]
```

---

### 2.2 예산 버전 (ZEA_BUDG_VER)

#### 2.2.1 테이블 정의 (데이터 엘리먼트 기반)

```abap
@EndUserText.label : '예산 버전'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_ver {
  key client              : mandt not null;
  key version_id          : ze_budg_ver_id not null;
  version_code            : ze_code_id not null;
  version_name            : ze_desc not null;
  fiscal_year             : gjahr not null;
  company_code            : bukrs not null;
  version_status          : ze_budg_ver_stat not null;
  is_baseline             : ze_flag not null;
  submitted_at            : abp_creation_tstmpl;
  submitted_by            : abp_creation_user;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

#### 2.2.2 필드 정의 (데이터 엘리먼트 상세)

| 필드명 | 데이터 엘리먼트 | 도메인 | 타입 | 길이 | 필수 | 설명 |
|--------|----------------|--------|------|------|------|------|
| client | MANDT | CLNT | CLNT | 3 | Y | 클라이언트 |
| version_id | ZE_BUDG_VER_ID | SYSUUID_X16 | RAW | 16 | Y | 버전 ID (UUID) |
| version_code | ZE_CODE_ID | ZE_CODE_ID | CHAR | 20 | Y | 버전 코드 |
| version_name | ZE_DESC | ZE_DESC | CHAR | 100 | Y | 버전명 |
| fiscal_year | GJAHR | GJAHR | NUMC | 4 | Y | 회계연도 |
| company_code | BUKRS | BUKRS | CHAR | 4 | Y | 회사 코드 |
| version_status | ZE_BUDG_VER_STAT | ZE_BUDG_VER_STAT | CHAR | 20 | Y | 버전 상태 |
| is_baseline | ZE_FLAG | ZE_FLAG | CHAR | 1 | Y | 기준 버전 여부 |
| submitted_at | ABP_CREATION_TSTMPL | ABP_CREATION_TSTMPL | DEC | 21,7 | N | 제출일시 |
| submitted_by | ABP_CREATION_USER | ABP_CREATION_USER | CHAR | 12 | N | 제출자 |
| created_by | ABP_CREATION_USER | ABP_CREATION_USER | CHAR | 12 | N | 생성자 |
| created_at | ABP_CREATION_TSTMPL | ABP_CREATION_TSTMPL | DEC | 21,7 | N | 생성일시 |
| last_changed_by | ABP_LOCINST_LASTCHANGE_USER | ABP_LOCINST_LASTCHANGE_USER | CHAR | 12 | N | 최종 변경자 |
| last_changed_at | ABP_LASTCHANGE_TSTMPL | ABP_LASTCHANGE_TSTMPL | DEC | 21,7 | N | 최종 변경일시 |
| local_last_changed_at | ABP_LOCINST_LASTCHANGE_TSTMPL | ABP_LOCINST_LASTCHANGE_TSTMPL | DEC | 21,7 | N | 로컬 최종 변경일시 (ETag) |

#### 2.2.3 인덱스

```abap
@AbapCatalog.index: [
  { name: 'ZEA_BUDG_VER~01',
    unique: true,
    elements: ['fiscal_year', 'company_code', 'version_code'] },
  { name: 'ZEA_BUDG_VER~02',
    elements: ['version_status'] }
]
```

---

### 2.3 예산 편성 항목 (ZEA_BUDG_PLAN)

#### 2.3.1 테이블 정의 (데이터 엘리먼트 기반)

```abap
@EndUserText.label : '예산 편성 항목'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_plan {
  key client                        : mandt not null;
  key plan_id                       : ze_budg_plan_id not null;
  version_id                        : ze_budg_ver_id not null;
  sap_id                            : ze_code_id;

  gl_account                        : saknr;
  gl_account_name                   : ze_desc;
  chart_of_accounts                 : ze_ch_of_act;

  company_code                      : bukrs;
  company_code_name                 : ze_desc;

  cost_center                       : kostl;
  cost_center_name                  : ze_desc;
  profit_center                     : prctr;
  profit_center_name                : ze_desc;

  fiscal_year                       : gjahr;
  fiscal_period                     : monat;
  fiscal_year_variant               : periv;

  @Semantics.currencyCode: true
  transaction_currency              : waers;
  @Semantics.amount.currencyCode: 'transaction_currency'
  amount_in_transaction_currency    : ze_amount;
  @Semantics.currencyCode: true
  company_code_currency             : waers;
  @Semantics.amount.currencyCode: 'company_code_currency'
  amount_in_company_code_currency   : ze_amount;

  management_type                   : ze_budg_mgmt_ty;
  management_type_name              : ze_desc;

  is_active                         : ze_flag not null;
  is_temp                           : ze_flag not null;
  temp_save_date                    : abp_creation_tstmpl;

  sync_date                         : abp_creation_tstmpl;
  created_by                        : abp_creation_user;
  created_at                        : abp_creation_tstmpl;
  last_changed_by                   : abp_locinst_lastchange_user;
  last_changed_at                   : abp_lastchange_tstmpl;
  local_last_changed_at             : abp_locinst_lastchange_tstmpl;
}
```

#### 2.3.2 필드 정의 (데이터 엘리먼트 상세)

| 필드명 | 데이터 엘리먼트 | 도메인 | 타입 | 길이 | 필수 | 설명 |
|--------|----------------|--------|------|------|------|------|
| client | MANDT | CLNT | CLNT | 3 | Y | 클라이언트 |
| plan_id | ZE_BUDG_PLAN_ID | SYSUUID_X16 | RAW | 16 | Y | 편성 항목 ID |
| version_id | ZE_BUDG_VER_ID | SYSUUID_X16 | RAW | 16 | Y | 버전 ID |
| sap_id | ZE_CODE_ID | ZE_CODE_ID | CHAR | 20 | N | SAP 원본 ID |
| gl_account | SAKNR | SAKNR | CHAR | 10 | N | GL 계정 |
| gl_account_name | ZE_DESC | ZE_DESC | CHAR | 100 | N | GL 계정명 |
| chart_of_accounts | ZE_CH_OF_ACT | ZE_CH_OF_ACT | CHAR | 10 | N | 계정과목표 |
| company_code | BUKRS | BUKRS | CHAR | 4 | N | 회사 코드 |
| company_code_name | ZE_DESC | ZE_DESC | CHAR | 100 | N | 회사명 |
| cost_center | KOSTL | KOSTL | CHAR | 10 | N | 코스트센터 |
| cost_center_name | ZE_DESC | ZE_DESC | CHAR | 100 | N | 코스트센터명 |
| profit_center | PRCTR | PRCTR | CHAR | 10 | N | 프로핏센터 |
| profit_center_name | ZE_DESC | ZE_DESC | CHAR | 100 | N | 프로핏센터명 |
| fiscal_year | GJAHR | GJAHR | NUMC | 4 | N | 회계연도 |
| fiscal_period | MONAT | MONAT | NUMC | 2 | N | 회계기간 |
| fiscal_year_variant | PERIV | PERIV | CHAR | 2 | N | 회계연도변형 |
| transaction_currency | WAERS | WAERS | CUKY | 5 | N | 거래통화 |
| amount_in_transaction_currency | ZE_AMOUNT | ZE_AMOUNT | CURR | 23,2 | N | 거래통화 금액 |
| company_code_currency | WAERS | WAERS | CUKY | 5 | N | 회사통화 |
| amount_in_company_code_currency | ZE_AMOUNT | ZE_AMOUNT | CURR | 23,2 | N | 회사통화 금액 |
| management_type | ZE_BUDG_MGMT_TY | ZE_BUDG_MGMT_TY | CHAR | 20 | N | 관리 유형 |
| management_type_name | ZE_DESC | ZE_DESC | CHAR | 100 | N | 관리 유형명 |
| is_active | ZE_FLAG | ZE_FLAG | CHAR | 1 | Y | 활성 여부 |
| is_temp | ZE_FLAG | ZE_FLAG | CHAR | 1 | Y | 임시저장 여부 |
| temp_save_date | ABP_CREATION_TSTMPL | ABP_CREATION_TSTMPL | DEC | 21,7 | N | 임시저장 일시 |
| sync_date | ABP_CREATION_TSTMPL | ABP_CREATION_TSTMPL | DEC | 21,7 | N | SAP 동기화 일시 |
| created_by | ABP_CREATION_USER | ABP_CREATION_USER | CHAR | 12 | N | 생성자 |
| created_at | ABP_CREATION_TSTMPL | ABP_CREATION_TSTMPL | DEC | 21,7 | N | 생성일시 |
| last_changed_by | ABP_LOCINST_LASTCHANGE_USER | ABP_LOCINST_LASTCHANGE_USER | CHAR | 12 | N | 최종 변경자 |
| last_changed_at | ABP_LASTCHANGE_TSTMPL | ABP_LASTCHANGE_TSTMPL | DEC | 21,7 | N | 최종 변경일시 |
| local_last_changed_at | ABP_LOCINST_LASTCHANGE_TSTMPL | ABP_LOCINST_LASTCHANGE_TSTMPL | DEC | 21,7 | N | 로컬 최종 변경일시 (ETag) |

---

### 2.4 예산 그룹 (ZEA_BUDG_GRP)

#### 2.4.1 테이블 정의 (데이터 엘리먼트 기반)

```abap
@EndUserText.label : '예산 그룹'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_grp {
  key client              : mandt not null;
  key group_id            : ze_budg_grp_id not null;
  group_code              : ze_code_id not null;
  group_name              : ze_budg_grp_name not null;
  company_code            : bukrs not null;
  chart_of_accounts       : ze_ch_of_act;
  gl_group_id             : ze_budg_grp_id;
  display_order           : ze_disp_ord not null;
  @Semantics.currencyCode: true
  currency_code           : waers not null;
  valid_from              : datum not null;
  valid_to                : datum not null;
  is_active               : ze_flag not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

---

### 2.5 예산 집행 (ZEA_BUDG_EXEC)

#### 2.5.1 테이블 정의 (데이터 엘리먼트 기반)

```abap
@EndUserText.label : '예산 집행'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_exec {
  key client              : mandt not null;
  key exec_id             : ze_budg_exec_id not null;
  plan_id                 : ze_budg_plan_id not null;
  exec_date               : datum not null;
  @Semantics.amount.currencyCode: 'currency_code'
  exec_amount             : ze_amount not null;
  @Semantics.currencyCode: true
  currency_code           : waers not null;
  document_type           : ze_budg_doc_ty;
  document_number         : ze_code_id;
  description             : ze_desc;
  sap_document_number     : belnr_d;
  exec_status             : ze_budg_exec_stat not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

---

### 2.6 예산 이월 (ZEA_BUDG_CARRY)

#### 2.6.1 테이블 정의 (데이터 엘리먼트 기반)

```abap
@EndUserText.label : '예산 이월'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_carry {
  key client              : mandt not null;
  key carry_id            : ze_budg_carry_id not null;
  plan_id                 : ze_budg_plan_id not null;
  carry_type              : ze_budg_carry_ty not null;
  @Semantics.amount.currencyCode: 'currency_code'
  carry_amount            : ze_amount not null;
  @Semantics.currencyCode: true
  currency_code           : waers not null;
  from_fiscal_year        : gjahr not null;
  to_fiscal_year          : gjahr not null;
  carry_status            : ze_budg_ver_stat not null;
  approval_id             : ze_code_id;
  approved_at             : abp_creation_tstmpl;
  approved_by             : abp_creation_user;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

---

### 2.7 기간별 예산 배분 (ZEA_BUDG_PERIOD)

#### 2.7.1 테이블 정의 (데이터 엘리먼트 기반)

```abap
@EndUserText.label : '기간별 예산 배분'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_period {
  key client              : mandt not null;
  key period_id           : ze_budg_period_id not null;
  plan_id                 : ze_budg_plan_id not null;
  period_type             : ze_budg_period_ty not null;
  period_number           : numc2 not null;
  @Semantics.amount.currencyCode: 'currency_code'
  allocated_amount        : ze_amount not null;
  @Semantics.currencyCode: true
  currency_code           : waers not null;
  allocation_method       : ze_budg_alloc_mth not null;
  weight_percentage       : ze_budg_weight;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

---

## 3. 신규 데이터 엘리먼트 요약

### 3.1 예산 모듈 전용 데이터 엘리먼트

| 데이터 엘리먼트 | 도메인 | 설명 | 상태 |
|----------------|--------|------|------|
| ZE_BUDG_CLASS_ID | SYSUUID_X16 | 예산 분류 ID | 신규 생성 필요 |
| ZE_BUDG_CLASS_LVL | ZE_BUDG_CLASS_LVL | 예산 분류 레벨 | 신규 생성 필요 |
| ZE_BUDG_CLASS_CODE | ZE_CODE_ID | 예산 분류 코드 | 신규 생성 필요 |
| ZE_BUDG_CLASS_NAME | ZE_DESC | 예산 분류명 | 신규 생성 필요 |
| ZE_BUDG_VER_ID | SYSUUID_X16 | 예산 버전 ID | 신규 생성 필요 |
| ZE_BUDG_VER_STAT | ZE_BUDG_VER_STAT | 예산 버전 상태 | 신규 생성 필요 |
| ZE_BUDG_PLAN_ID | SYSUUID_X16 | 예산 편성 항목 ID | 신규 생성 필요 |
| ZE_BUDG_GRP_ID | SYSUUID_X16 | 예산 그룹 ID | 신규 생성 필요 |
| ZE_BUDG_EXEC_ID | SYSUUID_X16 | 예산 집행 ID | 신규 생성 필요 |
| ZE_BUDG_CARRY_ID | SYSUUID_X16 | 예산 이월 ID | 신규 생성 필요 |
| ZE_BUDG_PERIOD_ID | SYSUUID_X16 | 기간별 배분 ID | 신규 생성 필요 |
| ZE_BUDG_HIER_PATH | ZE_BUDG_HIER_PATH | 계층 경로 | 신규 생성 필요 |
| ZE_BUDG_MGMT_TY | ZE_BUDG_MGMT_TY | 관리 유형 | 신규 생성 필요 |
| ZE_BUDG_DOC_TY | ZE_BUDG_DOC_TY | 문서 유형 | 신규 생성 필요 |
| ZE_BUDG_EXEC_STAT | ZE_BUDG_EXEC_STAT | 집행 상태 | 신규 생성 필요 |
| ZE_BUDG_CARRY_TY | ZE_BUDG_CARRY_TY | 이월 유형 | 신규 생성 필요 |
| ZE_BUDG_PERIOD_TY | ZE_BUDG_PERIOD_TY | 기간 유형 | 신규 생성 필요 |
| ZE_BUDG_ALLOC_MTH | ZE_BUDG_ALLOC_MTH | 배분 방법 | 신규 생성 필요 |
| ZE_BUDG_WEIGHT | ZE_BUDG_WEIGHT | 가중치 | 신규 생성 필요 |

### 3.2 기존 데이터 엘리먼트 재사용

| 데이터 엘리먼트 | 도메인 | 설명 | 사용처 |
|----------------|--------|------|--------|
| ZE_AMOUNT | ZE_AMOUNT | 금액 | amount_in_transaction_currency, exec_amount, carry_amount |
| ZE_DESC | ZE_DESC | 설명 | class_name, version_name, group_name, description |
| ZE_CODE_ID | ZE_CODE_ID | 코드 ID | version_code, group_code, sap_id, document_number |
| ZE_FLAG | ZE_FLAG | 플래그 | is_active, is_baseline, is_temp |
| ZE_DISP_ORD | ZE_DISP_ORD | 표시 순서 | display_order |
| ZE_CH_OF_ACT | ZE_CH_OF_ACT | 계정과목표 | chart_of_accounts |
| ZE_BUDG_GRP_NAME | ZE_BUDG_GRP_NAME | 예산 그룹명 | group_name |

### 3.3 SAP 표준 데이터 엘리먼트

| 데이터 엘리먼트 | 도메인 | 설명 | 사용처 |
|----------------|--------|------|--------|
| MANDT | CLNT | 클라이언트 | client |
| SAKNR | SAKNR | GL 계정 | gl_account |
| BUKRS | BUKRS | 회사 코드 | company_code |
| KOSTL | KOSTL | 코스트센터 | cost_center |
| PRCTR | PRCTR | 프로핏센터 | profit_center |
| GJAHR | GJAHR | 회계연도 | fiscal_year, from_fiscal_year, to_fiscal_year |
| MONAT | MONAT | 회계기간 | fiscal_period |
| PERIV | PERIV | 회계연도변형 | fiscal_year_variant |
| WAERS | WAERS | 통화 | transaction_currency, company_code_currency, currency_code |
| DATUM | DATUM | 날짜 | exec_date, valid_from, valid_to |
| BELNR_D | BELNR_D | 문서번호 | sap_document_number |
| NUMC2 | NUMC2 | 숫자 2자리 | period_number |

---

## 4. 참조 문서

- `BUDG_DOMAIN_DATAELEMENT_v1.0.md` (도메인 및 데이터 엘리먼트 정의)
- `web_kiro/budget-module/design.md` (원본 설계)
- `eAccounting_project/01_Requirement/COMMON_STD_RAP_DEVELOPMENT_v2.0.md` (RAP 표준)
- `eAccountingDevGuide/ZEACCOUNTING/src/zea_dmo/` (기존 도메인/데이터 엘리먼트)

---

## 5. 승인

| 역할 | 이름 | 날짜 | 서명 |
|------|------|------|------|
| 작성자 | eAccounting 개발팀 | 2025-10-20 | |
| 검토자 | | | |
| 승인자 | | | |
