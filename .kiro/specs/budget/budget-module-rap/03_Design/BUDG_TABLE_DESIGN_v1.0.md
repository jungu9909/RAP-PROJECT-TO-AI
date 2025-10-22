# 예산 모듈 테이블 설계 (SAP RAP)

## 문서 정보
- **문서명**: 예산 모듈 테이블 설계서
- **작성일**: 2025-10-20
- **작성자**: eAccounting 개발팀
- **버전**: v1.0
- **상태**: 작성 중
- **참조 문서**: COMMON_STD_RAP_DEVELOPMENT_v2.0.md

## 변경 이력
| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| v1.0 | 2025-10-20 | eAccounting 개발팀 | web_kiro design.md 기반 최초 작성 |

---

## 1. 개요

본 문서는 SAP BTP RAP 기반 예산관리시스템의 데이터베이스 테이블 설계를 정의합니다.
web_kiro 프로젝트의 PostgreSQL 테이블을 SAP HANA Database 환경에 맞게 변환하여 작성되었습니다.

**참조 문서**:
- `web_kiro/budget-module/design.md`
- `eAccounting_project/03_Design/03_04_예산/예산_테이블_설계_v1.1.md`

---

## 2. 명명 규칙

### 2.1 테이블 명명 패턴

| 테이블 유형 | 명명 패턴 | 설명 | 예시 |
|------------|-----------|------|------|
| 활성 테이블 | ZEA_BUDG_{엔티티} | 활성 데이터 저장 | ZEA_BUDG_CLASS |
| 드래프트 테이블 | ZEA_BUDG_{엔티티}_D | 드래프트 데이터 저장 | ZEA_BUDG_CLASS_D |
| 로그 테이블 | ZEA_BUDG_{엔티티}_LOG | 변경 이력 저장 | ZEA_BUDG_CLASS_LOG |
| Value Help 테이블 | ZEA_BUDG_{엔티티}_VH | Value Help 데이터 | ZEA_BUDG_VER_VH |

### 2.2 필드 명명 규칙

- 필드명은 모두 소문자로 작성
- 단어 구분은 언더스코어(`_`) 사용
- 키 필드는 `{엔티티}_id` 형식
- 예: `class_id`, `version_id`, `plan_id`

---

## 3. 테이블 설계

### 3.1 예산 분류체계 (ZEA_BUDG_CLASS)

#### 3.1.1 테이블 정의

**목적**: 4레벨 예산 분류체계 (관-항-목-세목) 관리

**web_kiro 원본**: `bud_classifications`

```abap
@EndUserText.label : '예산 분류'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_class {
  key client              : abap.clnt not null;
  key class_id            : sysuuid_x16 not null;
  class_level             : abap.int1 not null;
  class_code              : abap.char(20) not null;
  class_name              : abap.char(100) not null;
  class_name_en           : abap.char(100);
  parent_id               : sysuuid_x16;
  gl_account              : abap.char(20);
  gl_group_id             : abap.char(20);
  is_active               : abap_boolean not null;
  hierarchy_path          : abap.string(500);
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

#### 3.1.2 필드 정의

| 필드명 | 타입 | 길이 | 필수 | 설명 | 비고 |
|--------|------|------|------|------|------|
| client | abap.clnt | 3 | Y | 클라이언트 | 키 필드 |
| class_id | sysuuid_x16 | 16 | Y | 분류 ID | 키 필드, UUID |
| class_level | abap.int1 | 1 | Y | 분류 레벨 | 1:관, 2:항, 3:목, 4:세목 |
| class_code | abap.char | 20 | Y | 분류 코드 | 유니크 제약 |
| class_name | abap.char | 100 | Y | 분류명 | 한글 |
| class_name_en | abap.char | 100 | N | 분류명(영문) | |
| parent_id | sysuuid_x16 | 16 | N | 상위 분류 ID | Self-reference FK |
| gl_account | abap.char | 20 | N | GL 계정 | 4레벨에서만 사용 |
| gl_group_id | abap.char | 20 | N | GL 계정 그룹 | |
| is_active | abap_boolean | 1 | Y | 활성 여부 | 기본값: true |
| hierarchy_path | abap.string | 500 | N | 계층 경로 | 예: "100 > 100-01 > 100-01-01" |
| created_by | abp_creation_user | 12 | N | 생성자 | |
| created_at | abp_creation_tstmpl | 8 | N | 생성일시 | |
| last_changed_by | abp_locinst_lastchange_user | 12 | N | 최종 변경자 | |
| last_changed_at | abp_lastchange_tstmpl | 8 | N | 최종 변경일시 | |
| local_last_changed_at | abp_locinst_lastchange_tstmpl | 8 | N | 로컬 최종 변경일시 | ETag 필드 |

#### 3.1.3 인덱스

```abap
@AbapCatalog.index: [
  { name: 'ZEA_BUDG_CLASS_IDX1',
    unique: true,
    elements: ['class_level', 'class_code'] },
  { name: 'ZEA_BUDG_CLASS_IDX2',
    elements: ['parent_id'] },
  { name: 'ZEA_BUDG_CLASS_IDX3',
    elements: ['is_active'] }
]
```

#### 3.1.4 Foreign Key

```abap
@AbapCatalog.foreignKey.keyType: #NON_KEY
@AbapCatalog.foreignKey.screenCheck: true
foreign key parent_id references zea_budg_class
  field parent_id = class_id;
