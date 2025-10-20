# Implementation Plan

**목적**: 기존 템플릿 빠른 검토 및 부족한 부분 보완 (신규 템플릿 생성 최소화, 테스트 작성 불필요)

- [x] 1. 기존 Template Repository 검토

  - templates 디렉토리 구조 확인
  - 기존 템플릿 파일 목록 확인
  - _Requirements: 1.1_

- [x] 1.1 카테고리별 폴더 구조 생성

  - templates/cds/, templates/tables/, templates/behavior/, templates/service/ 폴더 생성
  - templates/\_macros/ 폴더 생성
  - _Requirements: 1.1_

- [x] 1.2 기존 템플릿 파일 이동

  - interface_view.cds.j2 → templates/cds/
  - consumption_view.cds.j2 → templates/cds/
  - behavior_definition.bdef.j2 → templates/behavior/
  - behavior_implementation.abap.j2 → templates/behavior/
  - service_definition.srvd.j2 → templates/service/
  - service_binding.srvb.j2 → templates/service/
  - _Requirements: 1.1_

- [x] 2. Macro 라이브러리 생성

  - 재사용 가능한 Jinja2 매크로 작성
  - zsport 패턴 기반 공통 스니펫 구현
  - _Requirements: 1.2, 6.3_

- [x] 2.1 ABP 필드 매크로 작성

  - templates/\_macros/abp_fields.j2 생성
  - 5개 표준 ABP 필드 정의 (CreatedBy, CreatedAt, LocalLastChangedBy, LocalLastChangedAt, LastChangedAt)
  - Semantics 어노테이션 포함
  - _Requirements: 6.3_

- [x] 2.2 어노테이션 매크로 작성

  - templates/\_macros/annotations.j2 생성
  - text_association, value_help, search_field, ui_text_arrangement 매크로 구현
  - _Requirements: 2.1, 6.4_

- [x] 2.3 Association 매크로 작성

  - templates/\_macros/associations.j2 생성
  - association, composition 매크로 구현
  - Cardinality 패턴 지원 ([1..1], [0..1], [1..*], [0..*])
  - _Requirements: 6.4_

- [x] 2.4 필드 정의 매크로 작성

  - templates/\_macros/fields.j2 생성
  - 필드 어노테이션 조합 매크로 (key, text, value_help, search 등)
  - _Requirements: 2.1_

- [x] 3. 신규 템플릿 생성 - Root View

  - ZR\_\* Root View 템플릿 작성
  - zsport 패턴 준수
  - _Requirements: 1.1, 6.1_

- [x] 3.1 Root View 템플릿 파일 생성

  - templates/cds/root_view.cds.j2 생성
  - @VDM.viewType: #TRANSACTIONAL 어노테이션
  - define root view entity 구문
  - _Requirements: 1.1_

- [x] 3.2 Root View Composition 지원

  - Child entity composition 구문 추가
  - Cardinality 지원 ([1..*], [0..*])
  - _Requirements: 1.1, 6.4_

- [x] 3.3 Root View Association 지원

  - Lookup entity association 구문 추가
  - On clause 조건 생성
  - _Requirements: 1.1, 6.4_

- [x] 3.4 Root View 필드 매핑

  - Key fields, business fields, ABP fields 섹션 구분
  - ABP fields 매크로 사용
  - _Requirements: 1.1, 6.3_

- [ ] 4. 신규 템플릿 생성 - Value Help View

  - ZI\_\*\_STDVH Value Help View 템플릿 작성
  - zsport 패턴 준수
  - _Requirements: 1.1, 6.5_

- [x] 4.1 Value Help View 템플릿 파일 생성

  - templates/cds/value_help_view.cds.j2 생성
  - @VDM.viewType: #CONSUMPTION 어노테이션
  - _Requirements: 1.1_

- [x] 4.2 Value Help 검색 필드 구성

  - @Search.defaultSearchElement 어노테이션
  - @Search.fuzzinessThreshold 설정dlal
  - Key field와 text field 매핑
  - _Requirements: 2.1, 6.5_

- [x] 4.3 Value Help UI 어노테이션

  - @UI.lineItem 어노테이션 (position, importance)
  - @UI.selectionField 어노테이션
  - Display fields 구성
  - _Requirements: 2.1, 6.5_

