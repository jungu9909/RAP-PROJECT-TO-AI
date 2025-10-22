# 예산 모듈 도메인 및 데이터 엘리먼트 정의

## 문서 정보
- **문서명**: 예산 모듈 도메인 및 데이터 엘리먼트 정의서
- **작성일**: 2025-10-20
- **작성자**: eAccounting 개발팀
- **버전**: v1.0
- **상태**: 작성 중
- **위치**: `eAccountingDevGuide/ZEACCOUNTING/src/zea_dmo/`

## 변경 이력
| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| v1.0 | 2025-10-20 | eAccounting 개발팀 | 최초 작성 |

---

## 1. 개요

SAP RAP에서 테이블 필드는 반드시 데이터 엘리먼트를 통해 정의되어야 하며, 데이터 엘리먼트는 도메인을 참조해야 합니다.

### 1.1 계층 구조
```
Domain (도메인) → Data Element (데이터 엘리먼트) → Table Field (테이블 필드)
```

### 1.2 파일 형식
- 도메인: `{domain_name}.doma.xml`
- 데이터 엘리먼트: `{data_element_name}.dtel.xml`

---

## 2. 기존 도메인 활용

예산 모듈에서 재사용 가능한 기존 도메인:

| 도메인명 | 데이터 타입 | 길이 | 설명 | 사용처 |
|---------|------------|------|------|--------|
| ZE_AMOUNT | CURR | 23 | 금액 | amount_in_transaction_currency, amount_in_company_code_currency |
| ZE_DESC | CHAR | 100 | 설명 | class_name, version_name, group_name |
| ZE_CURRENCY | CUKY | 5 | 통화 | transaction_currency, company_code_currency |
| ZE_BUDGET_STAT | CHAR | 20 | 예산 상태 | version_status, exec_status, carry_status |
| ZE_CODE_ID | CHAR | 20 | 코드 ID | class_code, version_code, group_code |
| ZE_DISP_ORD | INT4 | 10 | 표시 순서 | display_order |
| ZE_FLAG | CHAR | 1 | 플래그 | is_active, is_baseline, is_temp |

---

## 3. 신규 도메인 정의

예산 모듈 전용으로 새로 생성해야 할 도메인:

### 3.1 ZE_BUDG_CLASS_LVL (예산 분류 레벨)

**파일명**: `ze_budg_class_lvl.doma.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_BUDG_CLASS_LVL</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>INT1</DATATYPE>
    <LENG>000003</LENG>
    <OUTPUTLEN>000003</OUTPUTLEN>
    <DDTEXT>Budget Classification Level</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
   <DD07V_TAB>
    <DD07V>
     <DOMNAME>ZE_BUDG_CLASS_LVL</DOMNAME>
     <VALPOS>0001</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>1</DOMVALUE_L>
     <DDTEXT>관(Section)</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_CLASS_LVL</DOMNAME>
     <VALPOS>0002</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>2</DOMVALUE_L>
     <DDTEXT>항(Article)</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_CLASS_LVL</DOMNAME>
     <VALPOS>0003</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>3</DOMVALUE_L>
     <DDTEXT>목(Item)</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_CLASS_LVL</DOMNAME>
     <VALPOS>0004</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>4</DOMVALUE_L>
     <DDTEXT>세목(Sub-item)</DDTEXT>
    </DD07V>
   </DD07V_TAB>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 3.2 ZE_BUDG_VER_STAT (예산 버전 상태)

**파일명**: `ze_budg_ver_stat.doma.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_BUDG_VER_STAT</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000020</LENG>
    <OUTPUTLEN>000020</OUTPUTLEN>
    <DDTEXT>Budget Version Status</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
   <DD07V_TAB>
    <DD07V>
     <DOMNAME>ZE_BUDG_VER_STAT</DOMNAME>
     <VALPOS>0001</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>DRAFT</DOMVALUE_L>
     <DDTEXT>작성 중</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_VER_STAT</DOMNAME>
     <VALPOS>0002</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>SUBMITTED</DOMVALUE_L>
     <DDTEXT>제출됨</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_VER_STAT</DOMNAME>
     <VALPOS>0003</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>APPROVED</DOMVALUE_L>
     <DDTEXT>승인됨</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_VER_STAT</DOMNAME>
     <VALPOS>0004</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>REJECTED</DOMVALUE_L>
     <DDTEXT>반려됨</DDTEXT>
    </DD07V>
   </DD07V_TAB>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 3.3 ZE_BUDG_CARRY_TY (예산 이월 유형)

