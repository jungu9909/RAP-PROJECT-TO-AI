# ZEA_SETTING 테이블 인덱스 정의

## 유니크 인덱스

### SETTING_KEY_UNIQUE

- **목적**: 설정 키가 유니크하도록 보장
- **필드**:
  - setting_key
- **타입**: Unique Index
- **생성 방법**: DDL에 @AbapCatalog.uniqueKey 어노테이션으로 정의됨

## 도메인 Fixed Values

### ZE_SETTING_TYPE (설정 타입)

- **STRING**: 문자열
- **NUMBER**: 숫자
- **BOOLEAN**: 불린
- **JSON**: JSON

## 필드 설명

### setting_category

- **타입**: 일반 CHAR 필드 (ZE_SETTING_CATE)
- **용도**: 설정 카테고리 자유 입력
- **참고**: 공통코드 참조 불필요 (자유 텍스트 입력)

## 성능 최적화 인덱스

### SETTING_CATEGORY_IDX

- **목적**: 카테고리별 조회 성능 향상
- **필드**: setting_category
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성
