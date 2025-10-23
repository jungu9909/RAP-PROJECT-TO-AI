# Design Document

## Overview

본 문서는 SAP RAP 개발 시 데이터 엘리먼트 Field Labels (SCRTEXT_S, SCRTEXT_M, SCRTEXT_L, REPTEXT)를 체계적으로 작성하기 위한 상세 설계를 제공합니다. 일관성 있는 레이블 작성은 사용자 경험을 향상시키고, 유지보수성을 높이며, 다국어 지원을 용이하게 합니다.

## Architecture

### Field Label 계층 구조

```
SCRTEXT_S (10자)     →  핵심 개념만
    ↓
SCRTEXT_M (20자)     →  핵심 개념 + 주요 컨텍스트
    ↓
SCRTEXT_L (40자)     →  완전한 설명
    ↓
REPTEXT (55자)       →  가장 상세한 설명 (컬럼 헤더용)
```

### UI Context별 Label 사용 매핑

```
┌─────────────────────────────────────────────────────────┐
│                    Fiori Elements UI                    │
├─────────────────────────────────────────────────────────┤
│  List Report (테이블)                                   │
│    - Column Headers: SCRTEXT_M (기본)                   │
│    - Narrow Columns: SCRTEXT_S                          │
│    - Wide Columns: REPTEXT                              │
├─────────────────────────────────────────────────────────┤
│  Object Page (상세 화면)                                │
│    - Form Labels: SCRTEXT_L                             │
│    - Compact Sections: SCRTEXT_M                        │
├─────────────────────────────────────────────────────────┤
│  Filter Bar (필터)                                      │
│    - Filter Labels: SCRTEXT_S or SCRTEXT_M              │
├─────────────────────────────────────────────────────────┤
│  Value Help Dialog                                      │
│    - Column Headers: SCRTEXT_M                          │
│    - Search Fields: SCRTEXT_L                           │
└─────────────────────────────────────────────────────────┘
```

## Components and Interfaces

### 1. Field Label 작성 템플릿

#### 비즈니스 필드 템플릿

##### 코드 필드 (Code Fields)

| Label Type | Pattern       | Example (공통코드) | Example (조직코드) |
| ---------- | ------------- | ------------------ | ------------------ |
| SCRTEXT_S  | 코드          | 코드               | 코드               |
| SCRTEXT_M  | [엔티티]코드  | 공통코드           | 조직코드           |
| SCRTEXT_L  | [엔티티] 코드 | 공통 코드          | 조직 코드          |
| REPTEXT    | [엔티티] 코드 | 공통 코드          | 조직 코드          |

##### 이름 필드 (Name Fields)

| Label Type | Pattern       | Example (사용자명) | Example (부서명) |
| ---------- | ------------- | ------------------ | ---------------- |
| SCRTEXT_S  | 이름          | 이름               | 이름             |
| SCRTEXT_M  | [엔티티]명    | 사용자명           | 부서명           |
| SCRTEXT_L  | [엔티티] 이름 | 사용자 이름        | 부서 이름        |
| REPTEXT    | [엔티티] 이름 | 사용자 이름        | 부서 이름        |

##### 일자 필드 (Date Fields)

| Label Type | Pattern     | Example (승인일자) | Example (시작일자) |
| ---------- | ----------- | ------------------ | ------------------ |
| SCRTEXT_S  | 일자        | 일자               | 일자               |
| SCRTEXT_M  | [업무]일자  | 승인일자           | 시작일자           |
| SCRTEXT_L  | [업무] 일자 | 승인 일자          | 시작 일자          |
| REPTEXT    | [업무] 일자 | 승인 일자          | 시작 일자          |

##### 금액 필드 (Amount Fields)

| Label Type | Pattern     | Example (예산금액) | Example (집행금액) |
| ---------- | ----------- | ------------------ | ------------------ |
| SCRTEXT_S  | 금액        | 금액               | 금액               |
| SCRTEXT_M  | [항목]금액  | 예산금액           | 집행금액           |
| SCRTEXT_L  | [항목] 금액 | 예산 금액          | 집행 금액          |
| REPTEXT    | [항목] 금액 | 예산 금액          | 집행 금액          |

##### 상태 필드 (Status Fields)

