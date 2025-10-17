# 구현 계획

- [x] 1. 프로젝트 구조 및 기본 설정 구성

  - 프로젝트 디렉토리 구조 생성 (src/, tests/, fixtures/)
  - pyproject.toml 및 requirements.txt 작성
  - .env.example 파일 생성
  - 기본 로깅 설정 구현
  - _요구사항: 4.2, 8.1, 8.5_

- [x] 2. 구성 관리 시스템 구현

  - config.py에 ServerConfig 모델 정의 (pydantic 사용)
  - 환경 변수 로딩 기능 구현 (.env 파일 지원)
  - 구성 검증 로직 추가

  - _요구사항: 8.1, 8.2, 8.4_

- [x] 3. GitHub 클라이언트 구현

  - GitHubClient 클래스 작성 (httpx 기반 비동기 클라이언트)
  - fetch_repository_tree 메서드 구현 (저장소 파일 트리 가져오기)
  - fetch_file_content 메서드 구현 (단일 파일 내용 가져오기)
  - fetch_multiple_files 메서드 구현 (여러 파일 동시 가져오기)
  - GitHub 토큰 인증 처리
  - API 속도 제한 처리 및 재시도 로직
  - _요구사항: 7.1, 7.2, 7.4, 7.5_

- [x] 4. 파일 콘텐츠 페처 구현

  - FileContentFetcher 클래스 작성
  - fetch_rap_files 메서드 구현 (RAP 관련 파일 필터링)
  - filter_by_extension 메서드 구현 (.cds, .abap, .md 파일 필터링)
  - 대용량 저장소 효율적 처리
  - _요구사항: 7.3_

- [x] 5. 캐시 관리자 구현

  - CacheManager 클래스 작성
  - get_cached_content 및 set_cached_content 메서드 구현
  - generate_cache_key 메서드 구현 (URL + 파일 경로 기반)
  - TTL 기반 캐시 만료 처리
  - 파일 시스템 기반 캐시 저장
  - _요구사항: 7.3_

- [x] 6. CDS 뷰 분석기 구현

  - CDSViewAnalyzer 클래스 작성
  - analyze 메서드 구현 (CDS 뷰 파일 전체 분석)
  - extract_annotations 메서드 구현 (@UI, @ObjectModel 등 추출)
  - extract_associations 메서드 구현 (연관관계 추출)
  - 엔티티 이름 및 필드 추출
  - 뷰 타입 감지 (basic, composite, consumption)
  - _요구사항: 1.2, 1.3, 2.2_

- [x] 7. 동작 정의 분석기 구현

  - BehaviorDefinitionAnalyzer 클래스 작성
  - analyze 메서드 구현 (동작 정의 파일 분석)
  - 동작 타입 감지 (managed, unmanaged)
  - 액션, 검증, 결정 추출
  - 기능 목록 추출 (draft, etag 등)
  - _요구사항: 1.2, 1.3, 2.2_

- [x] 8. UI 어노테이션 분석기 구현

  - UIAnnotationAnalyzer 클래스 작성
  - analyze 메서드 구현 (UI 어노테이션 분석)
  - UI.lineItem, UI.fieldGroup, UI.facet 추출
  - UI.headerInfo 추출
  - 어노테이션 패턴 분류
  - _요구사항: 3.2, 3.3_

- [x] 9. 명명 규칙 감지기 구현

  - NamingConventionDetector 클래스 작성
  - detect_patterns 메서드 구현
  - 엔티티 접두사 패턴 감지
  - 뷰 명명 규칙 감지
  - 필드 명명 규칙 감지
  - 일관성 점수 계산
  - _요구사항: 2.3, 6.2_

- [x] 10. 오류 처리 시스템 구현

  - 커스텀 예외 클래스 정의 (GitHubAccessError, RateLimitError 등)
  - 오류 처리 로직 통합 (분석기 및 GitHub 클라이언트에 내장)
  - 사용자 친화적 오류 메시지 생성
  - _요구사항: 1.5, 5.5, 8.4_

- [x] 11. 패턴 보고서 생성기 구현

  - [x] 11.1 PatternReportGenerator 클래스 작성

    - src/reports/pattern_report.py 파일 생성
    - 기본 클래스 구조 및 초기화 메서드 작성
    - _요구사항: 1.4, 2.4_

  - [x] 11.2 마크다운 보고서 생성 메서드 구현

    - generate_report 메서드 구현 (분석 결과를 마크다운으로 변환)
    - format_pattern_section 메서드 구현 (패턴별 섹션 포맷팅)
    - add_code_examples 메서드 구현 (코드 예제 추가)
    - _요구사항: 1.4, 2.4_

- [x] 12. 표준 가이드 컴파일러 구현

  - [x] 12.1 StandardsGuideCompiler 클래스 작성

    - src/reports/standards_guide.py 파일 생성
    - 기본 클래스 구조 및 초기화 메서드 작성
    - _요구사항: 6.1, 6.2, 6.3, 6.4, 6.5_

  - [x] 12.2 종합 가이드 생성 메서드 구현

    - compile_guide 메서드 구현 (공식/커스텀/Fiori 패턴 통합)
    - create_naming_conventions_section 메서드 구현
    - create_pattern_catalog 메서드 구현
    - highlight_best_practices 메서드 구현
    - 안티패턴 강조 기능 추가
    - _요구사항: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 13. MCP 도구: analyze_official_guide 구현

  - [x] 13.1 도구 정의 및 매개변수 검증

    - src/tools/analyze_official.py 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (repository_url, branch)
    - _요구사항: 1.1, 5.1, 5.2_

  - [x] 13.2 저장소 분석 로직 구현

    - GitHub에서 저장소 가져오기 (GitHubClient 사용)
    - RAP 파일 필터링 (FileContentFetcher 사용)
    - CDS, Behavior, UI 분석기를 사용하여 패턴 추출
    - 패턴 분류 및 요약 생성
    - 구조화된 JSON 응답 반환
    - _요구사항: 1.2, 1.3, 1.4, 5.3_

