# ZEA_DMO_CMM - Common Module Domain Objects

## 패키지 개요

공통 모듈(Common Module)의 도메인 및 데이터 엘리먼트를 관리하는 패키지입니다.

## 생성된 객체

### 도메인 (Domains) - 10개

| 도메인명         | 타입 | 길이 | 설명              | Fixed Values |
| ---------------- | ---- | ---- | ----------------- | ------------ |
| ZE_SETTING_KEY   | CHAR | 50   | 시스템 설정 키    | No           |
| ZE_SETTING_VAL   | CHAR | 500  | 시스템 설정 값    | No           |
| ZE_SETTING_TYPE  | CHAR | 10   | 시스템 설정 타입  | Yes (4)      |
| ZE_SETTING_CATE  | CHAR | 20   | 설정 카테고리     | No           |
| ZE_LOG_LEVEL     | CHAR | 5    | 로그 레벨         | Yes (4)      |
| ZE_LOG_MODULE    | CHAR | 20   | 로그 모듈명       | No           |
| ZE_FILE_TYPE     | CHAR | 10   | 파일 타입         | Yes (7)      |
| ZE_FILE_SIZE     | INT8 | 19   | 파일 크기 (Bytes) | No           |
| ZE_FILE_PATH     | CHAR | 255  | 파일 경로         | No           |
| ZE_FISCAL_STATUS | CHAR | 10   | 회계연도 상태     | Yes (3)      |

### ⚠️ Fixed Values 사용 중단

**중요**: Fixed Values는 더 이상 사용하지 않습니다. 모든 코드값은 **ZEA_CODE 공통코드 테이블**에서 관리됩니다.

#### 공통코드 그룹 매핑

| 기존 도메인 Fixed Values | 공통코드 그룹 (CODE_GROUP) | 비고                                |
| ------------------------ | -------------------------- | ----------------------------------- |
| ZE_SETTING_TYPE          | SETTING_TYPE               | STRING, NUMBER, BOOLEAN, JSON       |
| ZE_LOG_LEVEL             | LOG_LEVEL                  | ERROR, WARN, INFO, DEBUG            |
| ZE_FILE_TYPE             | FILE_TYPE                  | PDF, DOC, DOCX, XLS, XLSX, JPG, PNG |
| ZE_FISCAL_STATUS         | FISCAL_STATUS              | OPEN, CLOSED, CURRENT               |

**장점**:

- ✅ 런타임에 코드 추가/수정 가능
- ✅ 다국어 지원 (code_name_ko, code_name_en)
- ✅ 정렬 순서 관리 (sort_order)
- ✅ 일관된 코드 관리 방식

### 데이터 엘리먼트 (Data Elements) - 10개

모든 데이터 엘리먼트는 동일한 이름의 도메인을 참조하며, 한글 필드 레이블이 정의되어 있습니다.

| 데이터 엘리먼트  | 도메인           | Short Label | Medium Label     | Long Label        |
| ---------------- | ---------------- | ----------- | ---------------- | ----------------- |
| ZE_SETTING_KEY   | ZE_SETTING_KEY   | 설정키      | 시스템 설정 키   | 시스템 설정 키    |
| ZE_SETTING_VAL   | ZE_SETTING_VAL   | 설정값      | 시스템 설정 값   | 시스템 설정 값    |
| ZE_SETTING_TYPE  | ZE_SETTING_TYPE  | 설정타입    | 시스템 설정 타입 | 시스템 설정 타입  |
| ZE_SETTING_CATE  | ZE_SETTING_CATE  | 카테고리    | 설정 카테고리    | 설정 카테고리     |
| ZE_LOG_LEVEL     | ZE_LOG_LEVEL     | 로그레벨    | 로그 레벨        | 로그 레벨         |
| ZE_LOG_MODULE    | ZE_LOG_MODULE    | 모듈명      | 로그 모듈명      | 로그 모듈명       |
| ZE_FILE_TYPE     | ZE_FILE_TYPE     | 파일타입    | 파일 타입        | 파일 타입         |
| ZE_FILE_SIZE     | ZE_FILE_SIZE     | 파일크기    | 파일 크기        | 파일 크기 (Bytes) |
| ZE_FILE_PATH     | ZE_FILE_PATH     | 파일경로    | 파일 경로        | 파일 저장 경로    |
| ZE_FISCAL_STATUS | ZE_FISCAL_STATUS | 회계상태    | 회계연도 상태    | 회계연도 상태     |

## 사용 테이블

이 도메인과 데이터 엘리먼트는 다음 테이블에서 사용됩니다:

- **ZEA_CODE**: 공통코드 관리 (모든 코드값의 중앙 저장소)
- **ZEA_SETTING**: 시스템 설정 관리 (ZE_SETTING_KEY, ZE_SETTING_VAL, ~~ZE_SETTING_TYPE~~, ~~ZE_SETTING_CATE~~)
  - setting_type_code_id → ZEA_CODE 참조
  - setting_category_code_id → ZEA_CODE 참조
- **ZEA_FILE**: 파일 관리 (~~ZE_FILE_TYPE~~, ZE_FILE_SIZE, ZE_FILE_PATH)
  - file_type_code_id → ZEA_CODE 참조
- **ZEA_LOG**: 로그 관리 (~~ZE_LOG_LEVEL~~, ZE_LOG_MODULE)
  - log_level_code_id → ZEA_CODE 참조
- **ZEA_FISCAL_YEAR**: 회계연도 관리 (~~ZE_FISCAL_STATUS~~)
  - fiscal_status_code_id → ZEA_CODE 참조

**참고**: 취소선(~~)은 도메인이 직접 사용되지 않고 공통코드 참조로 대체됨을 의미합니다.

## abapGit 사용법

이 패키지는 abapGit 형식으로 관리됩니다.

### Pull (가져오기)

```bash
# abapGit에서 이 패키지를 SAP 시스템으로 가져오기
1. ADT에서 abapGit Repositories 열기
2. Pull 실행
3. 모든 객체가 자동으로 생성됨
```

### Push (내보내기)

```bash
# SAP 시스템의 변경사항을 Git으로 내보내기
1. 객체 수정 후 활성화
2. abapGit에서 Stage & Push
3. 변경사항이 Git에 반영됨
```

## 요구사항 매핑

이 구현은 다음 요구사항을 충족합니다:

- ✅ **Requirement 1.1**: 공통 코드 관리 기반
- ✅ **Requirement 2.1**: 시스템 설정 관리 기반
- ✅ **Requirement 3.1**: Value Help 기반
- ✅ **Requirement 4.1**: 파일 관리 기반
- ✅ **Requirement 5.1**: 로그 관리 기반
- ✅ **Requirement 6.1**: 회계연도 관리 기반

## 다음 단계

Task 1 완료 후 다음 작업:

- **Task 2**: 데이터베이스 테이블 생성 (ZEA_CODE, ZEA_SETTING, ZEA_FILE, ZEA_LOG, ZEA_FISCAL_YEAR)
- **Task 3**: CDS Views 생성
- **Task 4**: Behavior Definitions 생성
- **Task 5**: Behavior Pool 구현

## 참고 문서

- Requirements: `.kiro/specs/common-module-rap/requirements.md`
- Design: `.kiro/specs/common-module-rap/design.md`
- Tasks: `.kiro/specs/common-module-rap/tasks.md`
