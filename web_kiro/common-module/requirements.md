# Common 모듈 요구사항 문서

## Introduction

Common 모듈은 예산관리시스템의 기반 모듈로, 시스템 전반에서 사용되는 공통 기능을 제공합니다.
공통코드 관리, 시스템 설정 관리, ValueHelp 팝업, 첨부파일 관리, 통합 로그 관리 등의 핵심 기능을 포함하며,
모든 모듈이 일관된 방식으로 공통 기능을 활용할 수 있도록 표준화된 인터페이스를 제공합니다.

## Requirements

### Requirement 1: 공통코드 관리

**User Story:** As a 시스템 관리자, I want 공통코드를 중앙에서 관리할 수 있어야, so that 시스템 전반에서 일관된 코드값을 사용할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 공통코드 관리 화면에 접근하면 THEN 시스템은 코드 그룹별로 정렬된 공통코드 목록을 표시해야 한다
2. WHEN 사용자가 새로운 공통코드를 생성하면 THEN 시스템은 코드 그룹과 코드 값의 중복을 검증해야 한다
3. WHEN 사용자가 공통코드를 수정하면 THEN 시스템은 변경 이력을 자동으로 기록해야 한다
4. WHEN 시스템 코드(is_system=true)를 삭제하려 하면 THEN 시스템은 삭제를 거부하고 적절한 메시지를 표시해야 한다
5. WHEN 하위 코드가 존재하는 상위 코드를 삭제하려 하면 THEN 시스템은 삭제를 거부해야 한다
6. WHEN 공통코드를 조회하면 THEN 시스템은 정렬 순서(sort_order)에 따라 정렬된 결과를 반환해야 한다
7. WHEN 사용자가 코드 그룹으로 필터링하면 THEN 시스템은 해당 그룹의 코드만 표시해야 한다
8. WHEN 사용자가 활성/비활성 필터를 적용하면 THEN 시스템은 is_active 값에 따라 필터링해야 한다
9. WHEN 사용자가 Excel 템플릿을 다운로드하면 THEN 시스템은 공통코드 구조에 맞는 템플릿을 제공해야 한다
10. WHEN 사용자가 Excel 파일을 업로드하면 THEN 시스템은 배치 처리로 대량 데이터를 저장해야 한다
11. WHEN 공통코드 데이터에 XSS 공격 가능성이 있는 문자열이 입력되면 THEN 시스템은 자동으로 정화(sanitize)해야 한다

### Requirement 2: 시스템 설정 관리

**User Story:** As a 시스템 관리자, I want 시스템 전역 설정값을 동적으로 관리할 수 있어야, so that 애플리케이션 재시작 없이 설정을 변경할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 시스템 설정 관리 화면에 접근하면 THEN 시스템은 카테고리별로 그룹화된 설정 목록을 표시해야 한다
2. WHEN 사용자가 새로운 설정을 생성하면 THEN 시스템은 설정 키(setting_key)의 중복을 검증해야 한다
3. WHEN 사용자가 설정 값을 수정하면 THEN 시스템은 설정 타입(string, number, boolean, json)에 따라 값을 검증해야 한다
4. WHEN 설정 타입이 number인 경우 THEN 시스템은 숫자 형식을 검증해야 한다
5. WHEN 설정 타입이 boolean인 경우 THEN 시스템은 true/false 값만 허용해야 한다
6. WHEN 설정 타입이 json인 경우 THEN 시스템은 유효한 JSON 형식을 검증해야 한다
7. WHEN 편집 불가능한 설정(is_editable=false)을 수정하려 하면 THEN 시스템은 수정을 거부해야 한다
8. WHEN 보호된 시스템 설정(SYSTEM_INITIALIZED, DEFAULT_LANGUAGE 등)을 삭제하려 하면 THEN 시스템은 삭제를 거부해야 한다
9. WHEN 설정 값이 변경되면 THEN 시스템은 변경 이력을 자동으로 기록해야 한다
10. WHEN 공개 설정(is_public=true)을 조회하면 THEN 시스템은 인증되지 않은 사용자도 조회할 수 있어야 한다
11. WHEN 비공개 설정(is_public=false)을 조회하면 THEN 시스템은 관리자 권한을 검증해야 한다

