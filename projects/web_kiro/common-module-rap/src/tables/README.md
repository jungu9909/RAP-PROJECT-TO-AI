# Common Module RAP - 데이터베이스 테이블 설계

## ⚠️ 중요: 실제 구현 위치

**이 폴더는 설계 문서 및 참조용입니다.**

**실제 SAP 시스템 구현 위치**: `eAccountingDevGuide/ZEACCOUNTING/src/zea_cmm/`

모든 테이블 DDL 파일은 위 경로에 생성되어 있으며, abapGit을 통해 SAP BTP ABAP Environment에 배포됩니다.

## 개요

본 디렉토리는 Common Module의 모든 데이터베이스 테이블 정의를 포함합니다. 모든 테이블은 공통코드(ZEA_CODE) 참조 방식으로 일관되게 설계되었습니다.

## 설계 원칙

### 1. 공통코드 중앙 관리

모든 코드성 필드는 **ZEA_CODE 테이블을 참조**하여 중앙에서 관리합니다:

- ✅ **일관성**: 시스템 전반에 걸쳐 동일한 코드 관리 방식
- ✅ **유연성**: 런타임에 코드 추가/수정 가능
- ✅ **다국어**: 한글/영문 코드명 지원
- ✅ **확장성**: 새로운 코드 타입 추가 용이

### 2. 외래키 제약조건

모든 공통코드 참조 필드는 외래키 제약조건을 설정하여 데이터 무결성을 보장합니다:

```abap
@AbapCatalog.foreignKey.screenCheck : false
field_code_id : sysuuid_x16 not null
  with foreign key [0..*,1] zea_code
    where client = zea_code.client
      and code_id = zea_code.code_id;
```

### 3. Draft 지원

트랜잭션 처리가 필요한 테이블은 Draft 테이블을 함께 생성합니다:

- Active 테이블: 확정된 데이터 저장
- Draft 테이블: 임시 저장 및 편집 중인 데이터

## 테이블 목록

### 1. ZEA_CODE (공통코드)

**목적**: 시스템 전반의 모든 코드값 중앙 관리

**주요 필드**:

- `code_id` (PK): 코드 ID (UUID)
- `code_group`: 코드 그룹 (예: FILE_TYPE, LOG_LEVEL)
- `code_value`: 코드 값 (예: PDF, ERROR)
- `code_name_ko/en`: 코드 이름 (한글/영문)
- `parent_code_id`: 계층 구조 지원

**Draft 지원**: ✅ (ZEA_CODE_D)

**관련 파일**:

- `zea_code.ddls` - Active 테이블
- `zea_code_d.ddls` - Draft 테이블
- `zea_code_indexes.md` - 인덱스 정의

---

### 2. ZEA_SETTING (시스템 설정)

**목적**: 시스템 전역 설정값 관리

**주요 필드**:

- `setting_id` (PK): 설정 ID (UUID)
- `setting_key`: 설정 키 (유니크)
- `setting_value`: 설정 값
- `setting_type_code_id` → **공통코드 참조** (CODE_GROUP='SETTING_TYPE')
- `setting_category_code_id` → **공통코드 참조** (CODE_GROUP='SETTING_CATEGORY')

**공통코드 그룹**:

- `SETTING_TYPE`: STRING, NUMBER, BOOLEAN, JSON
- `SETTING_CATEGORY`: SYSTEM, DATABASE, UI, SECURITY, INTEGRATION

**Draft 지원**: ✅ (ZEA_SETTING_D)

**관련 파일**:

- `zea_setting.ddls` - Active 테이블
- `zea_setting_d.ddls` - Draft 테이블
- `zea_setting_indexes.md` - 인덱스 정의

---

### 3. ZEA_FILE (첨부파일)

**목적**: 첨부파일 메타데이터 관리

**주요 필드**:

- `file_id` (PK): 파일 ID (UUID)
- `file_name`: 파일명
- `file_type_code_id` → **공통코드 참조** (CODE_GROUP='FILE_TYPE')
- `file_size`: 파일 크기 (Bytes)
- `file_path`: 파일 저장 경로
- `mime_type`: MIME 타입 (자유 입력)
- `entity_type/entity_id`: 연결 엔티티 정보

**공통코드 그룹**:

- `FILE_TYPE`: PDF, DOC, DOCX, XLS, XLSX, JPG, PNG

**Draft 지원**: ✅ (ZEA_FILE_D)

**관련 파일**:

- `zea_file.ddls` - Active 테이블
- `zea_file_d.ddls` - Draft 테이블
- `zea_file_indexes.md` - 인덱스 정의

---

### 4. ZEA_LOG (시스템 로그)

**목적**: 시스템 로그 기록 (읽기 전용)

**주요 필드**:

- `log_id` (PK): 로그 ID (UUID)
- `log_level_code_id` → **공통코드 참조** (CODE_GROUP='LOG_LEVEL')
- `log_module`: 모듈명 (자유 입력)
- `log_message`: 로그 메시지
- `log_detail`: 로그 상세 (JSON)
- `user_id`: 사용자 ID
- `created_at`: 생성일시