**파일명**: `ze_budg_carry_ty.doma.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_BUDG_CARRY_TY</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000020</LENG>
    <OUTPUTLEN>000020</OUTPUTLEN>
    <DDTEXT>Budget Carryover Type</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
   <DD07V_TAB>
    <DD07V>
     <DOMNAME>ZE_BUDG_CARRY_TY</DOMNAME>
     <VALPOS>0001</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>ACCIDENT</DOMVALUE_L>
     <DDTEXT>사고이월</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_CARRY_TY</DOMNAME>
     <VALPOS>0002</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>EXPLICIT</DOMVALUE_L>
     <DDTEXT>명시이월</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_CARRY_TY</DOMNAME>
     <VALPOS>0003</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>CONTINUOUS</DOMVALUE_L>
     <DDTEXT>계속비</DDTEXT>
    </DD07V>
   </DD07V_TAB>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 3.4 ZE_BUDG_ALLOC_MTH (배분 방법)

**파일명**: `ze_budg_alloc_mth.doma.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_BUDG_ALLOC_MTH</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000020</LENG>
    <OUTPUTLEN>000020</OUTPUTLEN>
    <DDTEXT>Budget Allocation Method</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
   <DD07V_TAB>
    <DD07V>
     <DOMNAME>ZE_BUDG_ALLOC_MTH</DOMNAME>
     <VALPOS>0001</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>EQUAL</DOMVALUE_L>
     <DDTEXT>균등배분</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_ALLOC_MTH</DOMNAME>
     <VALPOS>0002</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>WEIGHTED</DOMVALUE_L>
     <DDTEXT>가중치배분</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_ALLOC_MTH</DOMNAME>
     <VALPOS>0003</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>HISTORICAL</DOMVALUE_L>
     <DDTEXT>전년실적</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_ALLOC_MTH</DOMNAME>
     <VALPOS>0004</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>MANUAL</DOMVALUE_L>
     <DDTEXT>수동배분</DDTEXT>
    </DD07V>
   </DD07V_TAB>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 3.5 ZE_BUDG_PERIOD_TY (기간 유형)

**파일명**: `ze_budg_period_ty.doma.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_BUDG_PERIOD_TY</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000010</LENG>
    <OUTPUTLEN>000010</OUTPUTLEN>
    <DDTEXT>Budget Period Type</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
   <DD07V_TAB>
    <DD07V>
     <DOMNAME>ZE_BUDG_PERIOD_TY</DOMNAME>
     <VALPOS>0001</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>MONTH</DOMVALUE_L>
     <DDTEXT>월별</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_PERIOD_TY</DOMNAME>
     <VALPOS>0002</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>QUARTER</DOMVALUE_L>
     <DDTEXT>분기별</DDTEXT>
    </DD07V>
   </DD07V_TAB>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 3.6 ZE_BUDG_MGMT_TY (관리 유형)

**파일명**: `ze_budg_mgmt_ty.doma.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_BUDG_MGMT_TY</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000020</LENG>
    <OUTPUTLEN>000020</OUTPUTLEN>
    <DDTEXT>Budget Management Type</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 3.7 ZE_BUDG_DOC_TY (문서 유형)

