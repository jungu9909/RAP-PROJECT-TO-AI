# SAP RAP MCP 도구 개선 요약

## 🎯 개선 목표

Claude Desktop에서 `generate_table_design` 도구가 다양한 형태의 요구사항을 정확하게 처리하도록 개선

---

## 🔧 발견된 문제점

### 1. 요구사항 파싱 문제
- **문제**: 한국어 패턴만 지원하여 영어 요구사항 처리 불가
- **증상**: "Create product table with ID, name, price" → 엔티티 추출 실패

### 2. 테이블명 무시
- **문제**: `table_name` 파라미터를 전달해도 자동 생성된 이름 사용
- **증상**: `table_name="ZCOMMON_CODE"` 전달 → `Z_ORDER` 생성됨

### 3. 필드 생성 실패
- **문제**: 괄호 안의 필드 목록을 추출하지 못함
- **증상**: "(UUID, 코드그룹, 코드값)" → 필드 누락

### 4. 간단한 요구사항 처리 실패
- **문제**: "공통코드 관리 테이블을 설계 해줘" → 기본 필드 생성 안 됨
- **증상**: 엔티티명만 필드로 인식 (예: "GONG")

### 5. 필드명 변환 오류
- **문제**: 한국어 필드명의 영문 변환이 부정확
- **증상**: "코드그룹" → "C" (첫 글자만 추출)

---

## ✅ 구현된 개선사항

### 1. 다국어 요구사항 파싱 지원

#### 변경 파일: `src/generators/requirements_parser.py`

**추가된 기능:**
- 영어 키워드 지원 (table, entity, field, code, name 등)
- 영어 엔티티 추출 패턴
- 영어 필드 추출 패턴
- 영어 데이터 타입 매핑

**예시:**
```python
# Before: 한국어만 지원
"공통코드 관리 테이블" → ✓ 인식
"Create product table" → ✗ 인식 실패

# After: 한영 모두 지원
"공통코드 관리 테이블" → ✓ 인식
"Create product table" → ✓ 인식
```

### 2. 괄호 내 필드 목록 추출

**새로운 함수:** `_extract_fields_from_parentheses()`

**지원 형식:**
- `(UUID, 코드그룹, 코드값)` ✓
- `with fields for ID, name, price` ✓
- `containing: product_id, name, description` ✓

**예시:**
```python
# Before
"테이블 생성 (UUID, 코드)" → 필드 누락

# After
"테이블 생성 (UUID, 코드)" → ['UUID', '코드'] 정확히 추출
```

### 3. table_name 파라미터 적용

**변경 파일:**
- `src/tools/generate_table.py` - `table_name_override` 전달
- `src/generators/table_designer.py` - 우선순위 적용

**예시:**
```python
# Before
table_name="ZCOMMON_CODE" → Z_RANDOM_NAME 생성

# After
table_name="ZCOMMON_CODE" → ZCOMMON_CODE 정확히 생성
```

### 4. 엔티티별 기본 필드 자동 생성

**새로운 함수:**
- `_should_use_default_attributes()` - 기본 필드 사용 판단
- `_get_default_attributes_for_entity()` 개선

**지원 엔티티:**
- 공통코드 → GROUP_CODE, CODE, CODE_NAME, DESCRIPTION, SORT_ORDER
- Product → PRODUCT_ID, PRODUCT_NAME, DESCRIPTION, PRICE, CURRENCY
- Customer → CUSTOMER_ID, NAME, ADDRESS, PHONE, EMAIL
- Order → ORDER_NUMBER, ORDER_DATE, CUSTOMER_ID, TOTAL_AMOUNT, STATUS

**예시:**
```python
# Before
"공통코드 테이블 설계" → GONG (1개 필드만 생성)

# After
"공통코드 테이블 설계" → GROUP_CODE, CODE, CODE_NAME, DESCRIPTION, SORT_ORDER (5개 필드 자동 생성)
```

### 5. 필드명 한영 변환 개선