| Label Type | Pattern         | Example (승인상태) | Example (처리상태) |
| ---------- | --------------- | ------------------ | ------------------ |
| SCRTEXT_S  | 상태            | 상태               | 상태               |
| SCRTEXT_M  | [프로세스]상태  | 승인상태           | 처리상태           |
| SCRTEXT_L  | [프로세스] 상태 | 승인 상태          | 처리 상태          |
| REPTEXT    | [프로세스] 상태 | 승인 상태          | 처리 상태          |

##### 설명 필드 (Description Fields)

| Label Type | Pattern     | Example (비고) | Example (상세설명) |
| ---------- | ----------- | -------------- | ------------------ |
| SCRTEXT_S  | 설명        | 설명           | 설명               |
| SCRTEXT_M  | [대상] 설명 | 비고           | 상세설명           |
| SCRTEXT_L  | [대상] 설명 | 비고           | 상세 설명          |
| REPTEXT    | [대상] 설명 | 비고           | 상세 설명          |

#### 기술 필드 템플릿

##### UUID 필드

| Label Type | Pattern              | Example (공통코드 ID) | Example (조직 ID) |
| ---------- | -------------------- | --------------------- | ----------------- |
| SCRTEXT_S  | ID                   | ID                    | ID                |
| SCRTEXT_M  | [엔티티]ID           | 공통코드ID            | 조직ID            |
| SCRTEXT_L  | [엔티티] 고유 ID     | 공통코드 고유 ID      | 조직 고유 ID      |
| REPTEXT    | [엔티티] 고유 식별자 | 공통코드 고유 식별자  | 조직 고유 식별자  |

##### 관리 필드 (Administrative Fields)

| 필드 타입             | SCRTEXT_S    | SCRTEXT_M           | SCRTEXT_L           | REPTEXT             |
| --------------------- | ------------ | ------------------- | ------------------- | ------------------- |
| created_by            | 생성자       | 생성자              | 생성자              | 생성자              |
| created_at            | 생성일시     | 생성 일시           | 생성 일시           | 생성 일시           |
| last_changed_by       | 변경자       | 최종 변경자         | 최종 변경자         | 최종 변경자         |
| last_changed_at       | 변경일시     | 최종 변경 일시      | 최종 변경 일시      | 최종 변경 일시      |
| local_last_changed_at | 로컬변경일시 | 로컬 최종 변경 일시 | 로컬 최종 변경 일시 | 로컬 최종 변경 일시 |

##### 플래그 필드 (Flag Fields)

| Label Type | Pattern     | Example (시스템 여부) | Example (사용 여부) |
| ---------- | ----------- | --------------------- | ------------------- |
| SCRTEXT_S  | 여부        | 여부                  | 여부                |
| SCRTEXT_M  | [속성] 여부 | 시스템 여부           | 사용 여부           |
| SCRTEXT_L  | [속성] 여부 | 시스템 코드 여부      | 사용 여부           |
| REPTEXT    | [속성] 여부 | 시스템 코드 여부      | 사용 여부           |

### 2. 공통 모듈 데이터 엘리먼트 예시

#### ZE_CODE_GRP (코드 그룹)

```xml
<DD04V>
  <ROLLNAME>ZE_CODE_GRP</ROLLNAME>
  <DDLANGUAGE>K</DDLANGUAGE>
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
</DD04V>
```

#### ZE_CODE_VAL (코드 값)

```xml
<DD04V>
  <ROLLNAME>ZE_CODE_VAL</ROLLNAME>
  <DDLANGUAGE>K</DDLANGUAGE>
  <DOMNAME>ZE_CODE_VAL</DOMNAME>
  <HEADLEN>55</HEADLEN>
  <SCRLEN1>10</SCRLEN1>
  <SCRLEN2>20</SCRLEN2>
  <SCRLEN3>40</SCRLEN3>
  <DDTEXT>코드 값</DDTEXT>
  <REPTEXT>코드 값</REPTEXT>
  <SCRTEXT_S>코드값</SCRTEXT_S>
  <SCRTEXT_M>코드 값</SCRTEXT_M>
  <SCRTEXT_L>코드 값</SCRTEXT_L>
  <DTELMASTER>E</DTELMASTER>
</DD04V>
```

#### ZE_CODE_NM (코드 이름)