**파일명**: `ze_budg_doc_ty.doma.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_BUDG_DOC_TY</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000020</LENG>
    <OUTPUTLEN>000020</OUTPUTLEN>
    <DDTEXT>Budget Document Type</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 3.8 ZE_BUDG_EXEC_STAT (집행 상태)

**파일명**: `ze_budg_exec_stat.doma.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_BUDG_EXEC_STAT</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000020</LENG>
    <OUTPUTLEN>000020</OUTPUTLEN>
    <DDTEXT>Budget Execution Status</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
   <DD07V_TAB>
    <DD07V>
     <DOMNAME>ZE_BUDG_EXEC_STAT</DOMNAME>
     <VALPOS>0001</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>PENDING</DOMVALUE_L>
     <DDTEXT>대기</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_EXEC_STAT</DOMNAME>
     <VALPOS>0002</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>APPROVED</DOMVALUE_L>
     <DDTEXT>승인됨</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_EXEC_STAT</DOMNAME>
     <VALPOS>0003</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>EXECUTED</DOMVALUE_L>
     <DDTEXT>집행완료</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_BUDG_EXEC_STAT</DOMNAME>
     <VALPOS>0004</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>CANCELLED</DOMVALUE_L>
     <DDTEXT>취소됨</DDTEXT>
    </DD07V>
   </DD07V_TAB>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 3.9 ZE_BUDG_HIER_PATH (계층 경로)

**파일명**: `ze_budg_hier_path.doma.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_BUDG_HIER_PATH</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000500</LENG>
    <OUTPUTLEN>000500</OUTPUTLEN>
    <DDTEXT>Budget Hierarchy Path</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 3.10 ZE_BUDG_WEIGHT (가중치)

**파일명**: `ze_budg_weight.doma.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_BUDG_WEIGHT</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>DEC</DATATYPE>
    <LENG>000005</LENG>
    <DECIMALS>000002</DECIMALS>
    <OUTPUTLEN>000007</OUTPUTLEN>
    <DDTEXT>Budget Weight Percentage</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
  </asx:values>
 </asx:abap>
</abapGit>
```

---

## 4. 데이터 엘리먼트 정의

### 4.1 기존 데이터 엘리먼트 재사용

| 데이터 엘리먼트 | 도메인 | 설명 | 사용처 |
|----------------|--------|------|--------|
| ZE_AMOUNT | ZE_AMOUNT | 금액 | amount_in_transaction_currency |
| ZE_DESC | ZE_DESC | 설명 | class_name, version_name |
| ZE_CURRENCY | ZE_CURRENCY | 통화 | transaction_currency |
| ZE_CODE_ID | ZE_CODE_ID | 코드 ID | class_code, version_code |
| ZE_DISP_ORD | ZE_DISP_ORD | 표시 순서 | display_order |
| ZE_FLAG | ZE_FLAG | 플래그 | is_active, is_baseline |

### 4.2 신규 데이터 엘리먼트

#### 4.2.1 ZE_BUDG_CLASS_ID (예산 분류 ID)

**파일명**: `ze_budg_class_id.dtel.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZE_BUDG_CLASS_ID</ROLLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMNAME>SYSUUID_X16</DOMNAME>
    <HEADLEN>55</HEADLEN>
    <SCRLEN1>10</SCRLEN1>
    <SCRLEN2>20</SCRLEN2>
    <SCRLEN3>40</SCRLEN3>
    <DDTEXT>Budget Classification ID</DDTEXT>
    <REPTEXT>Budget Class ID</REPTEXT>
    <SCRTEXT_S>Class ID</SCRTEXT_S>
    <SCRTEXT_M>Budget Class ID</SCRTEXT_M>
    <SCRTEXT_L>Budget Classification ID</SCRTEXT_L>
    <DTELMASTER>E</DTELMASTER>
    <REFKIND>D</REFKIND>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 4.2.2 ZE_BUDG_CLASS_LVL (예산 분류 레벨)

