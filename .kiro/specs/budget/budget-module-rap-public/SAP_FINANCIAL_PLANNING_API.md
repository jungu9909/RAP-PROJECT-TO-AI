# SAP Financial Planning API Integration Guide

## 개요

SAP S/4HANA Public Cloud는 재무 계획(Financial Planning) 기능을 위한 표준 OData API를 제공합니다. 이러한 표준 API를 활용하면 SAP의 검증된 예산 관리 기능을 그대로 사용할 수 있으며, 업그레이드 호환성과 안정성이 보장됩니다.

**중요**: 커스텀 예산 모듈을 완전히 새로 개발하기 전에, SAP 표준 Financial Planning API로 요구사항을 충족할 수 있는지 먼저 검토해야 합니다.

## SAP 표준 Financial Planning APIs

### 1. API_FINPLANNINGENTRYITEM_SRV (예산편성 조회)

**목적**: 재무 계획 항목 조회 및 읽기

**API Hub URL**: https://api.sap.com/api/API_FINPLANNINGENTRYITEM_SRV

**주요 Entity Sets**:
- `A_FinPlanningEntryItem` - 재무 계획 항목
- `A_FPEITotals` - 재무 계획 합계

**주요 기능**:
- 재무 계획 데이터 조회
- 필터링 및 검색
- 집계 데이터 조회

**사용 예제**:

```abap
// OData 서비스 소비
DATA(lo_client) = cl_web_http_client_manager=>create_by_http_destination(
  i_destination = cl_http_destination_provider=>create_by_url( 'API_URL' )
).

DATA(lo_request) = lo_client->get_http_request( ).
lo_request->set_header_field(
  i_name  = 'Accept'
  i_value = 'application/json'
).

" 재무 계획 항목 조회
DATA(lv_path) = '/A_FinPlanningEntryItem'.
lv_path = lv_path && '?$filter=CompanyCode eq ''1000'''.
lv_path = lv_path && ' and FiscalYear eq ''2025'''.

lo_request->set_uri_path( lv_path ).

DATA(lo_response) = lo_client->execute( if_web_http_client=>get ).
DATA(lv_json) = lo_response->get_text( ).

" JSON 파싱
/ui2/cl_json=>deserialize(
  EXPORTING
    json = lv_json
  CHANGING
    data = lt_planning_items
).
```

---

### 2. API_FINPLANNINGDATA_SRV (예산편성 저장)

**목적**: 재무 계획 데이터 생성, 수정, 삭제 (증액, 감액, 대체)

**API Hub URL**: https://api.sap.com/api/API_FINPLANNINGDATA_SRV

**주요 Entity Sets**:
- `A_FinPlanningData` - 재무 계획 데이터

**주요 기능**:
- 예산 증액 (Increase)
- 예산 감액 (Decrease)
- 예산 대체 (Repost)
- 예산 데이터 생성 및 수정

**HTTP Methods**:
- `POST` - 새 재무 계획 데이터 생성
- `PATCH` - 기존 데이터 수정
- `DELETE` - 데이터 삭제

**사용 예제 - 예산 증액**:

```abap
// OData 클라이언트 생성
DATA(lo_client) = cl_web_http_client_manager=>create_by_http_destination(
  i_destination = cl_http_destination_provider=>create_by_url( 'API_URL' )
).

DATA(lo_request) = lo_client->get_http_request( ).

" JSON 페이로드 생성
DATA(ls_budget_increase) = VALUE ty_budget_data(
  CompanyCode       = '1000'
  FiscalYear        = '2025'
  GLAccount         = '400000'
  CostCenter        = 'CC001'
  ProfitCenter      = 'PC001'
  Amount            = '100000.00'
  Currency          = 'KRW'
  TransactionType   = 'INCREASE'  " 증액
  PostingDate       = sy-datum
).

DATA(lv_json) = /ui2/cl_json=>serialize(
  data = ls_budget_increase
).

" POST 요청
lo_request->set_uri_path( '/A_FinPlanningData' ).
lo_request->set_header_field(
  i_name  = 'Content-Type'
  i_value = 'application/json'
).
lo_request->set_text( lv_json ).

DATA(lo_response) = lo_client->execute( if_web_http_client=>post ).

IF lo_response->get_status( )-code = 201.
  " 성공
  WRITE: / '예산 증액 성공'.
ELSE.
  " 실패
  DATA(lv_error) = lo_response->get_text( ).
  WRITE: / '오류:', lv_error.
ENDIF.
```