### Requirement 3: ValueHelp 팝업 시스템

**User Story:** As a 사용자, I want 표준화된 검색/선택 팝업을 사용할 수 있어야, so that 일관된 UX로 데이터를 선택할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 ValueHelp 버튼을 클릭하면 THEN 시스템은 설정된 엔티티 타입에 맞는 팝업을 표시해야 한다
2. WHEN 사용자가 검색어를 입력하면 THEN 시스템은 debounce(300ms)를 적용하여 API를 호출해야 한다
3. WHEN 검색 결과가 표시되면 THEN 시스템은 설정된 컬럼 구조에 따라 데이터를 표시해야 한다
4. WHEN 사용자가 단일 선택 모드에서 항목을 선택하면 THEN 시스템은 선택된 항목을 반환하고 팝업을 닫아야 한다
5. WHEN 사용자가 다중 선택 모드에서 항목을 선택하면 THEN 시스템은 체크박스로 여러 항목을 선택할 수 있어야 한다
6. WHEN 검색 결과가 페이지 크기를 초과하면 THEN 시스템은 페이지네이션을 제공해야 한다
7. WHEN 사용자가 필터를 적용하면 THEN 시스템은 필터 조건에 맞는 결과만 표시해야 한다
8. WHEN 사용자가 정렬 컬럼을 클릭하면 THEN 시스템은 해당 컬럼 기준으로 정렬해야 한다
9. WHEN ValueHelp API 응답 시간이 2초를 초과하면 THEN 시스템은 로딩 인디케이터를 표시해야 한다
10. WHEN 사용자 권한에 따라 데이터 접근이 제한되면 THEN 시스템은 권한 범위 내의 데이터만 표시해야 한다

### Requirement 4: 첨부파일 관리

**User Story:** As a 사용자, I want 파일을 안전하게 업로드하고 관리할 수 있어야, so that 문서와 증빙 자료를 시스템에 저장할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 파일을 업로드하면 THEN 시스템은 파일 크기(최대 10MB)를 검증해야 한다
2. WHEN 사용자가 파일을 업로드하면 THEN 시스템은 허용된 파일 형식(PDF, DOC, DOCX, XLS, XLSX, JPG, PNG)만 허용해야 한다
3. WHEN 파일이 업로드되면 THEN 시스템은 Supabase Storage에 저장하고 메타데이터를 DB에 기록해야 한다
4. WHEN 파일이 업로드되면 THEN 시스템은 바이러스 스캔을 수행해야 한다
5. WHEN 사용자가 파일을 다운로드하면 THEN 시스템은 접근 권한을 검증해야 한다
6. WHEN 사용자가 파일을 삭제하면 THEN 시스템은 Storage와 DB에서 모두 삭제해야 한다
7. WHEN 파일이 특정 엔티티(예: 결재 문서)에 연결되면 THEN 시스템은 연결 정보를 기록해야 한다
8. WHEN 파일 버전 관리가 활성화되면 THEN 시스템은 동일 파일의 여러 버전을 관리해야 한다
9. WHEN 파일 업로드가 실패하면 THEN 시스템은 명확한 오류 메시지를 표시해야 한다
10. WHEN 드래그앤드롭으로 파일을 업로드하면 THEN 시스템은 여러 파일을 동시에 처리해야 한다

### Requirement 5: 통합 로그 관리

**User Story:** As a 시스템 관리자, I want 시스템 전체 로그를 통합 관리할 수 있어야, so that 문제 발생 시 추적하고 분석할 수 있습니다.

#### Acceptance Criteria