**변경 파일:** `src/generators/table_designer.py`

**개선 사항:**
- 더 긴 패턴 우선 매칭 (코드그룹 → CODE_GROUP)
- UUID, GUID 지원
- 복합 필드명 정확한 변환

**매핑 테이블:**
```python
'코드그룹' → 'CODE_GROUP'  # Before: 'C'
'코드값' → 'CODE_VALUE'    # Before: 'C'
'사용여부' → 'ACTIVE_FLAG' # Before: 'S'
'정렬순서' → 'SORT_ORDER'  # Before: 'J'
```

### 6. 데이터 타입 매핑 강화

**추가된 패턴:**
```python
'UUID|GUID' → ('RAW', 16)
'코드그룹' → ('CHAR', 10)
'코드값' → ('CHAR', 10)
'정렬순서' → ('NUMC', 3)
'사용여부' → ('CHAR', 1)
```

### 7. Key 필드 인식 개선

**개선된 패턴:**
```python
# UUID 항상 키로 인식
r'^uuid$', r'^guid$'

# 복합 키 인식
r'코드그룹', r'code_group'
r'코드값', r'code_value'
```

---

## 📊 테스트 결과

### Test 1: 간단한 한국어 요구사항

**입력:**
```
"공통코드 관리 테이블을 설계 해줘"
```

**출력:**
- ✅ Table: `Z_COMMON_CODE`
- ✅ Fields: GROUP_CODE, CODE, CODE_NAME, DESCRIPTION, SORT_ORDER
- ✅ Keys: CLIENT, GROUP_CODE, CODE

### Test 2: 상세한 한국어 요구사항

**입력:**
```
requirements: "공통코드 관리를 위한 테이블 생성 (UUID, 코드그룹, 코드값, 코드명, 설명, 정렬순서, 사용여부)"
table_name: "ZCOMMON_CODE"
include_uuid_key: true
```

**출력:**
- ✅ Table: `ZCOMMON_CODE` (table_name 파라미터 적용)
- ✅ Fields: UUID, CODE_GROUP, CODE_VALUE, CODE_NAME, DESCRIPTION, SORT_ORDER, ACTIVE_FLAG
- ✅ Keys: CLIENT, UUID, CODE_GROUP, CODE_VALUE

### Test 3: 영어 요구사항

**입력:**
```
"Create a product table with fields for product ID, product name, description, price, and currency"
```

**출력:**
- ✅ Table: `Z_PRODUCT`
- ✅ Fields: PRODUCT_ID, PRODUCT_NAME, DESCRIPTION, PRICE, CURRENCY
- ✅ Keys: CLIENT, PRODUCT_ID

### Test 4: 전체 RAP 프로그램 생성

**입력:**
```
requirements: "공통코드 관리 시스템 생성 (UUID, 코드그룹, 코드값, 코드명, 설명, 정렬순서, 사용여부)"
scenario: "managed"
```

**출력:**
- ✅ Table: Z_COMMON_CODE
- ✅ Interface View: ZI_COMMON_CODE
- ✅ Consumption View: ZC_COMMON_CODE
- ✅ Behavior Definition: ZI_COMMON_CODE
- ✅ Behavior Implementation: ZBP_I_COMMON_CODE
- ✅ Service Definition: Z_UI_COMMON_CODE_O4
- ✅ Service Binding: Z_UI_COMMON_CODE_O4

---

## 🚀 Claude Desktop 사용 방법

### 1. MCP 서버 재시작

```bash
# 1. Claude Desktop 완전 종료
# 2. 작업 관리자에서 Claude.exe 프로세스 모두 종료
# 3. 10초 대기
# 4. Claude Desktop 다시 시작
```

### 2. 간단한 요청 테스트

**예시 1: 공통코드 테이블**
```
generate_table_design 도구를 사용해서 공통코드 관리 테이블을 설계 해줘
```

**예시 2: 상품 테이블**
```
Product management table 생성해줘
```

