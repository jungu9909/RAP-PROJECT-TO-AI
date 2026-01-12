# SAP RAP 개발 가이드

이 문서는 **MCP 서버(sap-rap-analyzer)**와 **GS RAP Skills**를 활용한 표준 SAP RAP 개발 가이드입니다. 회사의 프로덕션 패턴을 분석하여 생성된 9개의 전용 스킬을 통해 일관된 코드 품질을 유지하고, 빠르게 개발할 수 있습니다.

---

## 🚀 빠른 시작 (5분)

### 1️⃣ MCP 서버 시작

```powershell
cd C:\neo\sap_rap
python -m src.server
```

### 2️⃣ 다른 프로젝트에서 MCP 등록

**VS Code** (`.vscode/settings.json`):
```json
{
  "mcpServers": {
    "sap-rap-analyzer": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "D:/workspace/saprap/sap_rap_mcp"
    }
  }
}
```

**GitHub Copilot Chat** (`.copilot/mcp-servers.json`):
```json
{
  "servers": {
    "sap-rap-analyzer": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "src.server"],
      "env": {
        "PYTHONPATH": "D:/workspace/saprap/sap_rap_mcp"
      }
    }
  }
}
```

**Eclipse/ADT**:
[ADT 연동 가이드](./adt-integration/README.ko.md) 참고

### 3️⃣ 다른 프로젝트에서 사용

```
@sap-rap-analyzer 고객 주문 관리 시스템을 위한 RAP 엔터티를 생성해주세요.
```

---

## 📌 이 프로젝트의 역할

| 항목 | 설명 |
|------|------|
| **용도** | MCP 서버 + RAG 지식베이스 |
| **위치** | `C:\neo\sap_rap` |
| **역할** | AI 지원 SAP RAP 개발 엔진 |
| **사용처** | 다른 프로젝트에서 MCP로 등록 후 사용 |
| **관리 항목** | MCP 도구, RAG 인덱싱, 스킬 정의 |

---

## 개요
- 주의 출력되는 Object Name는 RAG가 참조한 프로젝트의 테이블 및 오브젝트의 이름을 참조 할 수 있다. 
- 초기 에이전트 요청서 다음 수행 : 모든 MCP 응답/코드 생성은 .cursorrules 명명 규칙을 반드시 따른다

### MCP 서버
로컬 MCP 서버를 활용해 요구사항을 수집하고, 설계를 정리하며, 실행 가능한 작업으로 분해합니다.

### GS RAP Skills (9개)
회사의 실제 프로덕션 코드를 분석하여 추출한 RAP 패턴 스킬입니다.

| # | 스킬명 | 목적 | 주요 사용 시나리오 |
|---|--------|------|-------------------|
| 1 | **gs-rap-history-pattern** | History 테이블 + Saver | 모든 CUD 작업 이력 추적 |
| 2 | **gs-rap-table-function** | Table Function + AMDP | 복잡한 SQL 로직, HANA 최적화 |
| 3 | **gs-rap-app-job** | Application Job + Email | 배치 작업, 스케줄링, 이메일 발송 |
| 4 | **gs-rap-draft-pattern** | Draft 테이블 + Managed | Fiori Elements Draft 기능 |
| 5 | **gs-rap-instance-features** | 동적 필드 제어 | Key 필드 저장 후 readonly |
| 6 | **gs-rap-advanced-validation** | Regex + 중복 체크 | 고급 검증 (형식, 중복, 규칙) |
| 7 | **gs-rap-unmanaged** | Unmanaged RAP | 외부 시스템 통합, 완전 제어 |
| 8 | **gs-rap-deep-action** | Deep Parameter Action | 일괄 처리, 부모-자식 데이터 |
| 9 | **gs-rap-http-service** | HTTP Service REST API | 외부 시스템 REST API 통합 |

참고: 세부 배경과 기준은 다음 스펙 묶음을 참고하세요.
- 요구사항/설계/작업: `.kiro/specs/sap-rap-pattern-analyzer/`
- Skills 정의: `.claude/skills/gs-rap-*/`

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
- 표: ZA_CODE (Active), ZD_CODE (Draft)
- 뷰: ZI_CODE (Interface), ZR_CODE (Root), ZC_CODE (Consumption)
- 구현 클래스: ZBP_R_CODE (Behavior Pool)
- 서비스: ZC_CODE (Service Definition), ZUI_CODE_O4 (Service Binding)