- [x] 4.4 Value Help 필터 조건

  - Where clause 지원 (예: Status = 'A')
  - 조건부 필터링 구현
  - _Requirements: 1.1_

- [x] 5. 신규 템플릿 생성 - Table Definition

  - 데이터베이스 테이블 정의 템플릿 작성
  - XML 형식 (abapGit 호환)
  - _Requirements: 1.1, 6.2_

- [x] 5.1 Table Definition 템플릿 파일 생성

  - templates/tables/table_definition.tabl.j2 생성
  - abapGit XML 구조
  - DD02V, DD09L, DD03P_TABLE 섹션
  - _Requirements: 1.1_

- [x] 5.2 Table Key Fields 정의

  - CLIENT 필드 (CLNT, 첫 번째 키)
  - Entity ID 필드 (두 번째 키)
  - Composite key 지원
  - _Requirements: 6.2_

- [x] 5.3 Table Business Fields 정의

  - Domain 기반 Data Element 사용
  - ROLLNAME 참조
  - _Requirements: 6.2_

-

- [x] 5.4 Table ABP Fields 정의

  - 5개 표준 ABP 필드 자동 추가
  - CREATED_BY, CREATED_AT, LOCAL_LAST_CHANGED_BY, LOCAL_LAST_CHANGED_AT, LAST_CHANGED_AT
  - _Requirements: 6.3_

- [x] 5.5 Table Foreign Key 정의

  - DD05M_TABLE 섹션 생성
  - CHECKTABLE 참조
  - _Requirements: 1.1_

- [ ] 5.6 Table Cardinality 정의

  - DD08V_TABLE 섹션 생성
  - CN (Client-dependent, 1:N) 설정
  - _Requirements: 1.1_

- [ ] 6. 신규 템플릿 생성 - Draft Table

  - 주의) zsport는 SAP Private Cloud 환경 전용이고, 현재 작업 중인 템플릿은 SAP BTP 환경용이다.
  - Draft 테이블 정의 템플릿 작성
  - zsport Draft 패턴 준수
  - _Requirements: 1.1, 6.2_

- [ ] 6.1 Draft Table 템플릿 파일 생성

  - templates/tables/draft_table.tabl.j2 생성
  - LANGDEP = X 설정
  - MANDT 필드 사용 (CLIENT 대신)
  - _Requirements: 1.1_

- [ ] 6.2 Draft Table 필드 네이밍

  - 언더스코어 없는 PascalCase (ENTITYID, CREATEDBY)
  - zsport Draft 패턴 준수
  - _Requirements: 6.2_

- [ ] 6.3 Draft Admin Include

  - SYCH_BDL_DRAFT_ADMIN_INC include 추가
  - Draft 관리 필드 자동 포함

- [-] 7. 신규 템플릿 생성 - Text Table

  - _Requirements: 1.1_

- [ ] 7. 신규 템플릿 생성 - Text Table

  - 다국어 텍스트 테이블 템플릿 작성
  - _Requirements: 1.1_

- [ ] 7.1 Text Table 템플릿 파일 생성

  - templates/tables/text_table.tabl.j2 생성
  - LANGDEP = X 설정
  - _Requirements: 1.1_

- [ ] 7.2 Text Table Key Fields

  - CLIENT, SPRAS (Language key), Entity ID
  - 3-part composite key
  - _Requirements: 1.1_

- [ ] 7.3 Text Table Foreign Key

  - Master table 참조
  - DD05M_TABLE, DD08V_TABLE 정의
  - _Requirements: 1.1_

- [-] 8. 신규 템플릿 생성 - Projection Behavior

  - ZC\_\* Projection Behavior 템플릿 작성
  - _Requirements: 1.1_

- [ ] 8.1 Projection Behavior 템플릿 파일 생성

  - templates/behavior/projection_behavior.bdef.j2 생성
  - projection 키워드
  - use draft, use etag
  - _Requirements: 1.1_

- [ ] 8.2 Projection Behavior Operations

  - use create, use update, use delete
  - use action 구문
  - _Requirements: 1.1_

- [ ] 8.3 Projection Behavior Associations

  - use association 구문
  - with draft 지원
  - Child behavior 정의
  - _Requirements: 1.1_

- [ ] 9. 기존 템플릿 개선 - Interface View

  - zsport 패턴 반영
  - 어노테이션 추가
  - _Requirements: 2.1_

