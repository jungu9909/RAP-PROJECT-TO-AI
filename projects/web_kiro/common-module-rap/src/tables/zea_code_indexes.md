# ZEA_CODE 테이블 인덱스 정의

## 유니크 인덱스

### CODE_GROUP_VALUE_UNIQUE

- **목적**: 코드 그룹과 코드 값의 조합이 유니크하도록 보장
- **필드**:
  - code_group
  - code_value
- **타입**: Unique Index
- **생성 방법**: SE11에서 테이블 생성 후 Indexes 탭에서 생성

## 외래키 제약조건

### PARENT_CODE_FK

- **목적**: 상위 코드 참조 무결성 보장
- **참조 테이블**: ZEA_CODE
- **참조 필드**: CODE_ID
- **삭제 규칙**: Restrict (하위 코드가 있으면 삭제 불가)
- **구현**: DDL에 foreign key 구문으로 정의됨

## 성능 최적화 인덱스

### CODE_GROUP_IDX

- **목적**: 코드 그룹별 조회 성능 향상
- **필드**: code_group
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성