1. WHEN 시스템 오류가 발생하면 THEN 시스템은 자동으로 오류 로그를 기록해야 한다
2. WHEN 사용자 활동이 발생하면 THEN 시스템은 활동 로그를 기록해야 한다
3. WHEN 보안 이벤트가 발생하면 THEN 시스템은 보안 로그를 기록해야 한다
4. WHEN 로그를 조회하면 THEN 시스템은 로그 레벨(ERROR, WARN, INFO, DEBUG)별로 필터링할 수 있어야 한다
5. WHEN 로그를 조회하면 THEN 시스템은 날짜 범위로 필터링할 수 있어야 한다
6. WHEN 로그를 조회하면 THEN 시스템은 사용자별로 필터링할 수 있어야 한다
7. WHEN 로그를 조회하면 THEN 시스템은 모듈별로 필터링할 수 있어야 한다
8. WHEN 로그가 90일 이상 경과하면 THEN 시스템은 자동으로 아카이브해야 한다
9. WHEN 개인정보가 포함된 로그를 조회하면 THEN 시스템은 자동으로 마스킹 처리해야 한다
10. WHEN 관리자가 로그를 조회하면 THEN 시스템은 읽기 전용으로 제공해야 한다 (수정/삭제 불가)

### Requirement 6: 회계연도 관리

**User Story:** As a 예산 담당자, I want 회계연도를 관리할 수 있어야, so that 연도별 예산 데이터를 구분할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 회계연도를 생성하면 THEN 시스템은 연도 중복을 검증해야 한다
2. WHEN 회계연도를 생성하면 THEN 시스템은 시작일과 종료일을 입력받아야 한다
3. WHEN 회계연도의 종료일이 시작일보다 이전이면 THEN 시스템은 생성을 거부해야 한다
4. WHEN 현재 회계연도를 설정하면 THEN 시스템은 기존 현재 연도를 자동으로 해제해야 한다
5. WHEN 회계연도가 종료되면 THEN 시스템은 자동으로 상태를 CLOSED로 변경해야 한다
6. WHEN 사용자가 회계연도 목록을 조회하면 THEN 시스템은 최신 연도부터 정렬하여 표시해야 한다

### Requirement 7: 배치 작업 처리

**User Story:** As a 개발자, I want 범용 배치 API를 사용할 수 있어야, so that 대량 데이터를 효율적으로 처리할 수 있습니다.

#### Acceptance Criteria

1. WHEN 배치 작업을 요청하면 THEN 시스템은 CRUDQ 아키텍처에 따라 작업을 처리해야 한다
2. WHEN 배치 작업에 여러 작업(create, update, delete)이 포함되면 THEN 시스템은 트랜잭션으로 처리해야 한다
3. WHEN 배치 작업 중 하나라도 실패하면 THEN 시스템은 전체 작업을 롤백해야 한다 (atomic=true인 경우)
4. WHEN 배치 작업이 완료되면 THEN 시스템은 각 작업의 성공/실패 결과를 반환해야 한다
5. WHEN 배치 작업 처리 시간이 30초를 초과하면 THEN 시스템은 타임아웃 오류를 반환해야 한다
6. WHEN 배치 작업에 1000건 이상의 데이터가 포함되면 THEN 시스템은 청크 단위로 분할 처리해야 한다
7. WHEN dryRun 옵션이 활성화되면 THEN 시스템은 실제 저장 없이 검증만 수행해야 한다

### Requirement 8: 공통 템플릿 시스템

**User Story:** As a 개발자, I want 공통 템플릿 컴포넌트를 사용할 수 있어야, so that 일관된 UI/UX를 빠르게 구현할 수 있습니다.

#### Acceptance Criteria

