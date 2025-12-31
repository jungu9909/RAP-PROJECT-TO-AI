# ZEA_LOG 테이블 인덱스 정의

## 기본 키

### PRIMARY_KEY

- **목적**: 로그 ID의 유니크성 보장
- **필드**:
  - client
  - log_id
- **타입**: Primary Key
- **구현**: DDL에 key 키워드로 정의됨

## 외래키 제약조건

### LOG_LEVEL_CODE_FK

- **목적**: 로그 레벨 공통코드 참조 무결성 보장
- **참조 테이블**: ZEA_CODE
- **참조 필드**: CODE_ID
- **코드 그룹**: LOG_LEVEL
- **삭제 규칙**: Restrict (참조되는 공통코드 삭제 불가)
- **구현**: DDL에 foreign key 구문으로 정의됨

## 성능 최적화 인덱스

### CREATED_AT_IDX

- **목적**: 생성일시 기준 정렬 및 조회 성능 향상 (필수)
- **필드**: created_at
- **타입**: Non-unique Index
- **생성 시점**: 테이블 생성 직후
- **생성 방법**: SE11에서 테이블 생성 후 Indexes 탭에서 생성
- **중요도**: 높음 (로그 조회는 대부분 시간 기준)

### LOG_LEVEL_CODE_IDX

- **목적**: 로그 레벨별 조회 성능 향상
- **필드**: log_level_code_id
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

### LOG_MODULE_IDX

- **목적**: 모듈별 로그 조회 성능 향상
- **필드**: log_module
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

### USER_ID_IDX

- **목적**: 사용자별 로그 조회 성능 향상
- **필드**: user_id
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

## 공통코드 설정

### LOG_LEVEL 코드 그룹

로그 레벨은 ZEA_CODE 테이블에서 다음과 같이 관리됩니다:

- **CODE_GROUP**: 'LOG_LEVEL'
- **CODE_VALUE 예시**:
  - 'ERROR' - 오류
  - 'WARN' - 경고
  - 'INFO' - 정보
  - 'DEBUG' - 디버그
  - 'TRACE' - 추적 (필요시 추가)

## 필드 설명

### log_module

- **타입**: 일반 CHAR 필드 (ZE_LOG_MODULE)
- **용도**: 모듈명 자유 입력
- **참고**: 공통코드 참조 불필요 (동적 모듈명 지원)
- **예시**: 'APPROVAL', 'BUDGET', 'JOURNAL', 'COMMON' 등

## 참고사항

- log_level_code_id는 ZEA_CODE 테이블의 CODE_ID를 참조합니다
- 로그 레벨은 공통코드로 관리되어 런타임에 추가/수정 가능합니다
- log_module은 자유 입력으로 각 모듈에서 동적으로 지정합니다
- 로그 테이블은 읽기 전용(DISPLAY_ONLY)으로 설정되어 있습니다
- 로그 데이터는 90일 후 자동 아카이브 처리됩니다 (배치 작업)
- 개인정보 포함 로그는 자동 마스킹 처리됩니다