**예시 3: 상세 요구사항**
```
공통코드 관리 테이블 생성 (UUID, 코드그룹, 코드값, 코드명, 설명, 사용여부)
테이블명은 ZCOMMON_CODE로 해줘
```

### 3. 전체 RAP 프로그램 생성

```
generate_full_rap_program 도구로 공통코드 관리 시스템을 만들어줘
필드는 UUID, 코드그룹, 코드값, 코드명, 설명, 사용여부가 필요해
```

---

## 📝 수정된 파일 목록

### 핵심 파일

1. **`src/generators/requirements_parser.py`**
   - 다국어 키워드 추가
   - 괄호 내 필드 추출 로직
   - 엔티티별 기본 필드 생성
   - 영어 패턴 지원

2. **`src/generators/table_designer.py`**
   - table_name 파라미터 우선 적용
   - 필드명 한영 변환 개선
   - 테이블명 이중 언더스코어 수정

3. **`src/tools/generate_table.py`**
   - table_name_override 전달

### 영향받는 도구

| 도구 | 영향 | 상태 |
|------|------|------|
| generate_table_design | 직접 영향 | ✅ 개선 완료 |
| generate_full_rap_program | 간접 영향 | ✅ 자동 적용 |
| generate_cds_views | 영향 없음 | ✅ 정상 작동 |
| generate_behavior_* | 영향 없음 | ✅ 정상 작동 |
| generate_service_* | 영향 없음 | ✅ 정상 작동 |

---

## 🎓 사용 팁

### 1. 간단한 요청으로 시작
```
"공통코드 테이블 설계해줘"
→ 자동으로 적절한 필드 생성
```

### 2. 필요한 필드 명시
```
"상품 테이블 (상품ID, 상품명, 가격, 재고수량)"
→ 명시된 필드 정확히 생성
```

### 3. 테이블명 지정
```
table_name="ZPRODUCT_MASTER"
→ 자동 생성 대신 지정한 이름 사용
```

### 4. UUID 키 사용
```
include_uuid_key=true
→ UUID 필드 자동 추가 및 키로 설정
```

---

## 🔍 검증 방법

### 로컬 테스트

```bash
cd C:\neo\sap_rap_mcp

# 간단한 요청 테스트
py test_simple_request.py

# 다양한 엔티티 테스트
py test_other_entities.py

# 전체 RAP 프로그램 테스트
py test_full_program.py

# 실제 케이스 테스트
py test_actual_case.py
```

### Claude Desktop 테스트

1. Claude Desktop 재시작
2. 다음 요청 시도:
   - "공통코드 테이블 설계해줘"
   - "Product table 만들어줘"
   - "공통코드 관리 시스템 생성 (코드그룹, 코드값, 코드명)"

---

## 🎯 개선 효과

### Before
- ❌ 영어 요구사항 처리 불가
- ❌ table_name 파라미터 무시
- ❌ 괄호 내 필드 목록 추출 실패
- ❌ 간단한 요청 처리 불가
- ❌ 필드명 변환 오류

### After
- ✅ 한국어/영어 모두 지원
- ✅ table_name 파라미터 정확히 적용
- ✅ 괄호 내 필드 목록 정확히 추출
- ✅ 간단한 요청만으로 적절한 테이블 자동 생성
- ✅ 필드명 정확한 한영 변환

---

## 📌 주요 성과

1. **사용성 향상**: "공통코드 테이블 설계해줘" 같은 간단한 요청만으로 완성도 높은 테이블 생성
2. **다국어 지원**: 한국어/영어 요구사항 모두 처리 가능
3. **정확도 향상**: table_name, 필드 목록 등 모든 파라미터 정확히 반영
4. **자동화**: 엔티티 타입별로 적절한 기본 필드 자동 생성
5. **확장성**: 새로운 엔티티 타입 쉽게 추가 가능

---

생성일: 2025-10-18
작성자: Claude Code Assistant
버전: 1.0