```xml
<DD04V>
  <ROLLNAME>ZE_CODE_NM</ROLLNAME>
  <DDLANGUAGE>K</DDLANGUAGE>
  <DOMNAME>ZE_CODE_NM</DOMNAME>
  <HEADLEN>55</HEADLEN>
  <SCRLEN1>10</SCRLEN1>
  <SCRLEN2>20</SCRLEN2>
  <SCRLEN3>40</SCRLEN3>
  <DDTEXT>코드 이름</DDTEXT>
  <REPTEXT>코드 이름</REPTEXT>
  <SCRTEXT_S>코드이름</SCRTEXT_S>
  <SCRTEXT_M>코드 이름</SCRTEXT_M>
  <SCRTEXT_L>코드 이름</SCRTEXT_L>
  <DTELMASTER>E</DTELMASTER>
</DD04V>
```

#### ZE_SETTING_KEY (시스템 설정 키)

```xml
<DD04V>
  <ROLLNAME>ZE_SETTING_KEY</ROLLNAME>
  <DDLANGUAGE>K</DDLANGUAGE>
  <DOMNAME>ZE_SETTING_KEY</DOMNAME>
  <HEADLEN>55</HEADLEN>
  <SCRLEN1>10</SCRLEN1>
  <SCRLEN2>20</SCRLEN2>
  <SCRLEN3>40</SCRLEN3>
  <DDTEXT>시스템 설정 키</DDTEXT>
  <REPTEXT>시스템 설정 키</REPTEXT>
  <SCRTEXT_S>설정키</SCRTEXT_S>
  <SCRTEXT_M>시스템 설정 키</SCRTEXT_M>
  <SCRTEXT_L>시스템 설정 키</SCRTEXT_L>
  <DTELMASTER>E</DTELMASTER>
</DD04V>
```

#### ZE_SETTING_VAL (시스템 설정 값)

```xml
<DD04V>
  <ROLLNAME>ZE_SETTING_VAL</ROLLNAME>
  <DDLANGUAGE>K</DDLANGUAGE>
  <DOMNAME>ZE_SETTING_VAL</DOMNAME>
  <HEADLEN>55</HEADLEN>
  <SCRLEN1>10</SCRLEN1>
  <SCRLEN2>20</SCRLEN2>
  <SCRLEN3>40</SCRLEN3>
  <DDTEXT>시스템 설정 값</DDTEXT>
  <REPTEXT>시스템 설정 값</REPTEXT>
  <SCRTEXT_S>설정값</SCRTEXT_S>
  <SCRTEXT_M>시스템 설정 값</SCRTEXT_M>
  <SCRTEXT_L>시스템 설정 값</SCRTEXT_L>
  <DTELMASTER>E</DTELMASTER>
</DD04V>
```

#### ZE_STATUS (상태)

```xml
<DD04V>
  <ROLLNAME>ZE_STATUS</ROLLNAME>
  <DDLANGUAGE>K</DDLANGUAGE>
  <DOMNAME>ZE_STATUS</DOMNAME>
  <HEADLEN>55</HEADLEN>
  <SCRLEN1>10</SCRLEN1>
  <SCRLEN2>20</SCRLEN2>
  <SCRLEN3>40</SCRLEN3>
  <DDTEXT>사용 여부</DDTEXT>
  <REPTEXT>사용 여부</REPTEXT>
  <SCRTEXT_S>사용여부</SCRTEXT_S>
  <SCRTEXT_M>사용 여부</SCRTEXT_M>
  <SCRTEXT_L>사용 여부</SCRTEXT_L>
  <DTELMASTER>E</DTELMASTER>
</DD04V>
```

#### ZE_DISP_ORD (표시 순서)

```xml
<DD04V>
  <ROLLNAME>ZE_DISP_ORD</ROLLNAME>
  <DDLANGUAGE>K</DDLANGUAGE>
  <DOMNAME>ZE_DISP_ORD</DOMNAME>
  <HEADLEN>55</HEADLEN>
  <SCRLEN1>10</SCRLEN1>
  <SCRLEN2>20</SCRLEN2>
  <SCRLEN3>40</SCRLEN3>
  <DDTEXT>표시 순서</DDTEXT>
  <REPTEXT>표시 순서</REPTEXT>
  <SCRTEXT_S>순서</SCRTEXT_S>
  <SCRTEXT_M>표시 순서</SCRTEXT_M>
  <SCRTEXT_L>표시 순서</SCRTEXT_L>
  <DTELMASTER>E</DTELMASTER>
</DD04V>
```

#### ZE_LOG_LEVEL (로그 레벨)