```

---

### 3.2 예산 버전 (ZEA_BUDG_VER)

#### 3.2.1 테이블 정의

**목적**: 예산 편성 버전 관리

**web_kiro 원본**: `bud_planning_versions`

```abap
@EndUserText.label : '예산 버전'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_ver {
  key client              : abap.clnt not null;
  key version_id          : sysuuid_x16 not null;
  version_code            : abap.char(20) not null;
  version_name            : abap.char(100) not null;
  fiscal_year             : gjahr not null;
  company_code            : bukrs not null;
  version_status          : abap.char(20) not null;
  is_baseline             : abap_boolean not null;
  submitted_at            : abp_creation_tstmpl;
  submitted_by            : abp_creation_user;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

#### 3.2.2 필드 정의

| 필드명 | 타입 | 길이 | 필수 | 설명 | 비고 |
|--------|------|------|------|------|------|
| client | abap.clnt | 3 | Y | 클라이언트 | 키 필드 |
| version_id | sysuuid_x16 | 16 | Y | 버전 ID | 키 필드, UUID |
| version_code | abap.char | 20 | Y | 버전 코드 | 유니크 제약 |
| version_name | abap.char | 100 | Y | 버전명 | |
| fiscal_year | gjahr | 4 | Y | 회계연도 | |
| company_code | bukrs | 4 | Y | 회사 코드 | FK to T001 |
| version_status | abap.char | 20 | Y | 버전 상태 | DRAFT, SUBMITTED, APPROVED |
| is_baseline | abap_boolean | 1 | Y | 기준 버전 여부 | 기본값: false |
| submitted_at | abp_creation_tstmpl | 8 | N | 제출일시 | |
| submitted_by | abp_creation_user | 12 | N | 제출자 | |
| created_by | abp_creation_user | 12 | N | 생성자 | |
| created_at | abp_creation_tstmpl | 8 | N | 생성일시 | |
| last_changed_by | abp_locinst_lastchange_user | 12 | N | 최종 변경자 | |
| last_changed_at | abp_lastchange_tstmpl | 8 | N | 최종 변경일시 | |
| local_last_changed_at | abp_locinst_lastchange_tstmpl | 8 | N | 로컬 최종 변경일시 | ETag 필드 |

---

### 3.3 예산 편성 항목 (ZEA_BUDG_PLAN)

#### 3.3.1 테이블 정의

**목적**: 예산 편성 상세 항목 관리

**web_kiro 원본**: `bud_planning_items_master`

```abap
@EndUserText.label : '예산 편성 항목'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_plan {
  key client                        : abap.clnt not null;
  key plan_id                       : sysuuid_x16 not null;
  version_id                        : sysuuid_x16 not null;
  sap_id                            : abap.char(50);

  @Semantics.currencyCode: true
  gl_account                        : abap.char(20);
  gl_account_name                   : abap.char(100);
  chart_of_accounts                 : abap.char(10);

  company_code                      : bukrs;
  company_code_name                 : abap.char(100);

  cost_center                       : abap.char(20);
  cost_center_name                  : abap.char(100);
  profit_center                     : abap.char(20);
  profit_center_name                : abap.char(100);

  fiscal_year                       : gjahr;
  fiscal_period                     : abap.char(3);
  fiscal_year_variant               : abap.char(2);

  transaction_currency              : waers;
  amount_in_transaction_currency    : abap.curr(15,2);
  company_code_currency             : waers;
  amount_in_company_code_currency   : abap.curr(15,2);

  management_type                   : abap.char(20);
  management_type_name              : abap.char(50);

  is_active                         : abap_boolean not null;
  is_temp                           : abap_boolean not null;
  temp_save_date                    : abp_creation_tstmpl;

  sync_date                         : abp_creation_tstmpl;
  created_by                        : abp_creation_user;
  created_at                        : abp_creation_tstmpl;
  last_changed_by                   : abp_locinst_lastchange_user;
  last_changed_at                   : abp_lastchange_tstmpl;
  local_last_changed_at             : abp_locinst_lastchange_tstmpl;
}
```

#### 3.3.2 필드 정의

| 필드명 | 타입 | 길이 | 필수 | 설명 | 비고 |
|--------|------|------|------|------|------|
| client | abap.clnt | 3 | Y | 클라이언트 | 키 필드 |
| plan_id | sysuuid_x16 | 16 | Y | 편성 항목 ID | 키 필드, UUID |
| version_id | sysuuid_x16 | 16 | Y | 버전 ID | FK to ZEA_BUDG_VER |
| sap_id | abap.char | 50 | N | SAP 원본 ID | SAP 연동용 |
| gl_account | abap.char | 20 | N | GL 계정 | |
| gl_account_name | abap.char | 100 | N | GL 계정명 | |
| chart_of_accounts | abap.char | 10 | N | 계정과목표 | |
| company_code | bukrs | 4 | N | 회사 코드 | |
| company_code_name | abap.char | 100 | N | 회사명 | |
| cost_center | abap.char | 20 | N | 코스트센터 | |
| cost_center_name | abap.char | 100 | N | 코스트센터명 | |
| profit_center | abap.char | 20 | N | 프로핏센터 | |
| profit_center_name | abap.char | 100 | N | 프로핏센터명 | |
| fiscal_year | gjahr | 4 | N | 회계연도 | |
| fiscal_period | abap.char | 3 | N | 회계기간 | |
| fiscal_year_variant | abap.char | 2 | N | 회계연도변형 | |
| transaction_currency | waers | 5 | N | 거래통화 | |
| amount_in_transaction_currency | abap.curr | 15,2 | N | 거래통화 금액 | |
| company_code_currency | waers | 5 | N | 회사통화 | |
| amount_in_company_code_currency | abap.curr | 15,2 | N | 회사통화 금액 | |
| management_type | abap.char | 20 | N | 관리 유형 | |
| management_type_name | abap.char | 50 | N | 관리 유형명 | |
| is_active | abap_boolean | 1 | Y | 활성 여부 | 기본값: true |
| is_temp | abap_boolean | 1 | Y | 임시저장 여부 | 기본값: false |
| temp_save_date | abp_creation_tstmpl | 8 | N | 임시저장 일시 | |
| sync_date | abp_creation_tstmpl | 8 | N | SAP 동기화 일시 | |
| created_by | abp_creation_user | 12 | N | 생성자 | |
| created_at | abp_creation_tstmpl | 8 | N | 생성일시 | |
| last_changed_by | abp_locinst_lastchange_user | 12 | N | 최종 변경자 | |
| last_changed_at | abp_lastchange_tstmpl | 8 | N | 최종 변경일시 | |
| local_last_changed_at | abp_locinst_lastchange_tstmpl | 8 | N | 로컬 최종 변경일시 | ETag 필드 |

---

### 3.4 예산 그룹 (ZEA_BUDG_GRP)

#### 3.4.1 테이블 정의

**목적**: 예산 그룹 관리

**web_kiro 원본**: `bud_groups`

```abap
@EndUserText.label : '예산 그룹'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_grp {
  key client              : abap.clnt not null;
  key group_id            : sysuuid_x16 not null;
  group_code              : abap.char(20) not null;
  group_name              : abap.char(100) not null;
  company_code            : bukrs not null;
  chart_of_accounts       : abap.char(10);
  gl_group_id             : sysuuid_x16;
  display_order           : abap.int4 not null;
  currency_code           : waers not null;
  valid_from              : abap.dats not null;
  valid_to                : abap.dats not null;
  is_active               : abap_boolean not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

---

### 3.5 예산 집행 (ZEA_BUDG_EXEC)

#### 3.5.1 테이블 정의

**목적**: 예산 집행 내역 관리

**web_kiro 원본**: `bud_executions`

```abap
@EndUserText.label : '예산 집행'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_exec {
  key client              : abap.clnt not null;
  key exec_id             : sysuuid_x16 not null;
  plan_id                 : sysuuid_x16 not null;
  exec_date               : abap.dats not null;
  exec_amount             : abap.curr(15,2) not null;
  document_type           : abap.char(20);
  document_number         : abap.char(50);
  description             : abap.string(500);
  sap_document_number     : abap.char(20);
  exec_status             : abap.char(20) not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

---

### 3.6 예산 이월 (ZEA_BUDG_CARRY)

#### 3.6.1 테이블 정의

**목적**: 예산 이월 처리 관리

```abap
@EndUserText.label : '예산 이월'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_carry {
  key client              : abap.clnt not null;
  key carry_id            : sysuuid_x16 not null;
  plan_id                 : sysuuid_x16 not null;
  carry_type              : abap.char(20) not null;
  carry_amount            : abap.curr(15,2) not null;
  from_fiscal_year        : gjahr not null;
  to_fiscal_year          : gjahr not null;
  carry_status            : abap.char(20) not null;
  approval_id             : sysuuid_x16;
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

### 3.7 기간별 예산 배분 (ZEA_BUDG_PERIOD)

#### 3.7.1 테이블 정의

**목적**: 기간별 예산 배분 관리

```abap
@EndUserText.label : '기간별 예산 배분'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_budg_period {
  key client              : abap.clnt not null;
  key period_id           : sysuuid_x16 not null;
  plan_id                 : sysuuid_x16 not null;
  period_type             : abap.char(10) not null;
  period_number           : abap.numc(2) not null;
  allocated_amount        : abap.curr(15,2) not null;
  allocation_method       : abap.char(20) not null;
  weight_percentage       : abap.dec(5,2);
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_locinst_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
}
```

---

## 4. Draft 테이블

Draft-enabled Entity를 위한 Draft 테이블은 SAP RAP 프레임워크가 자동으로 생성합니다.

### 4.1 Draft 테이블 명명 규칙

| 활성 테이블 | Draft 테이블 |
|-----------|-------------|
| ZEA_BUDG_CLASS | ZEA_BUDG_CLASS_D |
| ZEA_BUDG_VER | ZEA_BUDG_VER_D |
| ZEA_BUDG_PLAN | ZEA_BUDG_PLAN_D |
| ZEA_BUDG_GRP | ZEA_BUDG_GRP_D |

### 4.2 Draft 테이블 자동 생성 필드

```abap
draft table zea_budg_class_d
with additional save;
```

자동 생성되는 필드:
- `%is_draft`: Draft 레코드 여부
- `%draft_entity_created_date_time`: Draft 생성일시
- `%draft_entity_last_changed_date_time`: Draft 최종 변경일시

---

## 5. 제약 조건

### 5.1 Unique 제약

```abap
// 예산 분류 코드 유니크
unique index zea_budg_class~01
  class_level, class_code;

// 예산 버전 코드 유니크
unique index zea_budg_ver~01
  fiscal_year, company_code, version_code;
```

### 5.2 Check 제약

```abap
// 예산 분류 레벨 체크
check table zea_budg_class
  class_level between 1 and 4;

// 예산 금액 양수 체크
check table zea_budg_plan
  amount_in_company_code_currency >= 0;
```

---

## 6. 데이터 타입 정의

### 6.1 도메인 정의

```abap
@EndUserText.label : '예산 분류 레벨'
define domain ze_budg_class_level {
  data type : abap.int1;
  fixed values : [
    { value: 1, description: '관' },
    { value: 2, description: '항' },
    { value: 3, description: '목' },
    { value: 4, description: '세목' }
  ];
}

@EndUserText.label : '예산 버전 상태'
define domain ze_budg_version_status {
  data type : abap.char(20);
  fixed values : [
    { value: 'DRAFT', description: '작성 중' },
    { value: 'SUBMITTED', description: '제출됨' },
    { value: 'APPROVED', description: '승인됨' },
    { value: 'REJECTED', description: '반려됨' }
  ];
}

@EndUserText.label : '예산 이월 유형'
define domain ze_budg_carry_type {
  data type : abap.char(20);
  fixed values : [
    { value: 'ACCIDENT', description: '사고이월' },
    { value: 'EXPLICIT', description: '명시이월' },
    { value: 'CONTINUOUS', description: '계속비' }
  ];
}

@EndUserText.label : '배분 방법'
define domain ze_budg_allocation_method {
  data type : abap.char(20);
  fixed values : [
    { value: 'EQUAL', description: '균등배분' },
    { value: 'WEIGHTED', description: '가중치배분' },
    { value: 'HISTORICAL', description: '전년실적' },
    { value: 'MANUAL', description: '수동배분' }
  ];
}
```

---

## 7. 변환 매핑표

### 7.1 web_kiro → SAP RAP 테이블 매핑

| web_kiro 테이블 | SAP RAP 테이블 | 변환 사항 |
|----------------|---------------|----------|
| bud_classifications | ZEA_BUDG_CLASS | UUID 타입 변경, client 필드 추가 |
| bud_planning_versions | ZEA_BUDG_VER | 필드명 축약 |
| bud_planning_items_master | ZEA_BUDG_PLAN | SAP 표준 필드 추가 |
| bud_groups | ZEA_BUDG_GRP | 필드명 축약 |
| bud_executions | ZEA_BUDG_EXEC | 필드명 축약 |
| bud_carryover_headers | ZEA_BUDG_CARRY | 필드명 축약 |
| bud_period_allocations | ZEA_BUDG_PERIOD | 필드명 축약 |

### 7.2 데이터 타입 변환

| web_kiro 타입 | SAP ABAP 타입 | 비고 |
|--------------|--------------|------|
| UUID | sysuuid_x16 | 16바이트 UUID |
| VARCHAR(n) | abap.char(n) | 고정 길이 문자 |
| TEXT | abap.string(n) | 가변 길이 문자 |
| INTEGER | abap.int4 | 4바이트 정수 |
| BOOLEAN | abap_boolean | 'X' or ' ' |
| DECIMAL(p,s) | abap.curr(p,s) | 통화 필드 |
| DATE | abap.dats | YYYYMMDD |
| TIMESTAMP | abp_creation_tstmpl | UTC 타임스탬프 |

---

## 8. 참조 문서

- `web_kiro/budget-module/design.md`
- `eAccounting_project/01_Requirement/COMMON_STD_RAP_DEVELOPMENT_v2.0.md`
- `eAccounting_project/03_Design/03_04_예산/예산_테이블_설계_v1.1.md`

---

## 9. 승인

| 역할 | 이름 | 날짜 | 서명 |
|------|------|------|------|
| 작성자 | eAccounting 개발팀 | 2025-10-20 | |
| 검토자 | | | |
| 승인자 | | | |