**사용 예제 - 예산 감액**:

```abap
DATA(ls_budget_decrease) = VALUE ty_budget_data(
  CompanyCode       = '1000'
  FiscalYear        = '2025'
  GLAccount         = '400000'
  CostCenter        = 'CC001'
  Amount            = '50000.00'
  Currency          = 'KRW'
  TransactionType   = 'DECREASE'  " 감액
  PostingDate       = sy-datum
).

" ... (POST 로직 동일)
```

**사용 예제 - 예산 대체**:

```abap
DATA(ls_budget_repost) = VALUE ty_budget_data(
  CompanyCode       = '1000'
  FiscalYear        = '2025'
  FromGLAccount     = '400000'
  FromCostCenter    = 'CC001'
  ToGLAccount       = '400100'
  ToCostCenter      = 'CC002'
  Amount            = '30000.00'
  Currency          = 'KRW'
  TransactionType   = 'REPOST'  " 대체
  PostingDate       = sy-datum
).

" ... (POST 로직 동일)
```

---

## RAP에서 SAP Financial Planning API 통합

### 아키텍처 패턴

```
┌─────────────────────────────────────────────────────────────┐
│           Budget Management System (Hybrid)                  │
├─────────────────────────────────────────────────────────────┤
│  Custom Fiori UI Layer (RAP Consumption Views)             │
│  ├── /ZBUDGET/C_Planning (Custom UI)                       │
│  └── Enhanced with workflow, version control, Korean UX    │
├─────────────────────────────────────────────────────────────┤
│  Custom Business Logic Layer (RAP Behavior)                │
│  ├── Custom validations (4-level classification)           │
│  ├── Workflow integration                                  │
│  ├── Version management                                    │
│  └── Korean business rules                                 │
├─────────────────────────────────────────────────────────────┤
│  Integration Layer (OData Consumption)                     │
│  ├── Consume API_FINPLANNINGENTRYITEM_SRV (Read)          │
│  └── Consume API_FINPLANNINGDATA_SRV (Write)              │
├─────────────────────────────────────────────────────────────┤
│  SAP Standard Financial Planning                           │
│  └── Standard SAP FM/IM functionality                      │
└─────────────────────────────────────────────────────────────┘
```

### 통합 접근 방법

#### Option 1: Full Wrapper (권장)

SAP 표준 API를 래핑하여 커스텀 기능 추가:

```abap
// Custom CDS View - SAP API를 래핑
define view entity /ZBUDGET/I_PlanningWrapper
  as select from /ZBUDGET/planning as Custom

  // Virtual association to SAP standard data
  association [0..1] to I_FinancialPlanningData as _SAPPlanning
    on  Custom.company_code = _SAPPlanning.CompanyCode
    and Custom.fiscal_year  = _SAPPlanning.FiscalYear
    and Custom.gl_account   = _SAPPlanning.GLAccount
{
  key Custom.planning_uuid,

  // Custom fields
  Custom.version_uuid,
  Custom.class_uuid,       // 커스텀 4-level 분류
  Custom.workflow_id,      // 커스텀 워크플로우

  // Master data
  Custom.company_code,
  Custom.fiscal_year,
  Custom.gl_account,
  Custom.cost_center,
  Custom.profit_center,

  // Amounts - SAP 표준 또는 커스텀
  coalesce( _SAPPlanning.PlanAmount, Custom.planned_amount ) as PlannedAmount,

  // Associations
  _SAPPlanning
}
```