```xml
<DD04V>
  <ROLLNAME>ZE_LOG_LEVEL</ROLLNAME>
  <DDLANGUAGE>K</DDLANGUAGE>
  <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
  <HEADLEN>55</HEADLEN>
  <SCRLEN1>10</SCRLEN1>
  <SCRLEN2>20</SCRLEN2>
  <SCRLEN3>40</SCRLEN3>
  <DDTEXT>로그 레벨</DDTEXT>
  <REPTEXT>로그 레벨</REPTEXT>
  <SCRTEXT_S>로그레벨</SCRTEXT_S>
  <SCRTEXT_M>로그 레벨</SCRTEXT_M>
  <SCRTEXT_L>로그 레벨</SCRTEXT_L>
  <DTELMASTER>E</DTELMASTER>
</DD04V>
```

#### ZE_FILE_TYPE (파일 타입)

```xml
<DD04V>
  <ROLLNAME>ZE_FILE_TYPE</ROLLNAME>
  <DDLANGUAGE>K</DDLANGUAGE>
  <DOMNAME>ZE_FILE_TYPE</DOMNAME>
  <HEADLEN>55</HEADLEN>
  <SCRLEN1>10</SCRLEN1>
  <SCRLEN2>20</SCRLEN2>
  <SCRLEN3>40</SCRLEN3>
  <DDTEXT>파일 타입</DDTEXT>
  <REPTEXT>파일 타입</REPTEXT>
  <SCRTEXT_S>파일타입</SCRTEXT_S>
  <SCRTEXT_M>파일 타입</SCRTEXT_M>
  <SCRTEXT_L>파일 타입</SCRTEXT_L>
  <DTELMASTER>E</DTELMASTER>
</DD04V>
```

## Data Models

### Field Label 속성 정의

| 속성         | 필드명    | 최대 길이 | 한글 권장 길이 | 용도                    |
| ------------ | --------- | --------- | -------------- | ----------------------- |
| Short Label  | SCRTEXT_S | 10자      | 2-5자          | 좁은 컬럼, 필터, 모바일 |
| Medium Label | SCRTEXT_M | 20자      | 4-10자         | 테이블 헤더, 일반 폼    |
| Long Label   | SCRTEXT_L | 40자      | 6-20자         | 상세 폼, Value Help     |
| Heading      | REPTEXT   | 55자      | 8-27자         | 넓은 컬럼 헤더, 리포트  |

### 한글 글자 수 계산 규칙

- 한글 1자 = 2 bytes (UTF-8 기준 3 bytes이지만 SAP는 2 bytes로 계산)
- 영문/숫자 1자 = 1 byte
- 공백 1자 = 1 byte

**예시:**

- "코드그룹" = 4자 (한글 4자) = 8 bytes
- "코드 그룹" = 5자 (한글 4자 + 공백 1자) = 9 bytes
- "Code Group" = 10자 (영문 9자 + 공백 1자) = 10 bytes

## Error Handling

### Label 길이 초과 처리

#### 문제 상황

한글 레이블이 권장 길이를 초과하는 경우

#### 해결 방법

1. **축약 전략**

   - 불필요한 조사 제거: "~의", "~에 대한" 등
   - 동의어 사용: "관리" → "관리", "정보" → "정보" (문맥에 따라)
   - 복합어 단순화: "시스템 관리자" → "관리자"

2. **계층적 축약**

   ```
   원본: "예산 집행 승인 요청 일자"

   SCRTEXT_S: "일자" (4자)
   SCRTEXT_M: "승인요청일자" (6자)
   SCRTEXT_L: "예산 집행 승인 요청 일자" (12자)
   REPTEXT: "예산 집행 승인 요청 일자" (12자)
   ```

3. **약어 사용 (최소화)**
   - 일반적으로 인정되는 약어만 사용
   - 예: "번호" → "No", "아이디" → "ID"
   - 비권장: 임의 약어 생성

### 일관성 오류 처리

#### 문제 상황

동일 엔티티에 대해 서로 다른 레이블 사용

#### 해결 방법

1. **용어 사전 관리**

   - 프로젝트 레벨 용어 사전 유지
   - 엔티티별 표준 레이블 정의
   - 코드 리뷰 시 용어 일관성 검증