- [ ] 9.1 Interface View VDM 어노테이션 추가

  - @VDM.viewType: #COMPOSITE
  - @ObjectModel.usageType 정의
  - @ObjectModel.semanticKey 지원
  - _Requirements: 2.1_

- [ ] 9.2 Interface View 필드 어노테이션 개선

  - @ObjectModel.text.element 지원
  - @Consumption.valueHelpDefinition 개선
  - @Search 어노테이션 추가
  - @Semantics 어노테이션 추가
  - _Requirements: 2.1_

- [ ] 9.3 Interface View 매크로 통합

  - ABP fields 매크로 사용
  - Annotations 매크로 사용
  - _Requirements: 2.1_

- [ ] 10. 기존 템플릿 개선 - Consumption View

  - zsport 패턴 반영
  - Provider contract 추가
  - _Requirements: 2.2_

- [ ] 10.1 Consumption View Provider Contract

  - provider contract transactional_query 추가
  - as projection on 구문
  - _Requirements: 2.2_

- [ ] 10.2 Consumption View UI 어노테이션

  - @UI.textArrangement 지원
  - @Metadata.allowExtensions 확인
  - _Requirements: 2.2_

- [ ] 10.3 Consumption View Large Object 지원

  - @Semantics.largeObject 어노테이션
  - Attachment 필드 지원 (mimeType, fileName, acceptableMimeTypes)
  - _Requirements: 2.2_

- [ ] 10.4 Consumption View Association Redirection

  - redirected to composition child 구문
  - Association redirection 패턴
  - _Requirements: 2.2_

- [ ] 11. 기존 템플릿 개선 - Behavior Definition

  - Draft 지원 강화
  - Child behavior 지원
  - _Requirements: 2.3_

- [ ] 11.1 Behavior Definition Early Numbering

  - early numbering 키워드 지원
  - 조건부 활성화
  - _Requirements: 2.3_

- [ ] 11.2 Behavior Definition Draft 지원

  - with draft 키워드
  - draft table 정의
  - lock master total etag 구문
  - _Requirements: 2.3_

- [ ] 11.3 Behavior Definition 조건부 필드 제어

  - field ( mandatory : create ) 구문
  - field ( readonly : update ) 구문
  - _Requirements: 2.3_

- [ ] 11.4 Behavior Definition Draft Actions

  - draft action Edit, Activate, Discard, Resume
  - draft determine action Prepare
  - Validation 연결 지원
  - _Requirements: 2.3_

- [ ] 11.5 Behavior Definition Child Behavior

  - Child entity behavior 정의
  - lock dependent by, authorization dependent by
  - Child field mappings
  - _Requirements: 2.3_

- [ ] 12. 기존 템플릿 개선 - Behavior Implementation

  - Early numbering 구현
  - 상세한 예제 추가
  - _Requirements: 2.4_

- [ ] 12.1 Behavior Implementation Early Numbering

  - earlynumbering_create 메서드 스켈레톤
  - earlynumbering_cba_child 메서드 (child entities)
  - Number range 로직 예제
  - _Requirements: 2.4_

- [ ] 12.2 Behavior Implementation Lock Master

  - Lock master 메서드 스켈레톤
  - ETag 기반 locking 예제
  - _Requirements: 2.4_

- [ ] 12.3 Behavior Implementation Validation 개선

  - 필드별 에러 메시지 예제
  - %element 마킹
  - Message class 사용 예제
  - _Requirements: 2.4_

- [ ] 12.4 Behavior Implementation Determination 개선

  - 더 상세한 determination 예제
  - MODIFY ENTITIES 패턴
  - _Requirements: 2.4_

- [ ] 12.5 Behavior Implementation Action 개선

  - Action 구현 예제 개선
  - Result 반환 패턴
  - _Requirements: 2.4_

- [ ] 13. Template Manager 개선

  - 다중 디렉토리 지원
  - 의존성 관리
  - _Requirements: 5.1, 5.3, 7.1_

- [ ] 13.1 Template Manager 다중 디렉토리 로딩

  - base_template_dir와 custom_template_dir 지원
  - Custom template override 로직
  - _Requirements: 5.1, 7.1, 7.2_

- [ ] 13.2 Template Manager 의존성 해결

  - Template dependency graph 구축
  - 의존성 순서대로 렌더링
  - _Requirements: 5.3_