```abap
// Behavior Implementation - SAP API 호출
METHOD save_to_sap_planning.

  " 커스텀 데이터 읽기
  READ ENTITIES OF /ZBUDGET/R_Planning IN LOCAL MODE
    ENTITY Planning
    ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_planning).

  " SAP Financial Planning API 호출
  LOOP AT lt_planning INTO DATA(ls_planning).

    " API_FINPLANNINGDATA_SRV 호출
    DATA(lo_client) = cl_web_http_client_manager=>create_by_http_destination(
      cl_http_destination_provider=>create_by_comm_arrangement(
        comm_scenario  = 'SAP_COM_0XXX'  " Financial Planning Communication Scenario
        service_id     = 'API_FINPLANNINGDATA_SRV'
      )
    ).

    " JSON 생성
    DATA(lv_json) = /ui2/cl_json=>serialize(
      data = VALUE ty_fin_planning(
        CompanyCode  = ls_planning-company_code
        FiscalYear   = ls_planning-fiscal_year
        GLAccount    = ls_planning-gl_account
        CostCenter   = ls_planning-cost_center
        Amount       = ls_planning-planned_amount
        Currency     = ls_planning-currency_code
      )
    ).

    " POST 요청
    DATA(lo_request) = lo_client->get_http_request( ).
    lo_request->set_uri_path( '/A_FinPlanningData' ).
    lo_request->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
    lo_request->set_text( lv_json ).

    TRY.
        DATA(lo_response) = lo_client->execute( if_web_http_client=>post ).

        IF lo_response->get_status( )-code = 201.
          " SAP에 저장 성공 - 커스텀 테이블에 SAP ID 저장
          ls_planning-sap_sync_status = 'SUCCESS'.
          ls_planning-sap_sync_date   = sy-datum.
        ELSE.
          ls_planning-sap_sync_status = 'ERROR'.
        ENDIF.

      CATCH cx_root INTO DATA(lx_error).
        ls_planning-sap_sync_status = 'ERROR'.
        ls_planning-sap_sync_message = lx_error->get_text( ).
    ENDTRY.

    " 커스텀 테이블 업데이트
    MODIFY ENTITIES OF /ZBUDGET/R_Planning IN LOCAL MODE
      ENTITY Planning
      UPDATE FIELDS ( sap_sync_status sap_sync_date sap_sync_message )
      WITH VALUE #( ( %tky = ls_planning-%tky
                      sap_sync_status  = ls_planning-sap_sync_status
                      sap_sync_date    = ls_planning-sap_sync_date
                      sap_sync_message = ls_planning-sap_sync_message ) ).
  ENDLOOP.

ENDMETHOD.
```

#### Option 2: Remote Projection (고급)

SAP API를 직접 CDS View로 투영:

```abap
// Service Consumption Model 생성 (ADT에서)
// 1. New > Service Consumption Model
// 2. OData Service 선택
// 3. API_FINPLANNINGDATA_SRV URL 입력
// 4. Abstract Entity 자동 생성

// Abstract Entity 사용
define abstract entity /ZBUDGET/A_FinPlanningData {
  @EndUserText.label : 'Company Code'
  key CompanyCode   : bukrs;
  @EndUserText.label : 'Fiscal Year'
  key FiscalYear    : gjahr;
  @EndUserText.label : 'GL Account'
  key GLAccount     : saknr;

  Amount            : abap.curr(15,2);
  Currency          : waers;
}

// RAP Behavior에서 직접 호출
METHOD create_via_sap_api FOR MODIFY
  IMPORTING entities FOR CREATE Planning.

  DATA(lo_sap_api) = /ZBUDGET/cl_sap_finplan_api=>get_instance( ).

  LOOP AT entities INTO DATA(ls_entity).
    TRY.
        lo_sap_api->create_planning_data(
          EXPORTING
            is_data = CORRESPONDING #( ls_entity )
          IMPORTING
            es_result = DATA(ls_result)
        ).

        APPEND VALUE #( %cid = ls_entity-%cid
                        %key = ls_result-key ) TO mapped-planning.

      CATCH /zbudget/cx_api_error INTO DATA(lx_error).
        APPEND VALUE #( %cid = ls_entity-%cid
                        %msg = new_message_with_text(
                          severity = if_abap_behv_message=>severity-error
                          text     = lx_error->get_text( ) ) )
          TO reported-planning.
        APPEND VALUE #( %cid = ls_entity-%cid ) TO failed-planning.
    ENDTRY.
  ENDLOOP.

ENDMETHOD.
```

---

## Communication Arrangement 설정

### 1. Communication Scenario 식별

SAP BTP Cockpit에서 확인:
- Communication Scenario ID: `SAP_COM_0XXX` (Financial Planning)