2. **검증 체크리스트**
   ```
   ☐ 동일 도메인을 사용하는 모든 데이터 엘리먼트가 일관된 패턴을 따르는가?
   ☐ 유사한 비즈니스 의미를 가진 필드들이 유사한 레이블을 사용하는가?
   ☐ 모든 레이블이 한글로 작성되었는가?
   ☐ 각 레이블 길이가 제한을 준수하는가?
   ```

## Testing Strategy

### 1. Label 길이 검증 테스트

**목적:** 모든 데이터 엘리먼트의 레이블이 길이 제한을 준수하는지 확인

**방법:**

```sql
-- SE16N 또는 ABAP 프로그램으로 검증
SELECT rollname, scrtext_s, scrtext_m, scrtext_l, reptext
FROM dd04t
WHERE ddlanguage = 'K'
  AND rollname LIKE 'ZE_%'
  AND ( LENGTH(scrtext_s) > 10
     OR LENGTH(scrtext_m) > 20
     OR LENGTH(scrtext_l) > 40
     OR LENGTH(reptext) > 55 )
```

**기대 결과:** 0건 (모든 레이블이 길이 제한 준수)

### 2. Label 완전성 검증 테스트

**목적:** 모든 데이터 엘리먼트가 4가지 레이블을 모두 가지고 있는지 확인

**방법:**

```sql
SELECT rollname, scrtext_s, scrtext_m, scrtext_l, reptext
FROM dd04t
WHERE ddlanguage = 'K'
  AND rollname LIKE 'ZE_%'
  AND ( scrtext_s IS NULL OR scrtext_s = ''
     OR scrtext_m IS NULL OR scrtext_m = ''
     OR scrtext_l IS NULL OR scrtext_l = ''
     OR reptext IS NULL OR reptext = '' )
```

**기대 결과:** 0건 (모든 데이터 엘리먼트가 완전한 레이블 보유)

### 3. UI 표시 테스트

**목적:** 실제 Fiori UI에서 레이블이 적절하게 표시되는지 확인

**테스트 케이스:**

| UI Context  | 테스트 항목      | 검증 기준                        |
| ----------- | ---------------- | -------------------------------- |
| List Report | 테이블 컬럼 헤더 | SCRTEXT_M이 잘림 없이 표시       |
| Object Page | 폼 필드 레이블   | SCRTEXT_L이 명확하게 표시        |
| Filter Bar  | 필터 레이블      | SCRTEXT_S가 간결하게 표시        |
| Value Help  | 컬럼 헤더        | SCRTEXT_M이 적절하게 표시        |
| Mobile      | 모든 필드        | SCRTEXT_S가 공간 효율적으로 표시 |

### 4. 일관성 검증 테스트

**목적:** 유사한 필드들이 일관된 레이블 패턴을 따르는지 확인

**방법:**

- 코드 필드들 (code_id, code_group, code_value 등) 레이블 패턴 검증
- 이름 필드들 (name, description 등) 레이블 패턴 검증
- 일자 필드들 (date, timestamp 등) 레이블 패턴 검증
- 관리 필드들 (created_by, created_at 등) 레이블 패턴 검증

**검증 방법:**

```abap
" ABAP 프로그램으로 패턴 검증
DATA: lt_data_elements TYPE TABLE OF dd04v.

SELECT * FROM dd04v
  INTO TABLE lt_data_elements
  WHERE rollname LIKE 'ZE_%'
    AND ddlanguage = 'K'.

" 패턴별 그룹화 및 일관성 검증 로직
```

### 5. 다국어 준비 테스트

**목적:** 향후 영문 레이블 추가 시 문제가 없는지 확인

**검증 항목:**

- 한글 레이블이 영문으로 번역 가능한 구조인지 확인
- 영문 레이블 추가 시 길이 제한 준수 가능 여부 확인 (영문은 한글보다 약 30% 길어짐)
- 기술 용어의 영문 대응어가 명확한지 확인

## Implementation Guidelines

### 1. 데이터 엘리먼트 생성 프로세스

#### Step 1: 도메인 확인

```
1. 기존 도메인 재사용 가능 여부 확인
2. 신규 도메인 필요 시 명명 규칙 준수 (ZE_*)
3. 도메인 기술 속성 정의 (데이터 타입, 길이, 값 범위)
```

#### Step 2: 비즈니스 의미 파악

```
1. 필드의 비즈니스 목적 명확화
2. 사용자가 이해하기 쉬운 용어 선택
3. 프로젝트 용어 사전 참조
```

#### Step 3: 레이블 작성

