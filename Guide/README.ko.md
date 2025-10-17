# MCP 기반 SAP RAP 개발 가이드

이 문서는 로컬 MCP 서버(sap-rap-analyzer)를 활용해 사용자의 요구를 일관되게 수집하고, 설계를 정리하며, 실행 가능한 작업으로 분해하기 위한 표준 가이드입니다. Kiro 등 IDE의 MCP 클라이언트에서 본 가이드의 템플릿을 그대로 사용하면 에이전트가 도구를 정확히 호출하고, 산출물을 팀 표준에 맞춰 생성합니다.

참고: 세부 배경과 기준은 다음 스펙 묶음을 참고하세요.
- 요구사항/설계/작업: `.kiro/specs/sap-rap-pattern-analyzer/`

---

## 요구사항(Requirements)

다음 템플릿으로 요구를 수집하세요. 가능한 한 구체적 예시와 제약을 포함합니다.

- 비즈니스 목적: 무엇을 해결/자동화/표준화하려는가?
- 범위(엔터티/기능): 핵심 엔터티, CRUD 범위, 승인/검증/계산 규칙
- 데이터 모델 제약: 네임스페이스/프리픽스(Z_/Y_), 키(UUID/자연키), 감사필드 포함 여부
- UI 요구: Fiori 앱 유형(List Report/Object Page/기타), 주요 LineItem/FieldGroup/Facet
- 통합/참조: 필요한 값 도움(Value Help), 외부 연관(통화/단위 등)과 대상 엔터티
- 보안/정책: 권한 체크(authorization), ETag/Lock, 초안(draft)
- 명명 규칙: 테이블/뷰/클래스/서비스의 접두어, 케이스 규칙
- 산출물 형식: 보고서/가이드는 Markdown 또는 JSON
- 성능/한도: 최대 파일 크기, 분석 강도(full/basic)

요구사항 입력 예시
```
[목적]
공통코드 관리 시스템을 빠르게 스캐폴딩하고 팀 표준에 맞춘 산출물을 생성한다.

[범위]
- 엔터티: 코드그룹, 코드값
- 기능: 생성/조회/수정/삭제, 승인(action: approve/reject)
- 검증: CodeGroupId/CodeValue 필수, 중복 금지

[데이터 모델]
- 프리픽스: Z_
- 키: UUID 사용
- 감사필드: Created/Changed By/At 포함

[UI]
- 앱 유형: List Report + Object Page
- 주요 표시: LineItem(그리드), FieldGroup(기본 속성)

[정책]
- draft/etag/lock 활성화, 전역 authorization

[명명]
- 표: Z__COMMON_CODE
- 뷰: ZI_/ZC_ 규칙
- 구현 클래스: ZBP_I_/ZBP_C_

[산출물 형식]
- 결과 보고/가이드는 markdown
```

---

## 디자인(Design)

요구사항을 다음 설계 산출물로 구조화합니다. 각 항목은 MCP 도구 입력으로 바로 사용됩니다.

- 테이블 설계(Table Design)
  - 이름/프리픽스: 예) `Z__COMMON_CODE`
  - 키 전략: `uuid` 여부, 자연키 필드
  - 필드 목록: 이름/타입/키/설명/필수 여부
  - 관계/연관: 통화/단위/참조 테이블
  - 감사필드 포함 여부

- CDS 뷰(CDS Views)
  - 종류: Interface(ZI_), Consumption(ZC_) 또는 둘 다
  - UI 애노테이션: LineItem/FieldGroup/Facet
  - 값 도움(Value Help): 대상 엔터티/필드
  - Associations: 이름/타깃/키 매핑

- Behavior Definition/Implementation
  - 시나리오: managed/unmanaged
  - 검증(validations): 필수/형식/도메인
  - 결정(determinations): 기본값/타임스탬프
  - 액션(actions): 이름/매개변수/결과
  - 기능 플래그: draft/etag/lock/authorization

- 서비스(Definition/Binding)
  - 서비스 이름/설명, 노출 엔터티/별칭
  - 바인딩 종류: odata_v2/v4 + UI/Web API
  - 앱 타입(UI): List Report/Object Page/Freestyle