[산출물 형식]
- 결과 보고/가이드는 markdown
```

---

## 디자인(Design)

요구사항을 다음 설계 산출물로 구조화합니다. 각 항목은 MCP 도구 입력으로 바로 사용됩니다.

- 테이블 설계(Table Design)
  - 이름/프리픽스: 예) `Z_COMMON_CODE`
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
    "table_name": "ZA_CODE",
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

## Skills 사용 가이드

### Skills 선택 기준

개발 시나리오에 따라 적절한 스킬을 선택하세요:

#### 1. 기본 CRUD + 이력 관리
```
요구사항: "예산 Master 엔티티를 만들고, 모든 변경 이력을 추적해야 합니다."

사용 스킬:
→ gs-rap-draft-pattern (Draft 기능 필요 시)
→ gs-rap-instance-features (Key 필드 보호)
→ gs-rap-advanced-validation (중복 체크)
→ gs-rap-history-pattern (이력 추적)
```

#### 2. 복잡한 계산 및 집계
```
요구사항: "만료일까지 남은 일수를 계산하고, Criticality에 따라 색상을 표시해야 합니다."

사용 스킬:
→ gs-rap-table-function (AMDP로 복잡한 계산)
```

#### 3. 배치 작업 및 알림
```
요구사항: "매일 자동으로 만료 예정 항목을 집계하여 이메일로 발송해야 합니다."

사용 스킬:
→ gs-rap-app-job (스케줄링 + 이메일)
```

#### 4. 외부 시스템 통합
```
요구사항: "외부 REST API로 데이터를 조회하고, JSON으로 송장을 생성해야 합니다."

사용 스킬:
→ gs-rap-unmanaged (외부 API READ)
→ gs-rap-http-service (REST API 엔드포인트)
```

#### 5. 일괄 처리 Action
```
요구사항: "여러 송장을 선택해서 한 번에 확정하고 전기해야 합니다."

사용 스킬:
→ gs-rap-deep-action (Deep Parameter Action)
```

### Skills 호출 방법

#### 방법 1: 명시적 호출
```
Skill(gs-rap-history-pattern)
```

#### 방법 2: 자연어 요청 (자동 선택)
```
"이 엔티티에 History 추적 기능을 추가해주세요"
→ 자동으로 gs-rap-history-pattern 선택됨
```

### Skills 조합 패턴

복잡한 요구사항은 여러 스킬을 조합하여 사용합니다:

#### 패턴 A: 표준 Master 엔티티
```
1. gs-rap-draft-pattern (Draft 테이블)
2. gs-rap-instance-features (Key 필드 readonly)
3. gs-rap-advanced-validation (중복 체크)
4. gs-rap-history-pattern (이력 저장)
```

#### 패턴 B: 복잡한 리포팅
```
1. gs-rap-table-function (데이터 집계)
2. gs-rap-unmanaged (외부 데이터 조회)
3. gs-rap-app-job (정기 리포트 이메일)
```

#### 패턴 C: 외부 시스템 연동
```
1. gs-rap-http-service (REST API)
2. gs-rap-deep-action (일괄 처리)
3. gs-rap-history-pattern (처리 이력)
```

### 스킬별 산출물

각 스킬이 생성하는 산출물:

| 스킬 | 생성 파일 |
|------|----------|
| gs-rap-history-pattern | ZA_[ENTITY]_H (History 테이블), Saver 클래스 |
| gs-rap-table-function | ZI_[ENTITY]_TF (Table Function CDS), ZCL_[ENTITY]_AMDP (클래스) |
| gs-rap-app-job | ZCL_[ENTITY]_JOB (Job 클래스), 로그 테이블 |
| gs-rap-draft-pattern | ZD_[ENTITY] (Draft 테이블), BDEF with draft |
| gs-rap-instance-features | get_instance_features 메서드 |
| gs-rap-advanced-validation | beforesave validation 메서드 |
| gs-rap-unmanaged | READ, LOCK 메서드 구현 |
| gs-rap-deep-action | Abstract Entity (Parent-Child), Deep Action Handler |
| gs-rap-http-service | ZCL_[ENTITY]_HTTP (if_http_service_extension 구현 클래스) |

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