```
1. SCRTEXT_S: 핵심 개념만 (2-5자)
2. SCRTEXT_M: 핵심 + 컨텍스트 (4-10자)
3. SCRTEXT_L: 완전한 설명 (6-20자)
4. REPTEXT: 가장 상세한 설명 (8-27자)
```

#### Step 4: 검증

```
1. 길이 제한 준수 확인
2. 일관성 확인 (유사 필드와 비교)
3. 가독성 확인 (동료 리뷰)
4. UI 표시 테스트
```

### 2. 레이블 작성 체크리스트

```markdown
## 데이터 엘리먼트 레이블 작성 체크리스트

### 기본 요구사항

- [ ] SCRTEXT_S 작성 완료 (최대 10자)
- [ ] SCRTEXT_M 작성 완료 (최대 20자)
- [ ] SCRTEXT_L 작성 완료 (최대 40자)
- [ ] REPTEXT 작성 완료 (최대 55자)
- [ ] 모든 레이블이 한글로 작성됨

### 길이 준수

- [ ] SCRTEXT_S: 2-5 한글 글자 (권장)
- [ ] SCRTEXT_M: 4-10 한글 글자 (권장)
- [ ] SCRTEXT_L: 6-20 한글 글자 (권장)
- [ ] REPTEXT: 8-27 한글 글자 (권장)

### 패턴 준수

- [ ] 필드 타입에 맞는 패턴 적용 (코드/이름/일자/금액/상태 등)
- [ ] 계층적 상세도 유지 (S < M < L < REPTEXT)
- [ ] 일관된 용어 사용

### 품질 검증

- [ ] 동료 리뷰 완료
- [ ] UI 표시 테스트 완료
- [ ] 용어 사전과 일치 확인
- [ ] 유사 필드와 일관성 확인
```

### 3. 공통 모듈 데이터 엘리먼트 전체 목록

| 데이터 엘리먼트  | SCRTEXT_S | SCRTEXT_M      | SCRTEXT_L         | REPTEXT           | 비고 |
| ---------------- | --------- | -------------- | ----------------- | ----------------- | ---- |
| ZE_CODE_GRP      | 코드그룹  | 코드 그룹      | 코드 그룹         | 코드 그룹         | 기존 |
| ZE_CODE_VAL      | 코드값    | 코드 값        | 코드 값           | 코드 값           | 기존 |
| ZE_CODE_NM       | 코드이름  | 코드 이름      | 코드 이름         | 코드 이름         | 기존 |
| ZE_CODE_TXT      | 코드설명  | 코드 설명      | 코드 설명         | 코드 설명         | 기존 |
| ZE_STATUS        | 사용여부  | 사용 여부      | 사용 여부         | 사용 여부         | 기존 |
| ZE_DISP_ORD      | 순서      | 표시 순서      | 표시 순서         | 표시 순서         | 기존 |
| ZE_DISP_ORD4     | 순서      | 표시 순서      | 표시 순서 (4자리) | 표시 순서 (4자리) | 기존 |
| ZE_DESC          | 설명      | 설명           | 상세 설명         | 상세 설명         | 기존 |
| ZE_FLAG          | 플래그    | 플래그         | 플래그            | 플래그            | 기존 |
| ZE_YEAR          | 연도      | 회계연도       | 회계연도          | 회계연도          | 기존 |
| ZE_VALID_FROM    | 시작일    | 유효 시작일    | 유효 시작일       | 유효 시작일       | 기존 |
| ZE_VALID_TO      | 종료일    | 유효 종료일    | 유효 종료일       | 유효 종료일       | 기존 |
| ZE_SETTING_KEY   | 설정키    | 시스템 설정 키 | 시스템 설정 키    | 시스템 설정 키    | 신규 |
| ZE_SETTING_VAL   | 설정값    | 시스템 설정 값 | 시스템 설정 값    | 시스템 설정 값    | 신규 |
| ZE_SETTING_TYPE  | 설정타입  | 설정 타입      | 시스템 설정 타입  | 시스템 설정 타입  | 신규 |
| ZE_SETTING_CATE  | 설정범주  | 설정 범주      | 시스템 설정 범주  | 시스템 설정 범주  | 신규 |
| ZE_LOG_LEVEL     | 로그레벨  | 로그 레벨      | 로그 레벨         | 로그 레벨         | 신규 |
| ZE_LOG_MODULE    | 로그모듈  | 로그 모듈      | 로그 모듈 이름    | 로그 모듈 이름    | 신규 |
| ZE_FILE_TYPE     | 파일타입  | 파일 타입      | 파일 타입         | 파일 타입         | 신규 |
| ZE_FILE_SIZE     | 파일크기  | 파일 크기      | 파일 크기 (Bytes) | 파일 크기 (Bytes) | 신규 |
| ZE_FILE_PATH     | 파일경로  | 파일 경로      | 파일 경로         | 파일 경로         | 신규 |
| ZE_FISCAL_STATUS | 회계상태  | 회계연도 상태  | 회계연도 상태     | 회계연도 상태     | 신규 |