- [x] 14. MCP 도구: analyze_custom_project 구현

  - [x] 14.1 도구 정의 및 매개변수 검증

    - src/tools/analyze_custom.py 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (repository_url, branch, compare_with_official)
    - _요구사항: 2.1, 5.1, 5.2_

  - [x] 14.2 커스텀 프로젝트 분석 로직 구현

    - 커스텀 프로젝트 파일 가져오기 및 분석
    - NamingConventionDetector를 사용하여 명명 규칙 감지
    - 공식 패턴과 비교 (compare_with_official=True인 경우)
    - 차이점 및 개선 사항 생성
    - 구조화된 JSON 응답 반환
    - _요구사항: 2.2, 2.3, 2.4, 2.5, 5.3_

- [x] 15. MCP 도구: analyze_fiori_patterns 구현

  - [x] 15.1 도구 정의 및 매개변수 검증

    - src/tools/analyze_fiori.py 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (repository_url, feature_docs)
    - _요구사항: 3.1, 5.1, 5.2_

  - [x] 15.2 Fiori 패턴 분석 로직 구현

    - Fiori 쇼케이스 저장소에서 마크다운 문서 가져오기
    - UIAnnotationAnalyzer를 사용하여 UI 어노테이션 패턴 추출
    - 기능 유형별 분류 (list report, object page 등)
    - 참조 가이드 생성
    - 구조화된 JSON 응답 반환
    - _요구사항: 3.2, 3.3, 3.4, 3.5, 5.3_

- [x] 16. MCP 도구: generate_standards_guide 구현

  - [x] 16.1 도구 정의 및 매개변수 검증

    - src/tools/generate_guide.py 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (include_official, include_custom, include_fiori, output_format)
    - _요구사항: 5.1, 5.2, 6.1_

  - [x] 16.2 표준 가이드 생성 로직 구현

    - 이전 분석 결과 수집 (세션 또는 캐시에서)
    - StandardsGuideCompiler를 사용하여 종합 가이드 생성
    - 마크다운 또는 JSON 형식으로 출력
    - _요구사항: 5.3, 5.4, 6.2, 6.3, 6.4, 6.5_

- [x] 17. MCP 서버 진입점 구현

  - [x] 17.1 서버 파일 생성 및 기본 설정

    - src/server.py 파일 생성
    - FastMCP 앱 초기화
    - 로깅 설정 (logging_config 사용)
    - 구성 로드 (config 사용)
    - _요구사항: 4.1, 4.3, 8.1_

  - [x] 17.2 MCP 도구 등록 및 서버 시작

    - 모든 MCP 도구 임포트 및 등록
    - 서버 시작 로직 구현
    - 오류 처리 및 정상 종료 처리
    - _요구사항: 4.3, 4.4_

- [ ]\* 19. 테스트 작성
- [ ]\* 19.1 단위 테스트 작성

  - 각 분석기 테스트 (CDS, Behavior, UI, Naming)
  - GitHub 클라이언트 테스트 (모의 응답 사용)
  - 캐시 관리자 테스트
  - 보고서 생성기 테스트
  - _요구사항: 모든 요구사항_

- [ ]\* 19.2 통합 테스트 작성

  - MCP 도구 엔드투엔드 테스트
  - 실제 GitHub 저장소 분석 테스트
  - 오류 처리 시나리오 테스트
  - _요구사항: 모든 요구사항_

- [ ]\* 19.3 테스트 픽스처 생성

  - 샘플 CDS 뷰 파일
  - 샘플 동작 정의 파일
  - 샘플 UI 어노테이션 파일
  - 모의 GitHub API 응답
  - _요구사항: 모든 요구사항_

- [ ] 18. 통합 및 최종 검증

  - [ ] 18.1 MCP 서버 구성 및 로컬 테스트

    - Kiro에서 MCP 서버 구성 (.kiro/settings/mcp.json)
    - 서버 시작 및 연결 확인
    - 각 MCP 도구 수동 테스트
    - _요구사항: 4.1, 4.2, 4.3, 4.4_

  - [ ] 18.2 실제 저장소 분석 테스트

    - 공식 SAP RAP 저장소로 analyze_official_guide 테스트
    - 커스텀 프로젝트로 analyze_custom_project 테스트
    - Fiori 쇼케이스로 analyze_fiori_patterns 테스트
    - generate_standards_guide로 종합 가이드 생성 테스트
    - _요구사항: 1.1, 2.1, 3.1, 6.1_

  - [ ] 18.3 성능 및 품질 검증
    - 캐싱 동작 확인 (중복 요청 시 캐시 사용)
    - 대용량 저장소 처리 성능 확인
    - 생성된 보고서 및 가이드 품질 검토
    - 오류 처리 시나리오 테스트
    - _요구사항: 7.3, 8.3_