- [ ] 13.3 Template Manager Context 검증

  - 필수 변수 확인
  - JSON schema 기반 검증
  - 명확한 에러 메시지
  - _Requirements: 5.2_

- [ ] 13.4 Template Manager Schema 추출

  - get_template_schema 메서드 구현
  - 템플릿에서 필수/선택 변수 추출
  - JSON schema 생성
  - _Requirements: 5.1_

- [ ] 13.5 Template Manager 매크로 지원

  - Jinja2 매크로 로딩
  - \_macros/ 폴더 자동 인식
  - 템플릿 상속 ({% extends %}) 지원
  - _Requirements: 7.3, 7.4_

- [ ] 14. Template Validator 구현

  - 템플릿 및 출력 검증
  - _Requirements: 4.1, 4.2_

- [ ] 14.1 Template Validator 구문 검증

  - Jinja2 구문 오류 검사
  - validate_syntax 메서드 구현
  - _Requirements: 4.1_

- [ ] 14.2 Template Validator Context 검증

  - 필수 변수 존재 확인
  - validate_context 메서드 구현
  - _Requirements: 4.1_

- [ ] 14.3 Template Validator 출력 검증

  - 생성된 코드 기본 구문 검사
  - validate_output 메서드 구현
  - Artifact type별 검증 로직 (CDS, BDEF, ABAP)
  - _Requirements: 4.1_

- [ ] 14.4 Template Validator 변수 추출

  - get_required_variables 메서드 구현
  - Jinja2 AST 파싱
  - _Requirements: 4.1_

- [ ] 15. 템플릿 메타데이터 생성

  - 각 템플릿의 스키마 정의
  - _Requirements: 3.2_

- [ ] 15.1 템플릿 메타데이터 JSON 파일 생성

  - templates/metadata/ 폴더 생성
  - 각 템플릿별 .json 메타데이터 파일
  - TemplateInfo 구조 준수
  - _Requirements: 3.2_

- [ ] 15.2 메타데이터 필수 정보 정의

  - name, category, description, artifact_type
  - required_variables, optional_variables
  - dependencies, output_extension
  - zsport_pattern 참조
  - _Requirements: 3.2_

- [ ] 16. 템플릿 문서화

  - README 및 사용 가이드 작성
  - _Requirements: 3.1, 3.2_

- [ ] 16.1 Templates README.md 작성

  - templates/README.md 생성
  - 전체 템플릿 목록 및 설명
  - 사용 시나리오
  - _Requirements: 3.1_

- [ ] 16.2 템플릿별 사용 예제 작성

  - 각 템플릿의 입력 데이터 예제 (JSON)
  - 예상 출력 예제
  - 최소 2개 이상의 예제
  - _Requirements: 3.2_

- [ ] 16.3 zsport 패턴 매핑 문서

  - 각 템플릿과 zsport 패턴의 매핑 정보
  - 패턴분석요약.md, cds_template.md 등 참조
  - _Requirements: 3.2, 6.1_

- [ ] 16.4 템플릿 인라인 문서화

  - 각 템플릿 파일 상단에 주석 추가
  - 템플릿 설명, 필수/선택 변수, 사용 예제 링크
  - _Requirements: 3.3_

- [ ] 17. 수동 템플릿 검증 (테스트 작성 불필요)

  - 간단한 렌더링 스크립트로 검증
  - 육안으로 출력 확인
  - _Requirements: 4.1, 4.2, 4.3_

- [ ] 17.1 템플릿 구문 수동 검증

  - 각 템플릿 파일 열어서 Jinja2 구문 오류 확인
  - 간단한 Python 스크립트로 렌더링 테스트
  - _Requirements: 4.1_

- [ ] 17.2 샘플 Context 데이터 생성

  - tests/fixtures/template_contexts/ 폴더 생성
  - 각 템플릿별 최소 1개 샘플 JSON
  - _Requirements: 4.2_

- [ ] 17.3 템플릿 렌더링 수동 검증

  - 샘플 데이터로 각 템플릿 렌더링
  - zsport/eAccounting/SAP 공식 예제와 육안 비교
  - 어노테이션 존재 여부 확인
  - _Requirements: 4.3_

- [ ] 19. MCP Tools 통합

  - 기존 generator tools와 템플릿 연결
  - _Requirements: 1.2, 2.1-2.6_

