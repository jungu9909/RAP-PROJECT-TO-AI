# SAP Released CDS Views Reference

## 개요

SAP S/4HANA Public Cloud에서는 데이터베이스 테이블에 직접 접근할 수 없습니다. 대신 SAP가 공개(Released)한 CDS Interface View를 사용해야 합니다.

## 마스터 데이터 Released CDS Views

### 1. Company Code (회사 코드)

**Released CDS View**: `I_CompanyCode`

```abap
// 사용 예제
association [0..1] to I_CompanyCode as _CompanyCode
  on $projection.CompanyCode = _CompanyCode.CompanyCode

// 또는 SELECT
SELECT SINGLE @abap_true
  FROM I_CompanyCode
  WHERE CompanyCode = @lv_company_code
  INTO @DATA(lv_exists).
```

**주요 필드**:
- `CompanyCode` (BUKRS)
- `CompanyCodeName`
- `Country`
- `Currency`
- `Language`

**대체 테이블**: T001 (사용 불가)

---

### 2. Cost Center (코스트 센터)

**Released CDS View**: `I_CostCenter`

```abap
// 사용 예제
association [0..1] to I_CostCenter as _CostCenter
  on  $projection.ControllingArea = _CostCenter.ControllingArea
  and $projection.CostCenter      = _CostCenter.CostCenter
  and _CostCenter.ValidityEndDate >= $session.system_date

// 또는 SELECT
SELECT SINGLE @abap_true
  FROM I_CostCenter
  WHERE ControllingArea = @lv_controlling_area
    AND CostCenter      = @lv_cost_center
    AND ValidityEndDate >= @sy-datum
  INTO @DATA(lv_exists).
```

**주요 필드**:
- `ControllingArea` (KOKRS)
- `CostCenter` (KOSTL)
- `ValidityStartDate`
- `ValidityEndDate`
- `CostCenterCategory`

**Value Help CDS**: `I_CostCenterStdVH`

**대체 테이블**: CSKS (사용 불가)

---

### 3. GL Account (총계정원장 계정)

**Released CDS View**: `I_GLAccountInChartOfAccounts`

```abap
// 사용 예제
association [0..1] to I_GLAccountInChartOfAccounts as _GLAccount
  on  $projection.ChartOfAccounts = _GLAccount.ChartOfAccounts
  and $projection.GLAccount        = _GLAccount.GLAccount

// 또는 SELECT
SELECT SINGLE @abap_true
  FROM I_GLAccountInChartOfAccounts
  WHERE ChartOfAccounts = @lv_chart_of_accounts
    AND GLAccount        = @lv_gl_account
  INTO @DATA(lv_exists).
```

**주요 필드**:
- `ChartOfAccounts` (KTOPL)
- `GLAccount` (SAKNR)
- `GLAccountGroup`
- `IsBalanceSheetAccount`

**텍스트 CDS**: `I_GLAccountText`

```abap
association [0..1] to I_GLAccountText as _GLAccountText
  on  $projection.ChartOfAccounts = _GLAccountText.ChartOfAccounts
  and $projection.GLAccount        = _GLAccountText.GLAccount
  and _GLAccountText.Language      = $session.system_language
```

**대체 테이블**: SKA1, SKAT (사용 불가)

---

### 4. Profit Center (프로핏 센터)

**Released CDS View**: `I_ProfitCenter`

```abap
// 사용 예제
association [0..1] to I_ProfitCenter as _ProfitCenter
  on  $projection.ControllingArea = _ProfitCenter.ControllingArea
  and $projection.ProfitCenter    = _ProfitCenter.ProfitCenter
  and _ProfitCenter.ValidityEndDate >= $session.system_date

// 또는 SELECT
SELECT SINGLE @abap_true
  FROM I_ProfitCenter
  WHERE ControllingArea = @lv_controlling_area
    AND ProfitCenter    = @lv_profit_center
    AND ValidityEndDate >= @sy-datum
  INTO @DATA(lv_exists).
```

**주요 필드**:
- `ControllingArea` (KOKRS)
- `ProfitCenter` (PRCTR)
- `ValidityStartDate`
- `ValidityEndDate`
- `ProfitCenterName`

**대체 테이블**: CEPC (사용 불가)

---

### 5. WBS Element (프로젝트 작업분류체계 요소)

**Released CDS View**: `I_WBSElement`

