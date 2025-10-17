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

-

- [x] 18. 요구사항 파서 구현

  - [x] 18.1 RequirementsParser 클래스 작성

    - src/generators/requirements_parser.py 파일 생성
    - parse 메서드 구현 (자연어 요구사항을 구조화된 데이터로 변환)
    - extract_entities 메서드 구현 (엔티티 추출)
    - extract_attributes 메서드 구현 (속성 추출)
    - infer_data_types 메서드 구현 (ABAP 데이터 타입 추론)
    - _요구사항: 9.1, 9.7_

- [ ] 19. 테이블 설계 생성기 구현

  - [x] 19.1 TableDesigner 클래스 작성

    - src/generators/table_designer.py 파일 생성
    - design_tables 메서드 구현 (엔티티를 테이블 설계로 변환)
    - generate_table_name 메서드 구현 (SAP 명명 규칙 적용)
    - add_standard_fields 메서드 구현 (client, created_by 등 추가)
    - generate_ddl_code 메서드 구현 (DDL 코드 생성)
    - _요구사항: 9.2, 9.3, 9.4, 9.5, 9.6_

- [x] 20. 코드 생성 템플릿 시스템 구현

  - [x] 20.1 TemplateManager 클래스 작성

    - src/generators/template_manager.py 파일 생성
    - get_template 메서드 구현
    - render_template 메서드 구현 (Jinja2 스타일)
    - \_load_templates 메서드 구현
    - _요구사항: 10.8, 11.8, 12.6, 13.6_

  - [x] 20.2 템플릿 파일 생성

    - templates/interface_view.cds.j2 작성
    - templates/consumption_view.cds.j2 작성
    - templates/behavior_definition.bdef.j2 작성
    - templates/behavior_implementation.abap.j2 작성
    - templates/service_definition.srvd.j2 작성
    - templates/service_binding.srvb.j2 작성
    - _요구사항: 10.8, 11.8, 12.6, 13.6_

- [x] 21. CDS 뷰 생성기 구현

  - [x] 21.1 CDSViewGenerator 클래스 작성

    - src/generators/cds_generator.py 파일 생성
    - generate*interface_view 메서드 구현 (ZI*\* 뷰 생성)
    - generate*consumption_view 메서드 구현 (ZC*\* 뷰 + UI 어노테이션)
    - add_associations 메서드 구현
    - add_value_help 메서드 구현
    - _요구사항: 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 10.7, 10.8_

- [x] 22. Behavior 생성기 구현

  - [x] 22.1 BehaviorGenerator 클래스 작성

    - src/generators/behavior_generator.py 파일 생성
    - generate_behavior_definition 메서드 구현
    - generate_behavior_implementation 메서드 구현
    - _요구사항: 11.1, 11.2, 11.8, 11.9, 11.10, 11-1.1_

  - [x] 22.2 Behavior 메서드 구현 생성
    - generate_validation_method 메서드 구현
    - generate_determination_method 메서드 구현
    - generate_action_method 메서드 구현
    - generate_early_numbering 메서드 구현
    - _요구사항: 11-1.2, 11-1.3, 11-1.4, 11-1.5, 11-1.6, 11-1.7, 11-1.8, 11-1.9, 11-1.10_

- [x] 23. Service 생성기 구현

  - [x] 23.1 ServiceGenerator 클래스 작성
    - src/generators/service_generator.py 파일 생성
    - generate_service_definition 메서드 구현
    - generate_service_binding 메서드 구현
    - _요구사항: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6, 13.1, 13.2, 13.3, 13.4, 13.5, 13.6_

- [x] 24. 코드 검증기 구현

  - [x] 24.1 CodeValidator 클래스 작성
    - src/generators/code_validator.py 파일 생성
    - validate_code 메서드 구현
    - check_naming_conventions 메서드 구현
    - check_required_annotations 메서드 구현
    - check_best_practices 메서드 구현
    - calculate_quality_score 메서드 구현
    - _요구사항: 15.1, 15.2, 15.3, 15.4, 15.5, 15.6_

- [x] 25. MCP 도구: generate_table_design 구현

  - [x] 25.1 도구 정의 및 매개변수 검증

    - src/tools/generate_table.py 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (requirements, naming_prefix, include_audit_fields)
    - _요구사항: 9.1, 9.7_

  - [x] 25.2 테이블 설계 생성 로직 구현
    - RequirementsParser로 요구사항 파싱
    - TableDesigner로 테이블 설계 생성
    - DDL 코드 생성
    - 구조화된 JSON 응답 반환
    - _요구사항: 9.2, 9.3, 9.4, 9.5, 9.6_

- [x] 26. MCP 도구: generate_cds_views 구현

  - [x] 26.1 도구 정의 및 매개변수 검증

    - src/tools/generate_cds.py 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (table_design, view_type, include_ui_annotations, include_value_help)
    - _요구사항: 10.1_

  - [x] 26.2 CDS 뷰 생성 로직 구현
    - CDSViewGenerator로 Interface/Consumption 뷰 생성
    - UI 어노테이션 추가
    - Association 및 Value Help 추가
    - 구조화된 JSON 응답 반환
    - _요구사항: 10.2, 10.3, 10.4, 10.5, 10.6, 10.7, 10.8_

