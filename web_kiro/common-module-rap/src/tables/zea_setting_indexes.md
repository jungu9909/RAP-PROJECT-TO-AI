# ZEA_SETTING 테이블 인덱스 정의

## 기본 키

### PRIMARY_KEY

- **목적**: 설정 ID의 유니크성 보장
- **필드**:
  - client
  - setting_id
- **타입**: Primary Key
- **구현**: DDL에 key 키워드로 정의됨

## 유니크 인덱스

### SETTING_KEY_UNIQUE

- **목적**: 설정 키가 유니크하도록 보장
- **필드**:
  - setting_key
- **타입**: Unique Index
- **생성 방법**: DDL에 @AbapCatalog.uniqueKey 어노테이션으로 정의됨

## 외래키 제약조건

### SETTING_TYPE_CODE_FK

- **목적**: 설정 타입 공통코드 참조 무결성 보장
- **참조 테이블**: ZEA_CODE
- **참조 필드**: CODE_ID
- **코드 그룹**: SETTING_TYPE
- **삭제 규칙**: Restrict (참조되는 공통코드 삭제 불가)
- **구현**: DDL에 foreign key 구문으로 정의됨

### SETTING_CATEGORY_CODE_FK

- **목적**: 설정 카테고리 공통코드 참조 무결성 보장
- **참조 테이블**: ZEA_CODE
- **참조 필드**: CODE_ID
- **코드 그룹**: SETTING_CATEGORY
- **삭제 규칙**: Restrict (참조되는 공통코드 삭제 불가)
- **구현**: DDL에 foreign key 구문으로 정의됨

## 성능 최적화 인덱스

### SETTING_TYPE_CODE_IDX

- **목적**: 설정 타입별 조회 성능 향상
- **필드**: setting_type_code_id
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

### SETTING_CATEGORY_CODE_IDX

- **목적**: 카테고리별 조회 성능 향상
- **필드**: setting_category_code_id
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

## 공통코드 설정

### SETTING_TYPE 코드 그룹

설정 타입은 ZEA_CODE 테이블에서 다음과 같이 관리됩니다:

- **CODE_GROUP**: 'SETTING_TYPE'
- **CODE_VALUE 예시**:
  - 'STRING' - 문자열
  - 'NUMBER' - 숫자
  - 'BOOLEAN' - 불린 (true/false)
  - 'JSON' - JSON 객체

### SETTING_CATEGORY 코드 그룹

설정 카테고리는 ZEA_CODE 테이블에서 다음과 같이 관리됩니다:

- **CODE_GROUP**: 'SETTING_CATEGORY'
- **CODE_VALUE 예시**:
  - 'SYSTEM' - 시스템 설정
  - 'DATABASE' - 데이터베이스 설정
  - 'UI' - UI 설정
  - 'SECURITY' - 보안 설정
  - 'INTEGRATION' - 통합 설정
  - 기타 필요한 카테고리 추가 가능

## 참고사항

- setting_type_code_id는 ZEA_CODE 테이블의 CODE_ID를 참조합니다 (필수)
- setting_category_code_id는 ZEA_CODE 테이블의 CODE_ID를 참조합니다 (선택)
- 설정 타입과 카테고리는 공통코드로 관리되어 런타임에 추가/수정 가능합니다
- 설정 값 검증은 setting_type에 따라 애플리케이션 레벨에서 수행됩니다