디자인 샘플(JSON)
```
{
  "table_design": {
    "table_name": "Z__COMMON_CODE",
    "fields": [
      {"field_name": "UUID", "data_type": "abap.guid", "is_key": true},
      {"field_name": "CodeGroupId", "data_type": "abap.char(20)", "is_key": true},
      {"field_name": "CodeValue", "data_type": "abap.char(20)", "is_key": true},
      {"field_name": "Description", "data_type": "abap.char(100)"}
    ]
  },
  "cds": {
    "view_type": "both",
    "include_ui_annotations": true,
    "include_value_help": true,
    "associations": [
      {"name": "Currency", "target": "I_Currency", "foreign_key": "Currency"}
    ]
  },
  "behavior": {
    "scenario": "managed",
    "required_fields": ["CodeGroupId", "CodeValue"],
    "actions": ["approve", "reject"],
    "enable_draft": true,
    "enable_etag": true,
    "enable_lock": true
  },
  "service": {
    "binding_type": "odata_v4_ui",
    "app_type": "list_report"
  }
}
```

---

## 작업(Tasks)

아래 체크리스트는 MCP 도구 호출 순서와 입력 매핑을 제공합니다. 각 단계 완료 후 요약을 남기고, 실패 시 로그 요약만 모델 컨텍스트에 전달하세요.

1) 테이블 설계 생성
- 도구: `generate_table_design`
- 입력: `requirements`(자연어), `naming_prefix`, `include_audit_fields`, `include_uuid_key`
- 출력 확인: `table_design`, `ddl_code`, 필드/키 개수

2) CDS 뷰 생성
- 도구: `generate_cds_views`
- 입력: `table_design`, `view_type`(both 권장), `include_ui_annotations`, `include_value_help`, `associations`
- 출력 확인: `views.interface_view/consumption_view`, 요약의 `total_views`

3) Behavior Definition 생성
- 도구: `generate_behavior_definition`
- 입력: `cds_view`(interface 또는 consumption), `scenario`, `include_validations`, `include_determinations`, `include_actions`, `requirements`(draft/etag/required_fields/actions)
- 출력 확인: `behavior_definition.code`, `validations/determinations/actions` 개수

4) Behavior Implementation 생성
- 도구: `generate_behavior_implementation`
- 입력: `behavior_definition`, `include_method_implementations`
- 출력 확인: 클래스명, 메서드 목록/개수

5) 서비스 정의/바인딩 생성
- 도구: `generate_service_definition`, `generate_service_binding`
- 입력: `cds_views`(보통 consumption), `binding_type`(ex: odata_v4_ui), `app_type`
- 출력 확인: 서비스/바인딩 이름, 노출 엔터티 수

6) 품질 점검(선택)
- 도구: `validate_generated_code`
- 입력: `code`, `code_type`(cds_view/behavior/service 등), `check_best_practices`
- 출력 확인: `quality_score`, `issues`

7) 전체 파이프라인(옵션)
- 도구: `generate_full_rap_program`
- 입력: 상단 요구사항을 통합하여 일괄 생성
- 출력 확인: `rap_program.artifacts` 항목별 존재 여부, `summary.total_artifacts`

실행 템플릿(요청 → 도구 호출 시퀀스)
```
[요청 요약]
- 목적/범위/제약 요약 3~5줄

[도구 계획]
1) generate_table_design(...)
2) generate_cds_views(...)
3) generate_behavior_definition(...)
4) generate_behavior_implementation(...)
5) generate_service_definition(...)
6) generate_service_binding(...)
7) validate_generated_code(...)  # 선택

[검증 기준]
- 각 단계 요약 키: 개수/이름/시나리오/바인딩 등
```

---

### 추가 가이드
- 토큰 최적화: 큰 결과는 페이지/요약 후 전달, 동일 컨텍스트는 재전송 금지
- 로깅: MCP stdio 보호를 위해 로그는 stderr (이미 설정됨)
- 실패 루프: 도구 실패 시 에러 메시지 요약 → 입력 보정 → 재호출
- 보안: 비밀/토큰은 서버에서만 사용, 모델 컨텍스트에 노출 금지

이 가이드는 에이전트가 일관된 형식으로 입력을 수집하고, 정확한 도구 호출 순서로 실행하며, 산출물을 표준화된 구조로 제공하도록 돕습니다.
