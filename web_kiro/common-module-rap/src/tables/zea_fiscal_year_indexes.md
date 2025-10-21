# ZEA_FISCAL_YEAR 테이블 인덱스 정의

## 기본 키

### PRIMARY_KEY

- **목적**: 회계연도 ID의 유니크성 보장
- **필드**:
  - client
  - fiscal_year_id
- **타입**: Primary Key
- **구현**: DDL에 key 키워드로 정의됨

## 유니크 인덱스

### FISCAL_YEAR_UNIQUE

- **목적**: 회계연도가 유니크하도록 보장
- **필드**:
  - fiscal_year
- **타입**: Unique Index
- **생성 방법**: DDL에 @AbapCatalog.uniqueKey 어노테이션으로 정의됨
- **중요도**: 높음 (동일 연도 중복 방지)

## 외래키 제약조건

### FISCAL_STATUS_CODE_FK

- **목적**: 회계연도 상태 공통코드 참조 무결성 보장
- **참조 테이블**: ZEA_CODE
- **참조 필드**: CODE_ID
- **코드 그룹**: FISCAL_STATUS
- **삭제 규칙**: Restrict (참조되는 공통코드 삭제 불가)
- **구현**: DDL에 foreign key 구문으로 정의됨

## 성능 최적화 인덱스

### FISCAL_STATUS_CODE_IDX

- **목적**: 회계연도 상태별 조회 성능 향상
- **필드**: fiscal_status_code_id
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

### IS_CURRENT_IDX

- **목적**: 현재 회계연도 조회 성능 향상
- **필드**: is_current
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

### START_DATE_IDX

- **목적**: 시작일 기준 정렬 및 조회 성능 향상
- **필드**: start_date
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

## 공통코드 설정

### FISCAL_STATUS 코드 그룹

회계연도 상태는 ZEA_CODE 테이블에서 다음과 같이 관리됩니다:

- **CODE_GROUP**: 'FISCAL_STATUS'
- **CODE_VALUE 예시**:
  - 'OPEN' - 개방 (회계연도 진행 중)
  - 'CLOSED' - 마감 (회계연도 종료)
  - 'CURRENT' - 현재 (현재 활성 회계연도)
  - 'PLANNING' - 계획 (차기 회계연도 계획 중, 필요시 추가)

## 비즈니스 규칙

### 회계연도 유니크성

- 동일한 fiscal_year 값은 중복될 수 없습니다
- 예: 2024년 회계연도는 하나만 존재

### 현재 회계연도 관리

- is_current='X'인 회계연도는 시스템에 하나만 존재해야 합니다
- 새로운 회계연도를 현재로 설정 시, 기존 현재 회계연도는 자동으로 해제됩니다
- Behavior Implementation에서 검증 로직 구현 필요

### 날짜 범위 검증

- end_date는 start_date보다 이후여야 합니다
- Behavior Implementation에서 검증 로직 구현 필요

## 참고사항

- fiscal_status_code_id는 ZEA_CODE 테이블의 CODE_ID를 참조합니다
- 회계연도 상태는 공통코드로 관리되어 런타임에 추가/수정 가능합니다
- 회계연도는 예산 관리, 결산 등 재무 모듈에서 핵심적으로 사용됩니다
- 회계연도 마감 시 자동으로 상태가 'CLOSED'로 변경됩니다 (배치 작업 또는 Action)