### 4. ADT에서 데이터 엘리먼트 생성 방법

#### GUI 방식 (SE11)

```
1. SE11 트랜잭션 실행
2. Data Type 선택, 데이터 엘리먼트 이름 입력 (ZE_*)
3. Create 버튼 클릭
4. Domain 필드에 도메인 입력
5. Field Label 탭에서 레이블 입력:
   - Short (SCRTEXT_S): 최대 10자
   - Medium (SCRTEXT_M): 최대 20자
   - Long (SCRTEXT_L): 최대 40자
   - Heading (REPTEXT): 최대 55자
6. Save → Activate
```

#### ADT 방식 (Eclipse)

```
1. Package에서 우클릭 → New → Other ABAP Repository Object
2. Dictionary → Data Element 선택
3. 이름 입력 (ZE_*), Description 입력
4. Domain 선택
5. Field Labels 입력
6. Save → Activate
```

## Best Practices

### 1. 레이블 작성 원칙

1. **명확성 (Clarity)**

   - 사용자가 즉시 이해할 수 있는 용어 사용
   - 기술 용어보다 비즈니스 용어 우선
   - 약어 사용 최소화

2. **일관성 (Consistency)**

   - 동일한 개념에 동일한 용어 사용
   - 프로젝트 전체에서 통일된 패턴 적용
   - 용어 사전 유지 및 참조

3. **간결성 (Conciseness)**

   - 불필요한 단어 제거
   - 핵심 의미만 전달
   - 길이 제한 준수

4. **계층성 (Hierarchy)**
   - Short → Medium → Long → Heading 순으로 상세도 증가
   - 각 레벨이 이전 레벨의 의미를 포함하거나 확장

### 2. 피해야 할 패턴

❌ **나쁜 예시:**

```
SCRTEXT_S: "코드그룹ID값"  (너무 복잡)
SCRTEXT_M: "코드"  (너무 간단, M이 S보다 짧음)
SCRTEXT_L: "Code Group"  (영문 사용)
REPTEXT: "코드 그룹 식별자 값"  (불필요하게 장황)
```

✅ **좋은 예시:**

```
SCRTEXT_S: "코드그룹"
SCRTEXT_M: "코드 그룹"
SCRTEXT_L: "코드 그룹"
REPTEXT: "코드 그룹"
```

### 3. 용어 사전 관리

프로젝트 레벨에서 표준 용어 사전을 유지합니다:

| 한글 용어 | 영문 용어   | 사용 예시            | 비고 |
| --------- | ----------- | -------------------- | ---- |
| 코드      | Code        | 공통코드, 조직코드   |      |
| 이름      | Name        | 사용자명, 부서명     |      |
| 일자      | Date        | 승인일자, 시작일자   |      |
| 금액      | Amount      | 예산금액, 집행금액   |      |
| 상태      | Status      | 승인상태, 처리상태   |      |
| 여부      | Flag        | 사용여부, 시스템여부 |      |
| 설명      | Description | 상세설명, 비고       |      |
| 순서      | Order       | 표시순서, 정렬순서   |      |

## Summary

본 설계 문서는 SAP RAP 개발 시 데이터 엘리먼트 Field Labels를 체계적으로 작성하기 위한 완전한 가이드를 제공합니다.

**핵심 원칙:**

1. 4가지 레이블 (S/M/L/REPTEXT) 모두 작성
2. 한글 사용, 명확하고 일관된 용어
3. 비즈니스 도메인별 표준 패턴 적용
4. UI Context에 맞는 레이블 길이 선택
5. 용어 사전 유지 및 검증 프로세스 준수

이 가이드를 따르면 사용자 친화적이고 유지보수가 용이한 SAP RAP 애플리케이션을 개발할 수 있습니다.
