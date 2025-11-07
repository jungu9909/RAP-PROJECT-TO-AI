# 예산 모듈 (SAP Public Cloud RAP 버전)

## 개요

본 프로젝트는 SAP S/4HANA Public Cloud 환경에서 RAP(RESTful ABAP Programming)을 활용한 예산 관리 시스템 설계 문서입니다. SAP BTP 버전과 달리, Public Cloud 환경의 특성과 SAP 표준 통합 기능을 최대한 활용합니다.

## 프로젝트 정보

- **프로젝트명**: Budget Management System (SAP Public Cloud RAP)
- **원본 프로젝트**: budget-module-rap (SAP BTP 버전)
- **기술 스택**: SAP S/4HANA Public Cloud, ABAP RAP, CDS Views, Fiori Elements
- **작성일**: 2025-11-06
- **작성자**: eAccounting 개발팀

## 배경

SAP BTP ABAP Environment 기반으로 설계된 예산 모듈을 SAP S/4HANA Public Cloud 환경에 맞게 재설계하였습니다. Public Cloud는 BTP보다 더 많은 SAP 표준 기능과 통합 시나리오를 지원하므로, 이러한 장점을 활용하여 더욱 강력한 시스템을 구축할 수 있습니다.

## 중요: SAP Public Cloud 접근 제약사항

**SAP Public Cloud에서는 데이터베이스 테이블에 직접 접근할 수 없습니다.**

모든 SAP 표준 마스터 데이터는 **SAP가 공개한 Released CDS Interface View**를 통해서만 접근해야 합니다:

- ❌ `SELECT FROM t001` (직접 테이블 접근 불가)
- ✅ `SELECT FROM I_CompanyCode` (Released CDS View 사용)

이는 SAP Public Cloud의 핵심 설계 원칙으로, 업그레이드 호환성과 API 안정성을 보장하기 위함입니다.

## SAP 표준 Financial Planning API 활용

SAP Public Cloud는 예산 관리를 위한 표준 OData API를 제공합니다:

### 제공 API

1. **API_FINPLANNINGENTRYITEM_SRV** - 예산편성 조회
   - 재무 계획 항목 읽기
   - 필터링 및 검색
   - 집계 데이터 조회

2. **API_FINPLANNINGDATA_SRV** - 예산편성 저장
   - 예산 증액 (Increase)
   - 예산 감액 (Decrease)
   - 예산 대체 (Repost)
   - CRUD 작업

### 권장 접근법: 하이브리드 모델

```
[커스텀 UI/UX + 한국 특화 기능]
         ↕ 통합 레이어
[SAP 표준 Financial Planning API]
```

**장점**:
- SAP 검증된 로직 활용
- 업그레이드 호환성
- 개발 시간 단축
- 한국 특화 기능 추가 가능

**상세 가이드**: [@SAP_FINANCIAL_PLANNING_API.md](./SAP_FINANCIAL_PLANNING_API.md)

## SAP BTP vs SAP Public Cloud 주요 차이점

### 1. 네이밍 컨벤션

| 항목 | SAP BTP | SAP Public Cloud |
|------|---------|------------------|
| 테이블 | Z + 도메인 + 번호 (ZEA_BUDG_CLASS) | 네임스페이스 사용 (/ZBUDGET/CLASS) |
| CDS View | Z + 레이어 + 이름 (ZI_BUDGET_001) | 네임스페이스 사용 (/ZBUDGET/I_CLASS) |
| 패키지 구조 | 단순 Z 패키지 | 계층적 네임스페이스 패키지 |

### 2. 기능 활용

| 항목 | SAP BTP | SAP Public Cloud |
|------|---------|------------------|
| ABAP 기능 | ABAP Cloud 제약 | 더 많은 표준 ABAP 기능 |
| 도메인/데이터 요소 | 커스텀 생성 필수 | SAP 표준 재사용 권장 |
| 워크플로우 | 커스텀 구현 | SAP 표준 워크플로우 통합 가능 |
| 확장성 | 완전 커스텀 개발 | SAP 표준 객체 확장 (Extension) |

### 3. 통합 시나리오

| 항목 | SAP BTP | SAP Public Cloud |
|------|---------|------------------|
| 마스터 데이터 | 커스텀 동기화 필요 | SAP 표준 마스터 데이터 직접 사용 |
| 승인 워크플로우 | 커스텀 구현 | SAP Business Workflow 통합 |
| 문서 관리 | 커스텀 구현 | SAP DMS 통합 가능 |
| 외부 시스템 | 제한적 | RFC, OData, IDoc 등 다양 |

