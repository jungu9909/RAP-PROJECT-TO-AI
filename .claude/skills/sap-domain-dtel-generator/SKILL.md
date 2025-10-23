# SAP Domain & Data Element Generator Skill

## 목적

SAP ADT에서 인식 가능한 도메인(Domain)과 데이터 엘리먼트(Data Element)를 생성하는 스킬입니다.

## 핵심 원칙

### 1. 도메인과 데이터 엘리먼트의 관계

- **도메인(Domain)**: 기술적 속성 정의 (데이터 타입, 길이, 값 범위)
- **데이터 엘리먼트(Data Element)**: 의미적 속성 정의 (필드 레이블, 도움말)
- 하나의 도메인에 여러 데이터 엘리먼트가 연결 가능
- 일반적으로 1:1 관계로 사용 (도메인명 = 데이터 엘리먼트명)

### 2. 명명 규칙

- **도메인**: `ZE_{ATTRIBUTE}` (예: `ZE_CODE_GRP`, `ZE_STATUS`)
- **데이터 엘리먼트**: 도메인과 동일 (예: `ZE_CODE_GRP`, `ZE_STATUS`)
- 프로젝트 접두사: `ZE_` (Z + EA의 E)

## 파일 구조

### 도메인 파일 (.doma.xml)

#### 기본 도메인 (값 범위 없음)

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_CODE_GRP</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000020</LENG>
    <OUTPUTLEN>000020</OUTPUTLEN>
    <DDTEXT>Code Group</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 고정값 도메인 (Fixed Values)

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_STATUS</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000001</LENG>
    <OUTPUTLEN>000001</OUTPUTLEN>
    <VALEXI>X</VALEXI>
    <DDTEXT>Status</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
   <DD07V_TAB>
    <DD07V>
     <DOMNAME>ZE_STATUS</DOMNAME>
     <VALPOS>0001</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>Y</DOMVALUE_L>
     <DDTEXT>사용</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_STATUS</DOMNAME>
     <VALPOS>0002</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>N</DOMVALUE_L>
     <DDTEXT>미사용</DDTEXT>
    </DD07V>
   </DD07V_TAB>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 데이터 엘리먼트 파일 (.dtel.xml)

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZE_CODE_GRP</ROLLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMNAME>ZE_CODE_GRP</DOMNAME>
    <HEADLEN>55</HEADLEN>
    <SCRLEN1>10</SCRLEN1>
    <SCRLEN2>20</SCRLEN2>
    <SCRLEN3>40</SCRLEN3>
    <DDTEXT>코드 그룹</DDTEXT>
    <REPTEXT>코드 그룹</REPTEXT>
    <SCRTEXT_S>코드그룹</SCRTEXT_S>
    <SCRTEXT_M>코드 그룹</SCRTEXT_M>
    <SCRTEXT_L>코드 그룹</SCRTEXT_L>
    <DTELMASTER>E</DTELMASTER>
    <REFKIND>D</REFKIND>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
```

## 데이터 타입별 정의

### 1. CHAR (문자열)

```xml
<DATATYPE>CHAR</DATATYPE>
<LENG>000020</LENG>
<OUTPUTLEN>000020</OUTPUTLEN>
```

### 2. NUMC (숫자 문자)

```xml
<DATATYPE>NUMC</DATATYPE>
<LENG>000004</LENG>
<OUTPUTLEN>000004</OUTPUTLEN>
```

### 3. DATS (날짜)

```xml
<DATATYPE>DATS</DATATYPE>
<LENG>000008</LENG>
<OUTPUTLEN>000010</OUTPUTLEN>
```

### 4. INT8 (정수)

```xml
<DATATYPE>INT8</DATATYPE>
<LENG>000019</LENG>
<OUTPUTLEN>000019</OUTPUTLEN>
```

### 5. DEC (소수)

```xml
<DATATYPE>DEC</DATATYPE>
<LENG>000015</LENG>
<DECIMALS>000002</DECIMALS>
<OUTPUTLEN>000017</OUTPUTLEN>
```

## 필드 레이블 가이드

### 레이블 길이별 용도

- **SCRTEXT_S** (10자): 컬럼 헤더 (짧은 버전)
- **SCRTEXT_M** (20자): 일반 필드 레이블
- **SCRTEXT_L** (40자): 상세 설명
- **REPTEXT**: 리포트 출력용
- **DDTEXT**: 기술 문서용

### 한글 레이블 작성 원칙

```xml
<DDTEXT>코드 그룹</DDTEXT>
<REPTEXT>코드 그룹</REPTEXT>
<SCRTEXT_S>코드그룹</SCRTEXT_S>      <!-- 공백 제거 -->
<SCRTEXT_M>코드 그룹</SCRTEXT_M>
<SCRTEXT_L>코드 그룹</SCRTEXT_L>
```

## 프로젝트 표준 도메인/데이터 엘리먼트

### 기본 타입

| 이름        | 타입 | 길이 | 설명        | 용도                      |
| ----------- | ---- | ---- | ----------- | ------------------------- |
| ZE_CODE_GRP | CHAR | 20   | 코드 그룹   | 공통코드 그룹 식별자      |
| ZE_CODE_VAL | CHAR | 20   | 코드 값     | 공통코드 값               |
| ZE_CODE_NM  | CHAR | 100  | 코드 이름   | 공통코드 이름 (한글/영문) |
| ZE_CODE_TXT | CHAR | 200  | 코드 텍스트 | 공통코드 설명             |
| ZE_STATUS   | CHAR | 1    | 상태        | 사용(Y)/미사용(N)         |
| ZE_FLAG     | CHAR | 1    | 플래그      | X/공백                    |
| ZE_DESC     | CHAR | 1000 | 설명        | 상세 설명                 |

### 순서 및 정렬

| 이름         | 타입 | 길이 | 설명                  |
| ------------ | ---- | ---- | --------------------- |
| ZE_DISP_ORD  | NUMC | 3    | 표시 순서 (001-999)   |
| ZE_DISP_ORD4 | NUMC | 4    | 표시 순서 (0001-9999) |

### 날짜 및 시간

| 이름          | 타입 | 길이 | 설명        |
| ------------- | ---- | ---- | ----------- |
| ZE_YEAR       | NUMC | 4    | 연도 (YYYY) |
| ZE_VALID_FROM | DATS | 8    | 유효 시작일 |
| ZE_VALID_TO   | DATS | 8    | 유효 종료일 |

### 금액 및 수량

| 이름       | 타입 | 길이 | 소수점 | 설명   |
| ---------- | ---- | ---- | ------ | ------ |
| ZE_AMOUNT  | DEC  | 15   | 2      | 금액   |
| ZE_PERCENT | DEC  | 5    | 2      | 백분율 |

## 신규 도메인 생성 예시

### 예시 1: 시스템 설정 키 (ZE_SETTING_KEY)

**파일 1: ze_setting_key.doma.xml**

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_SETTING_KEY</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000050</LENG>
    <OUTPUTLEN>000050</OUTPUTLEN>
    <DDTEXT>System Setting Key</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
  </asx:values>
 </asx:abap>
</abapGit>
```