**공통코드 그룹**:

- `LOG_LEVEL`: ERROR, WARN, INFO, DEBUG, TRACE

**Draft 지원**: ❌ (읽기 전용)

**관련 파일**:

- `zea_log.ddls` - 로그 테이블
- `zea_log_indexes.md` - 인덱스 정의

**특이사항**:

- `@AbapCatalog.dataMaintenance : #DISPLAY_ONLY` (읽기 전용)
- 90일 후 자동 아카이브 (배치 작업)
- 개인정보 자동 마스킹

---

### 5. ZEA_FISCAL_YEAR (회계연도)

**목적**: 회계연도 마스터 데이터 관리

**주요 필드**:

- `fiscal_year_id` (PK): 회계연도 ID (UUID)
- `fiscal_year`: 회계연도 (YYYY, 유니크)
- `start_date`: 시작일
- `end_date`: 종료일
- `fiscal_status_code_id` → **공통코드 참조** (CODE_GROUP='FISCAL_STATUS')
- `is_current`: 현재 회계연도 여부

**공통코드 그룹**:

- `FISCAL_STATUS`: OPEN, CLOSED, CURRENT, PLANNING

**Draft 지원**: ❌ (단순 마스터 데이터)

**관련 파일**:

- `zea_fiscal_year.ddls` - 회계연도 테이블
- `zea_fiscal_year_indexes.md` - 인덱스 정의

**비즈니스 규칙**:

- 동일 회계연도 중복 불가
- 현재 회계연도는 시스템에 하나만 존재
- 종료일은 시작일보다 이후여야 함

---

## 공통코드 그룹 정리

| 코드 그룹        | 사용 테이블     | 예시 값                             | 설명          |
| ---------------- | --------------- | ----------------------------------- | ------------- |
| FILE_TYPE        | ZEA_FILE        | PDF, DOC, DOCX, XLS, XLSX, JPG, PNG | 파일 타입     |
| SETTING_TYPE     | ZEA_SETTING     | STRING, NUMBER, BOOLEAN, JSON       | 설정 값 타입  |
| SETTING_CATEGORY | ZEA_SETTING     | SYSTEM, DATABASE, UI, SECURITY      | 설정 카테고리 |
| LOG_LEVEL        | ZEA_LOG         | ERROR, WARN, INFO, DEBUG, TRACE     | 로그 레벨     |
| FISCAL_STATUS    | ZEA_FISCAL_YEAR | OPEN, CLOSED, CURRENT, PLANNING     | 회계연도 상태 |

## 명명 규칙

### 테이블명

- **Active 테이블**: `ZEA_<entity>` (예: ZEA_CODE, ZEA_FILE)
- **Draft 테이블**: `ZEA_<entity>_D` (예: ZEA_CODE_D, ZEA_FILE_D)

### 필드명

- **공통코드 참조**: `<field>_code_id` (예: file_type_code_id, log_level_code_id)
- **일반 필드**: snake_case 사용
- **플래그**: `is_<property>` (예: is_active, is_current)

### 인덱스 문서

- **파일명**: `<table>_indexes.md` (예: zea_code_indexes.md)

## 데이터 무결성

### 외래키 제약조건

모든 공통코드 참조 필드는 ZEA_CODE 테이블에 대한 외래키 제약조건을 가집니다:

- 참조 무결성 보장
- 사용 중인 공통코드 삭제 방지
- 데이터 일관성 유지

### 유니크 제약조건

- `ZEA_CODE`: (code_group, code_value) 복합 유니크
- `ZEA_SETTING`: setting_key 유니크
- `ZEA_FISCAL_YEAR`: fiscal_year 유니크

## 성능 최적화

### 필수 인덱스

- `ZEA_CODE`: (code_group, code_value) 복합 인덱스
- `ZEA_LOG`: created_at 인덱스 (시간 기반 조회)
- `ZEA_FISCAL_YEAR`: fiscal_year 유니크 인덱스

### 선택적 인덱스

각 테이블의 `*_indexes.md` 파일에 성능 테스트 후 생성할 인덱스 정의

## 다음 단계

1. ✅ 데이터베이스 테이블 생성 완료
2. ⏭️ CDS Views 생성 (Interface, Root, Consumption)
3. ⏭️ Behavior Definitions 생성
4. ⏭️ Service Definitions 및 Bindings 생성
5. ⏭️ Fiori Elements UI Annotations 추가

## 참고사항

- 모든 테이블은 SAP BTP ABAP Environment (Cloud) 환경에서 DDL로 정의됩니다
- Client 필드는 시스템에서 자동 관리되며 CDS View에서는 제외됩니다
- Draft 기능은 RAP Managed Scenario를 사용합니다
- 모든 필드 레이블과 주석은 한글로 작성됩니다