- [x] 27. MCP 도구: generate_behavior_definition 구현

  - [x] 27.1 도구 정의 및 매개변수 검증

    - src/tools/generate_behavior.py 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (cds_view, scenario, include_validations, include_determinations, include_actions)
    - _요구사항: 11.1_

  - [x] 27.2 Behavior Definition 생성 로직 구현

    - BehaviorGenerator로 Behavior Definition 생성
    - Validation, Determination, Action 정의 추가
    - Mapping, ETag 구문 추가
    - 구조화된 JSON 응답 반환
    - _요구사항: 11.2, 11.3, 11.4, 11.5, 11.6, 11.7, 11.8, 11.9, 11.10_

- [x] 28. MCP 도구: generate_behavior_implementation 구현

  - [x] 28.1 도구 정의 및 매개변수 검증

    - src/tools/generate_behavior.py에 추가 또는 별도 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (behavior_definition, include_method_implementations)
    - _요구사항: 11-1.1_

  - [x] 28.2 Behavior Implementation 생성 로직 구현

    - BehaviorGenerator로 Implementation 클래스 생성

    - Validation, Determination, Action 메서드 구현 생성
    - Early Numbering, Lock 메서드 구현
    - 주석 및 TODO 가이드 추가
    - 구조화된 JSON 응답 반환
    - _요구사항: 11-1.2, 11-1.3, 11-1.4, 11-1.5, 11-1.6, 11-1.7, 11-1.8, 11-1.9, 11-1.10_

- [x] 29. MCP 도구: generate_service_definition 구현

  - [x] 29.1 도구 정의 및 매개변수 검증

    - src/tools/generate_service.py 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (cds_views, service_name, expose_associations)
    - _요구사항: 12.1_

  - [x] 29.2 Service Definition 생성 로직 구현

    - ServiceGenerator로 Service Definition 생성
    - 엔티티 노출 및 alias 설정
    - Association 처리
    - 구조화된 JSON 응답 반환
    - _요구사항: 12.2, 12.3, 12.4, 12.5, 12.6_

- [x] 30. MCP 도구: generate_service_binding 구현

  - [x] 30.1 도구 정의 및 매개변수 검증

    - src/tools/generate_service.py에 추가 또는 별도 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (service_definition, binding_type, app_type)

    - _요구사항: 13.1_

  - [ ] 30.2 Service Binding 생성 로직 구현
    - ServiceGenerator로 Service Binding 생성
    - 바인딩 타입 결정 (OData V2/V4)
    - Fiori Elements 앱 타입 설정
    - 구조화된 JSON 응답 반환
    - _요구사항: 13.2, 13.3, 13.4, 13.5, 13.6_

- [x] 31. MCP 도구: generate_full_rap_program 구현

  - [x] 31.1 도구 정의 및 매개변수 검증

    - src/tools/generate_full_program.py 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (requirements, naming_prefix, scenario, binding_type, include_validations, include_actions)
    - _요구사항: 14.1_

  - [x] 31.2 전체 RAP 프로그램 생성 로직 구현
    - 요구사항 파싱 → 테이블 설계 → CDS 뷰 → Behavior → Service → Binding 순차 생성
    - 각 단계 검증 및 오류 처리
    - 프로젝트 구조 및 파일 목록 생성
    - 배포 가이드 및 테스트 방법 생성
    - 구조화된 JSON 응답 반환
    - _요구사항: 14.2, 14.3, 14.4, 14.5, 14.6, 14.7_

- [x] 32. MCP 도구: validate_generated_code 구현


  - [x] 32.1 도구 정의 및 매개변수 검증

    - src/tools/validate_code.py 파일 생성
    - FastMCP 도구 데코레이터 및 함수 정의
    - 입력 매개변수 검증 (code, code_type, check_best_practices)
    - _요구사항: 15.1_

  - [x] 32.2 코드 검증 로직 구현

    - CodeValidator로 코드 검증

    - 명명 규칙, 어노테이션, 구조 패턴 검증
    - 품질 점수 계산
    - 개선 제안 생성
    - 구조화된 JSON 응답 반환
    - _요구사항: 15.2, 15.3, 15.4, 15.5, 15.6_

- [ ]\* 33. 코드 생성 테스트 작성

  - [ ]\* 33.1 생성기 단위 테스트

    - RequirementsParser 테스트
    - TableDesigner 테스트
    - CDSViewGenerator 테스트
    - BehaviorGenerator 테스트
    - ServiceGenerator 테스트
    - CodeValidator 테스트
    - TemplateManager 테스트
    - _요구사항: 9-15_

  - [ ]\* 33.2 코드 생성 통합 테스트
    - 전체 RAP 프로그램 생성 엔드투엔드 테스트
    - 생성된 코드 검증 테스트
    - 템플릿 렌더링 테스트
    - 오류 처리 시나리오 테스트
    - _요구사항: 14, 15_

- [ ] 34. 통합 및 최종 검증

  - [-] 34.1 MCP 서버 구성 및 로컬 테스트


    - Kiro에서 MCP 서버 구성 (.kiro/settings/mcp.json)
    - 서버 시작 및 연결 확인

    - 모든 MCP 도구 수동 테스트 (분석 + 생성)
    - _요구사항: 4.1, 4.2, 4.3, 4.4_

  - [ ] 34.2 실제 시나리오 테스트

    - 공통코드 관리 시스템 생성 테스트
    - 생성된 코드 품질 검증
    - 배포 가이드 검토
    - _요구사항: 9-15_

  - [ ] 34.3 성능 및 품질 검증
    - 코드 생성 성능 측정
    - 생성된 코드 베스트 프랙티스 준수 확인
    - 오류 처리 시나리오 테스트
    - _요구사항: 14.6, 15.5_