- [ ] 19.1 generate_table_design 통합

  - table_definition.tabl.j2 템플릿 사용
  - Context 데이터 변환
  - _Requirements: 1.2_

- [ ] 19.2 generate_cds_views 통합

  - interface_view.cds.j2, root_view.cds.j2, consumption_view.cds.j2 사용
  - View type에 따른 템플릿 선택
  - _Requirements: 2.1, 2.2_

- [ ] 19.3 generate_behavior_definition 통합

  - behavior_definition.bdef.j2, projection_behavior.bdef.j2 사용
  - Scenario에 따른 템플릿 선택
  - _Requirements: 2.3_

- [ ] 19.4 generate_behavior_implementation 통합

  - behavior_implementation.abap.j2 사용
  - Early numbering, validations, determinations, actions 지원
  - _Requirements: 2.4_

- [ ] 19.5 generate_service_definition 통합

  - service_definition.srvd.j2 사용
  - Association 자동 노출 개선
  - _Requirements: 2.5_

- [ ] 19.6 generate_service_binding 통합

  - service_binding.srvb.j2 사용
  - Binding type 구문 수정
  - _Requirements: 2.6_

- [ ] 20. 문서 업데이트

  - 프로젝트 문서 갱신
  - _Requirements: 3.1_

- [ ] 20.1 QUICKSTART.md 업데이트

  - 새로운 템플릿 사용법 추가
  - 예제 업데이트
  - _Requirements: 3.1_

- [ ] 20.2 README.md 업데이트

  - Templates 섹션 추가
  - 12개 템플릿 목록
  - zsport 패턴 통합 설명
  - _Requirements: 3.1_

- [ ] 20.3 docs/ 폴더 문서 업데이트
  - template_manager.md 업데이트
  - 새로운 기능 문서화
  - _Requirements: 3.1_

---

**문서 작성일**: 2025-10-20
**작성자**: Kiro AI Assistant

- [ ] 21. eAccounting 패턴 통합

  - eAccounting 프로젝트의 실제 패턴을 템플릿에 반영
  - _Requirements: 8.1-8.7_

- [ ] 21.1 eAccounting 모듈 네이밍 지원

  - 모듈 접두어 매핑 (COMM, BUDG, CARD, APPR, GL, ORG, AUTH)
  - ZI*EA*[MODULE]\_[ENTITY] 네이밍 패턴
  - Context 데이터에 module 필드 추가
  - _Requirements: 8.1, 8.7_

- [ ] 21.2 eAccounting UI Annotation 패턴 추가

  - List Report 어노테이션 매크로 생성
  - Object Page 어노테이션 매크로 생성
  - templates/\_macros/eaccounting_ui.j2 생성
  - _Requirements: 8.2_

- [ ] 21.3 eAccounting Value Help 패턴 구현

  - 텍스트 테이블 연결 패턴
  - @ObjectModel.text.association 지원
  - @UI.textArrangement 옵션 지원
  - value_help_view.cds.j2에 패턴 추가
  - _Requirements: 8.3_

- [ ] 21.4 eAccounting Behavior 워크플로우 패턴

  - 승인 워크플로우 액션 (submit, approve, reject)
  - 상태 관리 액션 (activate, deactivate)
  - behavior_definition.bdef.j2에 패턴 추가
  - _Requirements: 8.4_

- [ ] 21.5 eAccounting Behavior Method 패턴

  - Validation Methods 템플릿
  - Determination Methods 템플릿
  - Action Methods 템플릿
  - Authorization Methods 템플릿
  - behavior_implementation.abap.j2에 패턴 추가
  - _Requirements: 8.5_

- [ ] 21.6 eAccounting 가이드 문서 매핑

  - templates/README.md에 eAccounting 가이드 참조 추가
  - 각 템플릿과 가이드 문서 매핑 테이블 작성
  - _Requirements: 8.6_

- [ ] 21.7 eAccounting 예제 검증

  - Generated_Examples 폴더의 실제 코드와 비교
  - ZI_EA_COMM_DEPT, ZR_EA_COMM_DEPT, ZC_EA_COMM_DEPT 예제 검증
  - 생성된 코드가 eAccounting 표준 준수 확인
  - _Requirements: 8.1-8.7_

- [ ] 22. 통합 문서 업데이트

  - zsport와 eAccounting 패턴 통합 문서 작성
  - _Requirements: 3.1, 6.1, 8.6_