### 4. 보안 및 권한

| 항목 | SAP BTP | SAP Public Cloud |
|------|---------|------------------|
| 인증 | Cloud Identity Services | SAP IdM + 기존 Role-based |
| 권한 체계 | 커스텀 권한 모델 | SAP 표준 권한 객체 활용 |
| SOD | 커스텀 검증 | SAP GRC 통합 가능 |

## 문서 구조

```
budget-module-rap-public/
├── README.md                           # 본 문서
├── requirements.md                     # 요구사항 정의 (Public Cloud 맞춤)
├── design.md                           # 설계 문서 (Public Cloud 맞춤)
├── tasks.md                            # 구현 작업 목록 (Public Cloud 맞춤)
├── RELEASED_CDS_VIEWS.md              # Released CDS View 사용 가이드
└── SAP_FINANCIAL_PLANNING_API.md      # SAP 표준 API 통합 가이드
```

## 주요 설계 원칙

### 1. SAP 표준 활용 우선

- SAP 표준 도메인, 데이터 요소, 테이블 유형 재사용
- SAP 표준 Business Object, BAPI 확장
- SAP Business Workflow 통합

### 2. 네임스페이스 기반 명명

```abap
// 데이터베이스 테이블
/ZBUDGET/CLASS      // 예산 분류
/ZBUDGET/VERSION    // 예산 버전
/ZBUDGET/PLANNING   // 예산 편성

// CDS Views
/ZBUDGET/I_CLASS    // Interface View
/ZBUDGET/R_CLASS    // Root View
/ZBUDGET/C_CLASS    // Consumption View

// 도메인 및 데이터 요소
/ZBUDGET/D_AMOUNT   // 도메인
/ZBUDGET/E_AMOUNT   // 데이터 요소
```

### 3. SAP 표준 마스터 데이터 직접 사용

```abap
// BTP: 커스텀 동기화 테이블
ZEA_COMPANY_CODE
ZEA_COST_CENTER

// Public Cloud: SAP 표준 테이블 직접 사용
T001    // Company Codes
CSKS    // Cost Centers
SKA1    // GL Account Master
CEPC    // Profit Centers
```

### 4. SAP Business Workflow 통합

- 예산 승인 프로세스를 SAP 표준 워크플로우로 구현
- 작업 항목(Work Item) 기반 처리
- SAP Business Workplace 통합
- 에스컬레이션 및 대리인 지정 지원

### 5. 확장성 고려

- Extension Include 구조 활용
- BAdI(Business Add-In) 정의
- Enhancement Spot 구현
- 향후 업그레이드 고려 설계

## 주요 변환 사항

### 1. 테이블 구조 변환

#### SAP BTP
```abap
@EndUserText.label : '예산 분류'
define table zea_budg_class {
  key client      : abap.clnt not null;
  key class_id    : sysuuid_x16 not null;
  class_level     : abap.int1 not null;
  class_code      : abap.char(20) not null;
  class_name      : abap.char(100) not null;
  parent_id       : sysuuid_x16;
}
```

#### SAP Public Cloud
```abap
@EndUserText.label : '예산 분류'
define table /zbudget/class {
  key client      : mandt not null;
  key class_uuid  : sysuuid_x16 not null;
  class_level     : /zbudget/e_level not null;
  class_code      : /zbudget/e_code not null;
  class_name      : /zbudget/e_name not null;
  parent_uuid     : sysuuid_x16;
  .include        : /zbudget/s_class_ext;  // Extension Include
}
```

### 2. CDS View 변환

#### SAP BTP
```abap
define view entity ZI_BudgetClassification
  as select from zea_budg_class
{
  key class_id,
      class_code,
      class_name
}
```

#### SAP Public Cloud
```abap
define view entity /ZBUDGET/I_Classification
  as select from /zbudget/class

  // SAP Released CDS View 연결
  association [0..1] to I_GLAccountInChartOfAccounts as _GLAccount
    on  $projection.ChartOfAccounts = _GLAccount.ChartOfAccounts
    and $projection.GLAccount        = _GLAccount.GLAccount

  association [0..1] to I_GLAccountText as _GLAccountText
    on  $projection.ChartOfAccounts = _GLAccountText.ChartOfAccounts
    and $projection.GLAccount        = _GLAccountText.GLAccount
    and _GLAccountText.Language      = $session.system_language
{
  key class_uuid        as ClassUuid,
      class_code        as ClassCode,
      class_name        as ClassName,
      chart_of_accounts as ChartOfAccounts,
      gl_account        as GLAccount,

      // 마스터 데이터 텍스트
      _GLAccountText.GLAccountLongName as GLAccountText,

      // Associations
      _GLAccount,
      _GLAccountText
}
```

