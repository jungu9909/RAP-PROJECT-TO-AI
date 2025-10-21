# ZEA_FILE 테이블 인덱스 정의

## 기본 키

### PRIMARY_KEY

- **목적**: 파일 ID의 유니크성 보장
- **필드**:
  - client
  - file_id
- **타입**: Primary Key
- **구현**: DDL에 key 키워드로 정의됨

## 외래키 제약조건

### FILE_TYPE_CODE_FK

- **목적**: 파일 타입 공통코드 참조 무결성 보장
- **참조 테이블**: ZEA_CODE
- **참조 필드**: CODE_ID
- **코드 그룹**: FILE_TYPE
- **삭제 규칙**: Restrict (참조되는 공통코드 삭제 불가)
- **구현**: DDL에 foreign key 구문으로 정의됨

## 성능 최적화 인덱스

### ENTITY_TYPE_ID_IDX

- **목적**: 특정 엔티티에 연결된 파일 조회 성능 향상
- **필드**:
  - entity_type
  - entity_id
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성
- **생성 방법**: SE11에서 테이블 생성 후 Indexes 탭에서 생성

### FILE_TYPE_CODE_IDX

- **목적**: 파일 타입별 조회 성능 향상
- **필드**: file_type_code_id
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

### CREATED_AT_IDX

- **목적**: 생성일시 기준 정렬 및 조회 성능 향상
- **필드**: created_at
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

## 공통코드 설정

### FILE_TYPE 코드 그룹

파일 타입은 ZEA_CODE 테이블에서 다음과 같이 관리됩니다:

- **CODE_GROUP**: 'FILE_TYPE'
- **CODE_VALUE 예시**:
  - 'PDF' - PDF 문서
  - 'DOC' - Word 문서
  - 'DOCX' - Word 문서 (DOCX)
  - 'XLS' - Excel 문서
  - 'XLSX' - Excel 문서 (XLSX)
  - 'JPG' - JPEG 이미지
  - 'PNG' - PNG 이미지
  - 기타 필요한 파일 타입 추가 가능

## 참고사항

- file_type_code_id는 ZEA_CODE 테이블의 CODE_ID를 참조합니다
- 파일 타입은 공통코드로 관리되어 런타임에 추가/수정 가능합니다
- mime_type은 표준 MIME 타입 문자열을 자유 입력으로 저장합니다 (예: 'application/pdf', 'image/jpeg')
- 파일 크기 제한은 애플리케이션 레벨에서 검증합니다 (최대 10MB)
- 바이러스 스캔 여부는 is_virus_scanned 플래그로 관리합니다