- [ ] 22.1 패턴 비교 문서 작성

  - templates/docs/pattern_comparison.md 생성
  - zsport vs eAccounting 패턴 비교
  - 공통점과 차이점 정리
  - _Requirements: 6.1, 8.6_

- [ ] 22.2 프로젝트별 템플릿 사용 가이드

  - templates/docs/project_guide.md 생성
  - zsport 프로젝트용 템플릿 사용법
  - eAccounting 프로젝트용 템플릿 사용법
  - _Requirements: 3.1, 8.6_

- [ ] 22.3 마이그레이션 가이드 작성

  - templates/docs/migration_guide.md 생성
  - 기존 코드를 새 템플릿으로 마이그레이션하는 방법
  - 단계별 체크리스트
  - _Requirements: 3.1_

- [x] 23. SAP 공식 RAP 워크샵 패턴 통합

  - SAP RAP100 및 RAP110 공식 패턴을 템플릿에 반영
  - _Requirements: 9.1-9.7_

- [x] 23.1 Abstract Entity 템플릿 생성

  - templates/cds/abstract_entity.ddls.j2 생성
  - Action 파라미터 및 결과 타입 정의용
  - _Requirements: 9.1_

- [x] 23.2 Large Object 패턴 추가

  - root_view.cds.j2에 첨부파일 필드 패턴 추가
  - consumption_view.cds.j2에 @Semantics.largeObject 패턴 추가
  - Attachment, MimeType, FileName 필드 지원
  - _Requirements: 9.1, 9.3_

- [x] 23.3 Early/Late Numbering 패턴 구현

  - behavior_definition.bdef.j2에 early numbering, late numbering 옵션 추가
  - behavior_implementation.abap.j2에 early numbering 메서드 추가
  - behavior_implementation.abap.j2에 save_modified 메서드 (late numbering) 추가
  - _Requirements: 9.1, 9.2_

- [x] 23.4 Factory Action 패턴 구현

  - behavior_definition.bdef.j2에 factory action 구문 추가
  - behavior_implementation.abap.j2에 factory action 메서드 템플릿 추가
  - Static factory action with parameter 지원
  - _Requirements: 9.1, 9.2_

- [x] 23.5 Side Effects 패턴 구현

  - behavior_definition.bdef.j2에 side effects 블록 추가
  - Field affects field 패턴
  - Determine action affects messages 패턴
  - Child field affects parent field 패턴
  - _Requirements: 9.2, 9.6_

- [x] 23.6 Business Events 패턴 구현

  - behavior_definition.bdef.j2에 event 정의 추가
  - behavior_implementation.abap.j2에 RAISE ENTITY EVENT 코드 추가
  - Event with parameter 지원
  - _Requirements: 9.2_

- [x] 23.7 Determine Action 패턴 구현

  - behavior_definition.bdef.j2에 determine action 구문 추가
  - Validation 연결 지원
  - behavior_implementation.abap.j2에 determine action 메서드 템플릿 추가
  - _Requirements: 9.2_

- [x] 23.8 Virtual Element 패턴 구현

  - consumption_view.cds.j2에 @ObjectModel.virtualElementCalculatedBy 추가
  - templates/abap/calculator_class.abap.j2 생성
  - if_sadl_exit_calc_element_read 인터페이스 구현 템플릿
  - _Requirements: 9.2, 9.4_

- [x] 23.9 Function 패턴 구현

  - behavior_definition.bdef.j2에 function 정의 추가
  - behavior_implementation.abap.j2에 function 메서드 템플릿 추가
  - Result type 지원
  - _Requirements: 9.2_

- [x] 23.10 Parent-Child Composition 패턴 강화

  - root_view.cds.j2의 composition 패턴 개선
  - Child view의 association to parent 패턴
  - behavior_definition.bdef.j2의 child behavior 패턴 개선
  - lock dependent by, authorization dependent by 지원
  - _Requirements: 9.2, 9.6_

- [x] 23.11 Standard SAP Entity Association 패턴

  - Association to /DMO/I_Agency, /DMO/I_Customer, I_Currency 등
  - templates/\_macros/sap_associations.j2 생성
  - 표준 SAP 엔티티 매크로 라이브러리
  - _Requirements: 9.3_