### 2. Communication Arrangement 생성

```
1. Fiori Launchpad > Communication Management
2. Communication Arrangements > New
3. Scenario: SAP_COM_0XXX 선택
4. Arrangement Name: ZBUDGET_FINPLAN_API
5. Service Status: Active
6. Inbound/Outbound 설정
```

### 3. ABAP 코드에서 사용

```abap
DATA(lo_http_dest) = cl_http_destination_provider=>create_by_comm_arrangement(
  comm_scenario  = 'SAP_COM_0XXX'
  service_id     = 'API_FINPLANNINGDATA_SRV'
).

DATA(lo_client) = cl_web_http_client_manager=>create_by_http_destination(
  i_destination = lo_http_dest
).
```

---

## 커스텀 기능 추가 영역

SAP 표준 API 위에 다음 커스텀 기능을 추가할 수 있습니다:

### 1. 4-Level Budget Classification (커스텀)
- SAP 표준은 GL Account 단위
- 커스텀: 관-항-목-세목 4단계 분류 추가

### 2. Version Management (커스텀)
- SAP 표준은 버전 관리 제한적
- 커스텀: 복수 버전 관리, 시나리오 비교

### 3. Korean Approval Workflow (커스텀)
- SAP 표준 워크플로우에 한국 특화 프로세스 추가
- 5단계 전자결재

### 4. Enhanced UI/UX (커스텀)
- SAP 표준 UI 위에 한국어 특화 UX
- 엑셀 업로드/다운로드 강화

### 5. Custom Reporting (커스텀)
- SAP 표준 데이터 + 커스텀 분류로 리포팅
- 자금일보 등 한국 특화 리포트

---

## 장단점 분석

### SAP 표준 API 사용 (권장)

**장점**:
- ✅ SAP 검증된 로직 활용
- ✅ 업그레이드 호환성 보장
- ✅ SAP 표준 통합 (FI, CO, FM 등)
- ✅ 개발 시간 단축
- ✅ 유지보수 부담 감소

**단점**:
- ⚠️ 커스텀 요구사항 대응 제한적
- ⚠️ API 제공 기능 범위 내에서만 가능

### 완전 커스텀 개발

**장점**:
- ✅ 완전한 커스터마이징 가능
- ✅ 모든 요구사항 대응 가능

**단점**:
- ❌ 개발 시간 및 비용 증가
- ❌ 업그레이드 시 영향 큰 커스텀 코드
- ❌ SAP 표준 통합 복잡
- ❌ 유지보수 부담 증가

---

## 권장 하이브리드 접근법

```
┌─────────────────────────────────────────┐
│  Layer 1: Custom UI & UX                │
│  - Korean labels                        │
│  - 4-level classification               │
│  - Version management                   │
│  - Custom workflow                      │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│  Layer 2: Integration Layer             │
│  - Mapping custom ↔ SAP standard        │
│  - Data synchronization                 │
│  - Validation & business rules          │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│  Layer 3: SAP Standard APIs             │
│  - API_FINPLANNINGENTRYITEM_SRV         │
│  - API_FINPLANNINGDATA_SRV              │
│  - Standard FM/IM functionality         │
└─────────────────────────────────────────┘
```

**결론**:
1. 기본 예산 편성/저장은 **SAP 표준 API** 사용
2. 한국 특화 기능(분류, 버전, 워크플로우)은 **커스텀** 추가
3. 두 레이어를 연결하는 **통합 레이어** 구현

---

## 다음 단계

1. **API Hub에서 상세 스펙 확인**
   - https://api.sap.com/api/API_FINPLANNINGENTRYITEM_SRV
   - https://api.sap.com/api/API_FINPLANNINGDATA_SRV

2. **Communication Arrangement 설정**
   - SAP BTP Cockpit에서 설정

3. **Service Consumption Model 생성**
   - ADT에서 OData 서비스 임포트

4. **통합 레이어 구현**
   - 커스텀 CDS View + SAP API 연동
   - Behavior Implementation

5. **테스트 시나리오 작성**
   - 조회, 증액, 감액, 대체 각각 테스트

---

**작성일**: 2025-11-06
**버전**: 1.0