**파일명**: `ze_budg_class_lvl.dtel.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZE_BUDG_CLASS_LVL</ROLLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMNAME>ZE_BUDG_CLASS_LVL</DOMNAME>
    <HEADLEN>55</HEADLEN>
    <SCRLEN1>10</SCRLEN1>
    <SCRLEN2>20</SCRLEN2>
    <SCRLEN3>40</SCRLEN3>
    <DDTEXT>Budget Classification Level</DDTEXT>
    <REPTEXT>Class Level</REPTEXT>
    <SCRTEXT_S>Level</SCRTEXT_S>
    <SCRTEXT_M>Class Level</SCRTEXT_M>
    <SCRTEXT_L>Classification Level</SCRTEXT_L>
    <DTELMASTER>E</DTELMASTER>
    <REFKIND>D</REFKIND>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 4.2.3 ZE_BUDG_CLASS_CODE (예산 분류 코드)

**파일명**: `ze_budg_class_code.dtel.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZE_BUDG_CLASS_CODE</ROLLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMNAME>ZE_CODE_ID</DOMNAME>
    <HEADLEN>55</HEADLEN>
    <SCRLEN1>10</SCRLEN1>
    <SCRLEN2>20</SCRLEN2>
    <SCRLEN3>40</SCRLEN3>
    <DDTEXT>Budget Classification Code</DDTEXT>
    <REPTEXT>Class Code</REPTEXT>
    <SCRTEXT_S>Code</SCRTEXT_S>
    <SCRTEXT_M>Class Code</SCRTEXT_M>
    <SCRTEXT_L>Classification Code</SCRTEXT_L>
    <DTELMASTER>E</DTELMASTER>
    <REFKIND>D</REFKIND>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 4.2.4 ZE_BUDG_CLASS_NAME (예산 분류명)

**파일명**: `ze_budg_class_name.dtel.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZE_BUDG_CLASS_NAME</ROLLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMNAME>ZE_DESC</DOMNAME>
    <HEADLEN>55</HEADLEN>
    <SCRLEN1>10</SCRLEN1>
    <SCRLEN2>20</SCRLEN2>
    <SCRLEN3>40</SCRLEN3>
    <DDTEXT>Budget Classification Name</DDTEXT>
    <REPTEXT>Class Name</REPTEXT>
    <SCRTEXT_S>Name</SCRTEXT_S>
    <SCRTEXT_M>Class Name</SCRTEXT_M>
    <SCRTEXT_L>Classification Name</SCRTEXT_L>
    <DTELMASTER>E</DTELMASTER>
    <REFKIND>D</REFKIND>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 4.2.5 ZE_BUDG_VER_ID (예산 버전 ID)

**파일명**: `ze_budg_ver_id.dtel.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZE_BUDG_VER_ID</ROLLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMNAME>SYSUUID_X16</DOMNAME>
    <HEADLEN>55</HEADLEN>
    <SCRLEN1>10</SCRLEN1>
    <SCRLEN2>20</SCRLEN2>
    <SCRLEN3>40</SCRLEN3>
    <DDTEXT>Budget Version ID</DDTEXT>
    <REPTEXT>Version ID</REPTEXT>
    <SCRTEXT_S>Ver ID</SCRTEXT_S>
    <SCRTEXT_M>Version ID</SCRTEXT_M>
    <SCRTEXT_L>Budget Version ID</SCRTEXT_L>
    <DTELMASTER>E</DTELMASTER>
    <REFKIND>D</REFKIND>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 4.2.6 ZE_BUDG_VER_STAT (예산 버전 상태)

**파일명**: `ze_budg_ver_stat.dtel.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZE_BUDG_VER_STAT</ROLLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMNAME>ZE_BUDG_VER_STAT</DOMNAME>
    <HEADLEN>55</HEADLEN>
    <SCRLEN1>10</SCRLEN1>
    <SCRLEN2>20</SCRLEN2>
    <SCRLEN3>40</SCRLEN3>
    <DDTEXT>Budget Version Status</DDTEXT>
    <REPTEXT>Version Status</REPTEXT>
    <SCRTEXT_S>Status</SCRTEXT_S>
    <SCRTEXT_M>Version Status</SCRTEXT_M>
    <SCRTEXT_L>Budget Version Status</SCRTEXT_L>
    <DTELMASTER>E</DTELMASTER>
    <REFKIND>D</REFKIND>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
```

---

## 5. 테이블 필드 매핑

### 5.1 ZEA_BUDG_CLASS (예산 분류) 필드 매핑