- [x] 23.12 Localized Text 패턴

  - consumption_view.cds.j2에 localized text 패턴 추가
  - \_OverallStatus.\_Text.Text as OverallStatusText : localized
  - _Requirements: 9.4_

- [x] 23.13 Additional Save 패턴

  - behavior_definition.bdef.j2에 with additional save 옵션 추가
  - with full data 지원
  - _Requirements: 9.2_

- [x] 23.14 SAP 공식 워크샵 문서 참조

  - templates/docs/sap_official_patterns.md 생성
  - RAP100 패턴 설명 및 예제
  - RAP110 패턴 설명 및 예제
  - 각 패턴의 공식 소스 링크
  - _Requirements: 9.7_

- [x] 23.15 SAP 공식 예제 검증

  - RAP100 ZRAP100_R_TRAVELTP_SOL 예제와 비교
  - RAP110 ZRAP110_R_TRAVELTP_SOL 예제와 비교
  - 생성된 코드가 SAP 공식 패턴 준수 확인
  - _Requirements: 9.1-9.7_

- [ ] 24. SAP Fiori Feature Showcase 패턴 통합

  - Fiori Feature Showcase의 고급 UI 패턴을 템플릿에 반영
  - _Requirements: 10.1-10.8_

- [x] 24.1 Fiori Feature Showcase 소스 분석

  - abap-platform-fiori-feature-showcase 저장소 분석
  - /DMO/FSA_R_RootTP, /DMO/FSA_C_RootTP, /DMO/FSA_I_Root 패턴 추출
  - templates/docs/fiori_feature_showcase_patterns.md 문서 작성
  - _Requirements: 10.1_

- [x] 24.2 Search 패턴 템플릿 통합

  - consumption_view.cds.j2에 @Search.searchable 지원 추가
  - @Search.defaultSearchElement 지원
  - @Search.fuzzinessThreshold 설정 지원
  - Context 데이터에 search 섹션 추가
  - _Requirements: 10.2_