### 3. 워크플로우 통합

#### SAP BTP
```abap
// 커스텀 승인 로직 구현
METHOD approve_budget.
  " 커스텀 승인 테이블 업데이트
  " 커스텀 이메일 발송
ENDMETHOD.
```

#### SAP Public Cloud
```abap
// SAP Business Workflow 통합
METHOD approve_budget.
  " 워크플로우 인스턴스 생성
  CALL FUNCTION 'SAP_WAPI_CREATE_EVENT'
    EXPORTING
      object_type = '/ZBUDGET/CL_BUDGET'
      event       = 'APPROVED'
      object_key  = lv_budget_uuid.

  " 작업 항목 완료
  CALL FUNCTION 'SAP_WAPI_WORKITEM_COMPLETE'.
ENDMETHOD.
```

## 개발 우선순위

| 우선순위 | 기능 | 상태 | SAP 표준 활용 |
|----------|------|------|--------------|
| 1 | 예산 분류체계 관리 | 설계 중 | 계층 구조 표준 패턴 |
| 2 | SAP 표준 마스터 데이터 통합 | 설계 중 | T001, CSKS, SKA1, CEPC 직접 사용 |
| 3 | 예산 편성 관리 | 설계 중 | - |
| 4 | SAP Business Workflow 통합 | 설계 중 | 표준 승인 워크플로우 |
| 5 | 예산 버전 관리 | 설계 중 | - |
| 6 | 예산 가용성 검증 | 설계 중 | 표준 Funds Management 연계 검토 |
| 7 | Excel 업로드/다운로드 | 설계 중 | SAP GUI Upload/Download |
| 8 | 예산 이월 처리 | 설계 중 | - |
| 9 | 기간별 예산 배분 | 설계 중 | - |
| 10 | 예산 그룹 관리 | 설계 중 | - |

## SAP Public Cloud 특화 기능

### 1. SAP Fiori Launchpad 통합

- Launchpad 타일 정의
- 카탈로그 및 그룹 구성
- 사용자별 개인화 지원

### 2. SAP Business Workflow

- 워크플로우 템플릿 정의
- 작업 항목 커스터마이징
- Business Workplace 통합
- 모바일 승인 지원

### 3. SAP Analytics Cloud 연동

- OData 서비스를 통한 데이터 제공
- 실시간 대시보드 연동
- 예측 분석 기능

### 4. SAP Document Management Service

- 첨부 문서 관리
- 버전 관리
- 보안 및 권한 제어

### 5. SAP GRC 통합

- SOD(Segregation of Duties) 검증
- 위험 관리
- 컴플라이언스 리포팅

## 다음 단계

### 1. 상세 요구사항 정의
- Public Cloud 특화 기능 요구사항 추가
- SAP 표준 통합 시나리오 정의
- 마이그레이션 전략 수립

### 2. 상세 설계
- 네임스페이스 기반 객체 설계
- SAP 표준 마스터 데이터 통합 설계
- SAP Business Workflow 설계
- 확장성 설계 (BAdI, Enhancement Spot)

### 3. 구현 계획
- 개발 환경 설정
- 표준 객체 확장
- 커스텀 객체 개발
- 테스트 시나리오 작성

## 참조 문서

### 내부 문서
- [budget-module-rap (SAP BTP 버전)](../budget-module-rap/)
- [SAP RAP Core Guidelines](.kiro/steering/sap-rap-core.md)
- [SAP RAP Patterns](.kiro/steering/sap-rap-patterns.md)

### SAP 표준 문서
- SAP S/4HANA Public Cloud - Development Guide
- ABAP RESTful Application Programming Model
- SAP Business Workflow Configuration Guide
- SAP Fiori for S/4HANA - Implementation Guide

## 연락처

- **작성자**: eAccounting 개발팀
- **작성일**: 2025-11-06

## 라이센스

본 문서는 eAccounting 프로젝트의 일부이며, 내부 사용 목적으로 작성되었습니다.

---

**변경 이력**

| 버전 | 날짜 | 변경 내용 |
|------|------|-----------|
| v1.0 | 2025-11-06 | 최초 작성 (SAP Public Cloud 환경 대응) |