| 필드명 | 데이터 엘리먼트 | 도메인 | 비고 |
|--------|----------------|--------|------|
| client | CLIENT | CLNT | 시스템 필드 |
| class_id | ZE_BUDG_CLASS_ID | SYSUUID_X16 | 신규 |
| class_level | ZE_BUDG_CLASS_LVL | ZE_BUDG_CLASS_LVL | 신규 |
| class_code | ZE_BUDG_CLASS_CODE | ZE_CODE_ID | 신규 |
| class_name | ZE_BUDG_CLASS_NAME | ZE_DESC | 신규 |
| class_name_en | ZE_BUDG_CLASS_NAME | ZE_DESC | 재사용 |
| parent_id | ZE_BUDG_CLASS_ID | SYSUUID_X16 | 재사용 |
| gl_account | SAKNR | SAKNR | 표준 |
| gl_group_id | ZE_CODE_ID | ZE_CODE_ID | 기존 |
| is_active | ZE_FLAG | ZE_FLAG | 기존 |
| hierarchy_path | ZE_BUDG_HIER_PATH | ZE_BUDG_HIER_PATH | 신규 |
| created_by | ABP_CREATION_USER | ABP_CREATION_USER | 표준 |
| created_at | ABP_CREATION_TSTMPL | ABP_CREATION_TSTMPL | 표준 |
| last_changed_by | ABP_LOCINST_LASTCHANGE_USER | ABP_LOCINST_LASTCHANGE_USER | 표준 |
| last_changed_at | ABP_LASTCHANGE_TSTMPL | ABP_LASTCHANGE_TSTMPL | 표준 |
| local_last_changed_at | ABP_LOCINST_LASTCHANGE_TSTMPL | ABP_LOCINST_LASTCHANGE_TSTMPL | 표준 |

### 5.2 ZEA_BUDG_VER (예산 버전) 필드 매핑

| 필드명 | 데이터 엘리먼트 | 도메인 | 비고 |
|--------|----------------|--------|------|
| client | CLIENT | CLNT | 시스템 필드 |
| version_id | ZE_BUDG_VER_ID | SYSUUID_X16 | 신규 |
| version_code | ZE_CODE_ID | ZE_CODE_ID | 기존 |
| version_name | ZE_DESC | ZE_DESC | 기존 |
| fiscal_year | GJAHR | GJAHR | 표준 |
| company_code | BUKRS | BUKRS | 표준 |
| version_status | ZE_BUDG_VER_STAT | ZE_BUDG_VER_STAT | 신규 |
| is_baseline | ZE_FLAG | ZE_FLAG | 기존 |
| submitted_at | ABP_CREATION_TSTMPL | ABP_CREATION_TSTMPL | 표준 |
| submitted_by | ABP_CREATION_USER | ABP_CREATION_USER | 표준 |

---

## 6. 파일 생성 체크리스트

### 6.1 신규 도메인 파일 (10개)

- [ ] ze_budg_class_lvl.doma.xml
- [ ] ze_budg_ver_stat.doma.xml
- [ ] ze_budg_carry_ty.doma.xml
- [ ] ze_budg_alloc_mth.doma.xml
- [ ] ze_budg_period_ty.doma.xml
- [ ] ze_budg_mgmt_ty.doma.xml
- [ ] ze_budg_doc_ty.doma.xml
- [ ] ze_budg_exec_stat.doma.xml
- [ ] ze_budg_hier_path.doma.xml
- [ ] ze_budg_weight.doma.xml

### 6.2 신규 데이터 엘리먼트 파일 (6개 + α)

- [ ] ze_budg_class_id.dtel.xml
- [ ] ze_budg_class_lvl.dtel.xml
- [ ] ze_budg_class_code.dtel.xml
- [ ] ze_budg_class_name.dtel.xml
- [ ] ze_budg_ver_id.dtel.xml
- [ ] ze_budg_ver_stat.dtel.xml
- [ ] ze_budg_plan_id.dtel.xml
- [ ] ze_budg_grp_id.dtel.xml
- [ ] ze_budg_exec_id.dtel.xml
- [ ] ze_budg_carry_id.dtel.xml
- [ ] ze_budg_period_id.dtel.xml

---

## 7. 참조 문서

- `BUDG_TABLE_DESIGN_v1.0.md`
- `eAccountingDevGuide/ZEACCOUNTING/src/zea_dmo/` (기존 도메인/데이터 엘리먼트)

---

## 8. 승인

| 역할 | 이름 | 날짜 | 서명 |
|------|------|------|------|
| 작성자 | eAccounting 개발팀 | 2025-10-20 | |
| 검토자 | | | |
| 승인자 | | | |