- [x] 24.3 Value Help 고급 패턴 통합

  - Dependent Filter 패턴 (additionalBinding with usage: #FILTER)
  - Collective Value Help 패턴 (additionalBinding with usage: #RESULT)
  - useForValidation 패턴
  - Multiple value help with qualifiers
  - root_view.cds.j2 및 consumption_view.cds.j2 개선
  - _Requirements: 10.2, 10.6_

- [x] 24.4 Semantic 패턴 템플릿 통합

  - @Semantics.imageUrl 지원
  - @Semantics.eMail.address 지원
  - @Semantics.telephone.type 지원
  - @Semantics.timeZone 및 @Semantics.timeZoneReference 지원
  - interface_view.cds.j2 및 root_view.cds.j2 개선
  - _Requirements: 10.2_

- [x] 24.5 Stream (첨부파일) 패턴 개선

  - @Semantics.largeObject 상세 옵션 지원
  - acceptableMimeTypes 배열 지원
  - cacheControl.maxAge 설정
  - contentDispositionPreference 설정
  - consumption_view.cds.j2 개선
  - _Requirements: 10.2_

- [x] 24.6 Behavior Definition 고급 패턴 통합

  - strict ( 2 ) 모드 지원
  - features : instance 동적 제어 강화
  - default function for create/action/CBA
  - determine action with validations
  - deep parameter 지원
  - result [1] $self 패턴
  - behavior_definition.bdef.j2 개선
  - _Requirements: 10.5_

- [x] 24.7 Side Effects 패턴 강화

  - Field affects field 패턴
  - Field affects entity 패턴
  - Action affects field 패턴
  - Action affects permissions 패턴
  - Determine action affects messages 패턴
  - $self affects permissions 패턴
  - behavior_definition.bdef.j2 개선
  - _Requirements: 10.2, 10.5_

- [x] 24.8 CDS View 고급 패턴 통합

  - @ObjectModel.semanticKey 지원 강화
  - @ObjectModel.foreignKey.association 지원
  - cast with preserving type 패턴
  - Multiple value help with qualifiers
  - additionalBinding with usage 지원
  - interface_view.cds.j2, root_view.cds.j2 개선
  - _Requirements: 10.6_

- [ ] 24.9 Fiori Feature Showcase 패턴 검증

  - 생성된 코드와 /DMO/FSA_R_RootTP 비교
  - 모든 주요 어노테이션 포함 여부 확인
  - Behavior 패턴 일치 여부 확인
  - Side effects 정의 정확성 확인
  - _Requirements: 10.8_

- [ ] 25. 사용자 요구사항 수집 가이드 생성

  - Step-by-step 요구사항 수집 프로세스 문서화
  - _Requirements: 10.3, 10.4, 10.7_

- [ ] 25.1 가이드 문서 구조 작성

  - templates/docs/requirements_gathering_guide.md 생성
  - 5단계 구조 정의 (엔티티 식별 → UI → 비즈니스 로직 → 데이터 모델 → 권한)
  - _Requirements: 10.3_

- [ ] 25.2 Step 1: 비즈니스 엔티티 식별 가이드

  - 주요 엔티티 식별 질문 템플릿
  - 엔티티 타입 구분 (마스터/트랜잭션)
  - 엔티티 간 관계 정의 (Composition/Association)
  - Fiori Feature Showcase 예제 포함
  - _Requirements: 10.3, 10.4_

- [ ] 25.3 Step 2: UI 요구사항 수집 가이드

  - List Report 요구사항 질문 템플릿 (컬럼, 필터, 액션)
  - Object Page 요구사항 질문 템플릿 (섹션, 필드 그룹, 헤더)
  - Fiori Feature Showcase 예제 포함
  - Context 데이터 매핑
  - _Requirements: 10.3, 10.4_

- [ ] 25.4 Step 3: 비즈니스 로직 요구사항 가이드

  - Validations 질문 템플릿
  - Determinations 질문 템플릿
  - Actions 질문 템플릿 (Instance, Factory, Static, Determine)
  - Side Effects 질문 템플릿
  - Fiori Feature Showcase 예제 포함
  - _Requirements: 10.3, 10.4_

- [ ] 25.5 Step 4: 데이터 모델 요구사항 가이드

  - 필드 정의 질문 템플릿 (Key, Business, ABP)
  - Value Help 요구사항 질문 템플릿
  - Semantic 어노테이션 질문 템플릿
  - 첨부파일 지원 질문 템플릿
  - Fiori Feature Showcase 예제 포함
  - _Requirements: 10.3, 10.4_

- [ ] 25.6 Step 5: 권한 및 보안 요구사항 가이드

  - 필드 레벨 권한 질문 템플릿
  - 액션 레벨 권한 질문 템플릿
  - 인스턴스 기반 권한 질문 템플릿
  - Authorization 구조 질문 템플릿
  - Fiori Feature Showcase 예제 포함
  - _Requirements: 10.3, 10.4_

- [ ] 25.7 가이드 체크리스트 및 다음 단계

  - 전체 체크리스트 작성
  - 생성될 아티팩트 목록
  - Context 데이터 생성 방법
  - 템플릿 실행 방법
  - _Requirements: 10.7_

- [ ] 26. 통합 검증 및 문서화

  - 모든 패턴 통합 검증 및 최종 문서 업데이트
  - _Requirements: 10.8_

- [ ] 26.1 Fiori Feature Showcase 기반 통합 테스트

  - /DMO/FSA_R_RootTP 전체 구조 재현
  - 모든 어노테이션 포함 여부 검증
  - Behavior 패턴 정확성 검증
  - Side effects 동작 검증
  - _Requirements: 10.8_

- [ ] 26.2 템플릿 사용 예제 작성

  - Fiori Feature Showcase 기반 완전한 예제
  - Context JSON 데이터 샘플
  - 생성된 코드 샘플
  - examples/fiori_feature_showcase_example.md 생성
  - _Requirements: 10.4, 10.7_

- [ ] 26.3 패턴 비교 문서 업데이트

  - templates/docs/pattern_comparison.md 업데이트
  - zsport vs eAccounting vs Fiori Feature Showcase 비교
  - 각 패턴의 사용 시나리오
  - _Requirements: 10.1_

- [ ] 26.4 README 및 QUICKSTART 업데이트

  - templates/README.md에 Fiori Feature Showcase 패턴 추가
  - QUICKSTART.md에 요구사항 수집 가이드 링크 추가
  - 새로운 기능 설명
  - _Requirements: 10.7_

---

**문서 업데이트일**: 2025-10-20
**업데이트 내용**: Task 24-26 추가 - SAP Fiori Feature Showcase 패턴 통합 및 사용자 요구사항 수집 가이드
