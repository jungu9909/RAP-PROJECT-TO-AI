# ZEA_FILE 테이블 인덱스 정의

## 기본 키

### PRIMARY_KEY

- **목적**: 파일 ID의 유니크성 보장
- **필드**:
  - client
  - file_id
- **타입**: Primary Key
- **구현**: DDL에 key 키워드로 정의됨

## 성능 최적화 인덱스

### ENTITY_TYPE_ID_IDX

- **목적**: 특정 엔티티에 연결된 파일 조회 성능 향상
- **필드**:
  - entity_type
  - entity_id
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성
- **생성 방법**: SE11에서 테이블 생성 후 Indexes 탭에서 생성

### FILE_TYPE_IDX

- **목적**: 파일 타입별 조회 성능 향상
- **필드**: file_type
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

### CREATED_AT_IDX

- **목적**: 생성일시 기준 정렬 및 조회 성능 향상
- **필드**: created_at
- **타입**: Non-unique Index
- **생성 시점**: 성능 테스트 후 필요시 생성

## 참고사항

- file_type 필드는 ZE_FILE_TYPE 도메인의 Fixed Values를 사용합니다 (PDF/DOC/DOCX/XLS/XLSX/JPG/PNG)
- 파일 크기 제한은 애플리케이션 레벨에서 검증합니다 (최대 10MB)
- 바이러스 스캔 여부는 is_virus_scanned 플래그로 관리합니다