```abap
// 사용 예제
association [0..1] to I_WBSElement as _WBSElement
  on $projection.WBSElement = _WBSElement.WBSElement

// 또는 SELECT
SELECT SINGLE @abap_true
  FROM I_WBSElement
  WHERE WBSElement = @lv_wbs_element
  INTO @DATA(lv_exists).
```

**주요 필드**:
- `WBSElement` (PS_POSID)
- `WBSElementInternalID`
- `Project`
- `WBSElementDescription`

**대체 테이블**: PRPS (사용 불가)

---

### 6. Fiscal Year (회계연도)

**Released CDS View**: `I_FiscalYearForCompanyCode`

```abap
// 사용 예제
association [0..1] to I_FiscalYearForCompanyCode as _FiscalYear
  on  $projection.CompanyCode = _FiscalYear.CompanyCode
  and $projection.FiscalYear  = _FiscalYear.FiscalYear

// 또는 SELECT
SELECT SINGLE @abap_true
  FROM I_FiscalYearForCompanyCode
  WHERE CompanyCode = @lv_company_code
    AND FiscalYear  = @lv_fiscal_year
  INTO @DATA(lv_exists).
```

**Fiscal Calendar**: `I_FiscalCalendarDate`

```abap
// 회계 기간 검증
SELECT SINGLE FiscalPeriod
  FROM I_FiscalCalendarDate
  WHERE CalendarDate = @lv_date
  INTO @DATA(lv_period).
```

**대체 테이블**: T009, T009B (사용 불가)

---

## Released CDS View 찾는 방법

### 1. ADT (ABAP Development Tools)에서 검색

```
1. ADT에서 Ctrl+Shift+A 또는 Cmd+Shift+A
2. "I_*" 패턴으로 검색
3. API State가 "Released" 또는 "C1 - Released" 인 것만 사용
```

### 2. SAP API Business Hub

웹사이트: https://api.sap.com/

```
1. SAP S/4HANA Cloud 선택
2. "CDS Views" 카테고리 선택
3. 필요한 비즈니스 객체 검색
```

### 3. CDS View 어노테이션 확인

Released CDS View는 다음 어노테이션을 포함합니다:

```abap
@AbapCatalog.viewEnhancementCategory: [#PROJECTION_LIST]
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Company Code'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
  serviceQuality: #A,  // A = API로 사용 가능
  sizeCategory: #S,
  dataClass: #MASTER
}
@VDM.viewType: #BASIC
define view I_CompanyCode
  ...
```

**중요**: `serviceQuality: #A` 또는 `#B`는 Released API를 의미합니다.

---

## Behavior Implementation에서 사용 예제

### 검증 메서드에서 Released CDS View 사용

```abap
METHOD validateMasterData.

  " 회사 코드 검증
  READ ENTITIES OF /ZBUDGET/R_Planning IN LOCAL MODE
    ENTITY Planning
    FIELDS ( CompanyCode )
    WITH CORRESPONDING #( keys )
    RESULT DATA(lt_planning).

  " Company Code 검증 using I_CompanyCode
  SELECT CompanyCode
    FROM I_CompanyCode
    FOR ALL ENTRIES IN @lt_planning
    WHERE CompanyCode = @lt_planning-CompanyCode
    INTO TABLE @DATA(lt_valid_companies).

  LOOP AT lt_planning INTO DATA(ls_planning).
    IF NOT line_exists( lt_valid_companies[ CompanyCode = ls_planning-CompanyCode ] ).
      APPEND VALUE #(
        %tky = ls_planning-%tky
        %msg = new_message(
          id       = '/ZBUDGET/MSG'
          number   = '004'
          v1       = ls_planning-CompanyCode
          severity = if_abap_behv_message=>severity-error )
      ) TO reported-planning.

      APPEND VALUE #( %tky = ls_planning-%tky ) TO failed-planning.
    ENDIF.
  ENDLOOP.

ENDMETHOD.
```

### Cost Center 검증 (유효기간 고려)