1. WHEN BasePage 템플릿을 사용하면 THEN 시스템은 표준 페이지 레이아웃을 제공해야 한다
2. WHEN BaseTable 템플릿을 사용하면 THEN 시스템은 CRUD 작업을 지원하는 테이블을 제공해야 한다
3. WHEN BasePageWithTree 템플릿을 사용하면 THEN 시스템은 계층형 데이터를 표시하는 트리 테이블을 제공해야 한다
4. WHEN 템플릿에 필터링 기능을 활성화하면 THEN 시스템은 TableFilterBar를 자동으로 표시해야 한다
5. WHEN 템플릿에 Excel 업로드 기능을 활성화하면 THEN 시스템은 업로드 버튼과 처리 로직을 제공해야 한다
6. WHEN 템플릿에 무한 스크롤을 활성화하면 THEN 시스템은 자동으로 다음 페이지를 로드해야 한다
7. WHEN 템플릿에 삭제 불가능한 행을 설정하면 THEN 시스템은 해당 행의 삭제를 차단해야 한다
8. WHEN 템플릿에 콤보박스 옵션을 제공하면 THEN 시스템은 자동으로 드롭다운을 표시해야 한다

### Requirement 9: 데이터 검증 및 보안

**User Story:** As a 보안 담당자, I want 모든 입력 데이터가 검증되어야, so that 시스템 보안을 유지할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 데이터를 입력하면 THEN 시스템은 Zod 스키마로 타입을 검증해야 한다
2. WHEN 문자열 데이터가 입력되면 THEN 시스템은 XSS 공격 패턴을 제거해야 한다
3. WHEN HTML 태그가 포함된 데이터가 입력되면 THEN 시스템은 태그를 제거하거나 이스케이프 처리해야 한다
4. WHEN SQL Injection 패턴이 감지되면 THEN 시스템은 입력을 거부해야 한다
5. WHEN 파라미터화된 쿼리를 사용하면 THEN 시스템은 SQL Injection을 방지해야 한다
6. WHEN API 요청이 들어오면 THEN 시스템은 인증 토큰을 검증해야 한다
7. WHEN 권한이 필요한 작업을 수행하면 THEN 시스템은 사용자 권한을 검증해야 한다
8. WHEN 민감한 데이터를 로그에 기록하면 THEN 시스템은 자동으로 마스킹 처리해야 한다

### Requirement 10: 성능 최적화

**User Story:** As a 사용자, I want 시스템이 빠르게 응답해야, so that 업무 효율성을 높일 수 있습니다.

#### Acceptance Criteria

1. WHEN API를 호출하면 THEN 시스템은 평균 200ms 이내에 응답해야 한다
2. WHEN 대량 데이터를 조회하면 THEN 시스템은 페이지네이션을 적용해야 한다
3. WHEN 자주 조회되는 데이터는 THEN 시스템은 캐싱을 적용해야 한다 (TTL 5분)
4. WHEN 검색 기능을 사용하면 THEN 시스템은 debounce를 적용하여 불필요한 API 호출을 방지해야 한다
5. WHEN 무한 스크롤을 사용하면 THEN 시스템은 뷰포트에 진입할 때만 데이터를 로드해야 한다
6. WHEN 이미지를 표시하면 THEN 시스템은 lazy loading을 적용해야 한다
7. WHEN 대용량 Excel 파일을 처리하면 THEN 시스템은 스트리밍 방식으로 처리해야 한다
8. WHEN 동시에 여러 API를 호출하면 THEN 시스템은 병렬 처리를 적용해야 한다

## 비기능 요구사항

### 성능

- API 응답시간: 평균 200ms 이내, 95 percentile 500ms 이내
- 페이지 로딩: 2초 이내
- Excel 처리: 1만행/분 이상

### 가용성

- 시스템 가동률: 99.9% 이상
- 장애 복구시간: 4시간 이내

### 확장성

- 최대 100,000개 공통코드 지원
- 최대 10,000개 시스템 설정 지원
- 동시 접속 500명 지원

### 보안

- HTTPS 통신 강제
- SQL Injection 방지
- XSS 공격 방지
- 파일 업로드 보안 검증
- 민감 데이터 마스킹

### 감사

- 모든 변경 이력 기록
- 로그 90일 보관 (이후 아카이빙)
- 읽기 전용 로그 (수정/삭제 불가)