**파일 2: ze_setting_key.dtel.xml**

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZE_SETTING_KEY</ROLLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMNAME>ZE_SETTING_KEY</DOMNAME>
    <HEADLEN>55</HEADLEN>
    <SCRLEN1>10</SCRLEN1>
    <SCRLEN2>20</SCRLEN2>
    <SCRLEN3>40</SCRLEN3>
    <DDTEXT>시스템 설정 키</DDTEXT>
    <REPTEXT>설정 키</REPTEXT>
    <SCRTEXT_S>설정키</SCRTEXT_S>
    <SCRTEXT_M>시스템 설정 키</SCRTEXT_M>
    <SCRTEXT_L>시스템 설정 키</SCRTEXT_L>
    <DTELMASTER>E</DTELMASTER>
    <REFKIND>D</REFKIND>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 예시 2: 회계연도 상태 (고정값 포함)

**파일 1: ze_fiscal_status.doma.xml**

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000010</LENG>
    <OUTPUTLEN>000010</OUTPUTLEN>
    <VALEXI>X</VALEXI>
    <DDTEXT>Fiscal Year Status</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
   <DD07V_TAB>
    <DD07V>
     <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
     <VALPOS>0001</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>OPEN</DOMVALUE_L>
     <DDTEXT>개방</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
     <VALPOS>0002</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>CLOSED</DOMVALUE_L>
     <DDTEXT>마감</DDTEXT>
    </DD07V>
    <DD07V>
     <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
     <VALPOS>0003</VALPOS>
     <DDLANGUAGE>E</DDLANGUAGE>
     <DOMVALUE_L>CURRENT</DOMVALUE_L>
     <DDTEXT>현재</DDTEXT>
    </DD07V>
   </DD07V_TAB>
  </asx:values>
 </asx:abap>
</abapGit>
```

**파일 2: ze_fiscal_status.dtel.xml**

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZE_FISCAL_STATUS</ROLLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
    <HEADLEN>55</HEADLEN>
    <SCRLEN1>10</SCRLEN1>
    <SCRLEN2>20</SCRLEN2>
    <SCRLEN3>40</SCRLEN3>
    <DDTEXT>회계연도 상태</DDTEXT>
    <REPTEXT>회계연도 상태</REPTEXT>
    <SCRTEXT_S>회계상태</SCRTEXT_S>
    <SCRTEXT_M>회계연도 상태</SCRTEXT_M>
    <SCRTEXT_L>회계연도 상태</SCRTEXT_L>
    <DTELMASTER>E</DTELMASTER>
    <REFKIND>D</REFKIND>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
```

## 체크리스트

도메인/데이터 엘리먼트 생성 시 확인사항:

- [ ] 도메인 파일 (.doma.xml) 생성
- [ ] 데이터 엘리먼트 파일 (.dtel.xml) 생성
- [ ] 명명 규칙 준수 (ZE\_\*)
- [ ] 적절한 데이터 타입 선택
- [ ] 길이 및 출력 길이 정의
- [ ] 고정값이 필요한 경우 DD07V_TAB 추가
- [ ] 한글 레이블 작성 (SCRTEXT_S/M/L)
- [ ] REFKIND='D' 설정 (도메인 참조)
- [ ] ABAP_LANGUAGE_VERSION=5 설정

## 주의사항

1. **도메인명과 데이터 엘리먼트명 일치**

   - 일반적으로 동일한 이름 사용
   - 특별한 경우에만 다른 이름 사용

2. **고정값 도메인**

   - `<VALEXI>X</VALEXI>` 필수
   - DD07V_TAB에 값 정의
   - VALPOS는 순차적으로 증가

3. **한글 레이블**

   - SCRTEXT_S는 공백 제거 (10자 제한)
   - 일관된 용어 사용
   - 약어 사용 시 표준 약어 사용

4. **파일 위치**
   - 도메인/데이터 엘리먼트: `ZEACCOUNTING/src/zea_core/zea_dmo/`
   - 패키지: `ZEA_DMO` (Domain Objects)

## 참고 자료

- 기존 도메인/데이터 엘리먼트: `ZEACCOUNTING/src/zea_core/zea_dmo/`
- Design 문서: `.kiro/specs/budget/common-module-rap/design.md`