```abap
METHOD validateCostCenter.

  READ ENTITIES OF /ZBUDGET/R_Planning IN LOCAL MODE
    ENTITY Planning
    FIELDS ( ControllingArea CostCenter )
    WITH CORRESPONDING #( keys )
    RESULT DATA(lt_planning).

  " Cost Center 검증 (현재 날짜 기준 유효한 것만)
  SELECT ControllingArea, CostCenter
    FROM I_CostCenter
    FOR ALL ENTRIES IN @lt_planning
    WHERE ControllingArea = @lt_planning-ControllingArea
      AND CostCenter      = @lt_planning-CostCenter
      AND ValidityEndDate >= @sy-datum
    INTO TABLE @DATA(lt_valid_costcenters).

  LOOP AT lt_planning INTO DATA(ls_planning)
    WHERE CostCenter IS NOT INITIAL.

    IF NOT line_exists( lt_valid_costcenters[
      ControllingArea = ls_planning-ControllingArea
      CostCenter      = ls_planning-CostCenter ] ).

      APPEND VALUE #(
        %tky = ls_planning-%tky
        %msg = new_message(
          id       = '/ZBUDGET/MSG'
          number   = '005'
          v1       = |{ ls_planning-CostCenter }|
          severity = if_abap_behv_message=>severity-error )
      ) TO reported-planning.

      APPEND VALUE #( %tky = ls_planning-%tky ) TO failed-planning.
    ENDIF.
  ENDLOOP.

ENDMETHOD.
```

### GL Account 검증

```abap
METHOD validateGLAccount.

  READ ENTITIES OF /ZBUDGET/R_Planning IN LOCAL MODE
    ENTITY Planning
    FIELDS ( ChartOfAccounts GLAccount )
    WITH CORRESPONDING #( keys )
    RESULT DATA(lt_planning).

  " GL Account 검증
  SELECT ChartOfAccounts, GLAccount
    FROM I_GLAccountInChartOfAccounts
    FOR ALL ENTRIES IN @lt_planning
    WHERE ChartOfAccounts = @lt_planning-ChartOfAccounts
      AND GLAccount        = @lt_planning-GLAccount
    INTO TABLE @DATA(lt_valid_glaccts).

  LOOP AT lt_planning INTO DATA(ls_planning).
    IF NOT line_exists( lt_valid_glaccts[
      ChartOfAccounts = ls_planning-ChartOfAccounts
      GLAccount       = ls_planning-GLAccount ] ).

      APPEND VALUE #(
        %tky = ls_planning-%tky
        %msg = new_message(
          id       = '/ZBUDGET/MSG'
          number   = '006'
          v1       = |{ ls_planning-GLAccount }|
          severity = if_abap_behv_message=>severity-error )
      ) TO reported-planning.

      APPEND VALUE #( %tky = ls_planning-%tky ) TO failed-planning.
    ENDIF.
  ENDLOOP.

ENDMETHOD.
```

---

## Value Help (F4) 사용

### CDS Consumption View에서 Value Help 정의

```abap
@Consumption.valueHelpDefinition: [{
  entity: {
    name: 'I_CompanyCodeStdVH',
    element: 'CompanyCode'
  }
}]
CompanyCode,

@Consumption.valueHelpDefinition: [{
  entity: {
    name: 'I_CostCenterStdVH',
    element: 'CostCenter'
  },
  additionalBinding: [{
    localElement: 'ControllingArea',
    element: 'ControllingArea'
  }]
}]
CostCenter,

@Consumption.valueHelpDefinition: [{
  entity: {
    name: 'I_GLAccountStdVH',
    element: 'GLAccount'
  },
  additionalBinding: [{
    localElement: 'ChartOfAccounts',
    element: 'ChartOfAccounts'
  }]
}]
GLAccount,
```

---

## 주의사항

### ❌ 절대 하지 말아야 할 것

```abap
" 직접 테이블 접근 - 절대 금지!
SELECT * FROM t001 WHERE bukrs = @lv_company_code.  " ❌
SELECT * FROM csks WHERE kokrs = @lv_controlling_area. " ❌
SELECT * FROM ska1 WHERE saknr = @lv_gl_account.  " ❌
```

### ✅ 올바른 방법

```abap
" Released CDS View 사용
SELECT * FROM I_CompanyCode WHERE CompanyCode = @lv_company_code.  " ✅
SELECT * FROM I_CostCenter WHERE ControllingArea = @lv_controlling_area. " ✅
SELECT * FROM I_GLAccountInChartOfAccounts WHERE GLAccount = @lv_gl_account. " ✅
```

---

## 추가 리소스

- **SAP Help Portal**: https://help.sap.com/
- **SAP API Business Hub**: https://api.sap.com/
- **SAP Community**: https://community.sap.com/

---

**작성일**: 2025-11-06
**버전**: 1.0
