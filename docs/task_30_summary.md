# Task 30: MCP 도구 generate_service_binding 구현 완료

## 개요

Task 30에서는 SAP RAP Service Binding을 생성하는 MCP 도구를 구현했습니다. 이 도구는 Service Definition을 기반으로 OData V2/V4 UI 또는 Web API 바인딩을 생성하며, Fiori Elements 앱 타입(List Report, Object Page, Freestyle)을 지원합니다.

## 구현 내용

### 30.1 도구 정의 및 매개변수 검증

**파일**: `src/tools/generate_service.py`

#### 입력 매개변수 모델 (GenerateServiceBindingInput)

```python
class GenerateServiceBindingInput(BaseModel):
    service_definition: Dict[str, Any]  # Service Definition 딕셔너리
    binding_type: str = "odata_v4_ui"   # 바인딩 타입
    app_type: Optional[str] = "list_report"  # Fiori 앱 타입
    binding_name: Optional[str] = None  # 선택적 바인딩 이름
    description: Optional[str] = None   # 선택적 설명
```

#### 검증 규칙

1. **service_definition 검증**:
   - 비어있지 않아야 함
   - 'name' 키를 포함해야 함

2. **binding_type 검증**:
   - 유효한 값: `odata_v2_ui`, `odata_v4_ui`, `odata_v2_web_api`, `odata_v4_web_api`
   - 소문자로 정규화

3. **app_type 검증**:
   - 유효한 값: `list_report`, `object_page`, `freestyle`
   - UI 바인딩에만 적용
   - 소문자로 정규화

#### 출력 구조 (GenerateServiceBindingOutput)

```python
class GenerateServiceBindingOutput(BaseModel):
    status: str  # "success" 또는 "error"
    service_binding: Dict[str, Any]  # 생성된 서비스 바인딩
    summary: Dict[str, Any]  # 생성 요약
    error: Optional[str]  # 오류 메시지 (실패 시)
```

### 30.2 Service Binding 생성 로직 구현

**파일**: `src/generators/service_generator.py`

#### ServiceGenerator.generate_service_binding 메서드

주요 기능:
1. **바인딩 이름 생성**: 서비스 이름과 바인딩 타입에 따라 자동 생성
   - `odata_v2_ui`: `_O4` → `_O2`
   - `odata_v4_ui`: `_O4` 유지
   - `odata_v2_web_api`: `_O4` → `_API_O2`
   - `odata_v4_web_api`: `_O4` → `_API_O4`

2. **설명 생성**: 바인딩 타입과 앱 타입에 따라 자동 생성
   - UI 바인딩: "List Report - OData V4 UI Binding"
   - Web API 바인딩: "OData V4 Web API Binding"

3. **템플릿 렌더링**: Jinja2 템플릿을 사용하여 코드 생성
   - 템플릿 파일: `templates/service_binding.srvb.j2`
   - Fallback: 수동 코드 생성

4. **앱 타입 처리**: UI 바인딩에만 앱 타입 포함

#### 생성된 코드 예시

**OData V4 UI Binding (List Report)**:
```abap
@EndUserText.label: 'List Report - OData V4 UI Binding'
define service binding Z_UI_PRODUCT_O4 {
  service: Z_UI_PRODUCT_O4;
  binding type: ODATA_V4_UI;
  app type: LIST_REPORT;
}
```

**OData V2 Web API Binding**:
```abap
@EndUserText.label: 'OData V2 Web API Binding'
define service binding Z_API_PRODUCT_O2 {
  service: Z_UI_PRODUCT_O4;
  binding type: ODATA_V2_WEB_API;
}
```

## MCP 서버 통합

**파일**: `src/server.py`

### 도구 등록

```python
Tool(
    name="generate_service_binding",
    description=(
        "Generate SAP RAP Service Binding from Service Definition. "
        "Creates bindings for OData V2/V4 UI or Web API with support for "
        "Fiori Elements app types (List Report, Object Page, Freestyle)."
    ),
    inputSchema={
        "type": "object",
        "properties": {
            "service_definition": {
                "type": "object",
                "description": "Service definition from generate_service_definition tool"
            },
            "binding_type": {
                "type": "string",
                "enum": ["odata_v2_ui", "odata_v4_ui", "odata_v2_web_api", "odata_v4_web_api"],
                "description": "Type of binding",
                "default": "odata_v4_ui"
            },
            "app_type": {
                "type": "string",
                "enum": ["list_report", "object_page", "freestyle"],
                "description": "Fiori app type (only for UI bindings)",
                "default": "list_report"
            },
            "binding_name": {
                "type": "string",
                "description": "Optional binding name (auto-generated if not provided)"
            },
            "description": {
                "type": "string",
                "description": "Optional binding description"
            }
        },
        "required": ["service_definition"]
    }
)
```

### 도구 호출 핸들러

```python
elif name == "generate_service_binding":
    result = await generate_service_binding(
        service_definition=arguments.get("service_definition"),
        binding_type=arguments.get("binding_type", "odata_v4_ui"),
        app_type=arguments.get("app_type", "list_report"),
        binding_name=arguments.get("binding_name"),
        description=arguments.get("description")
    )
```

## 지원하는 바인딩 타입

### UI 바인딩 (Fiori 앱용)

1. **odata_v2_ui**: OData V2 프로토콜 (레거시 호환성)
2. **odata_v4_ui**: OData V4 프로토콜 (권장)

### Web API 바인딩 (통합용)

3. **odata_v2_web_api**: OData V2 Web API
4. **odata_v4_web_api**: OData V4 Web API

## 지원하는 앱 타입 (UI 바인딩만)

1. **list_report**: Fiori List Report 앱 (기본값)
2. **object_page**: Fiori Object Page 앱
3. **freestyle**: Freestyle Fiori 앱

## 사용 예시

### 예시 1: OData V4 UI Binding (List Report)

```python
result = await generate_service_binding(
    service_definition={
        "name": "Z_UI_PRODUCT_O4",
        "code": "...",
        "entities": [{"view_name": "ZC_PRODUCT", "alias": "Product"}]
    },
    binding_type="odata_v4_ui",
    app_type="list_report"
)
```

### 예시 2: OData V2 Web API Binding

```python
result = await generate_service_binding(
    service_definition={
        "name": "Z_UI_PRODUCT_O4",
        "code": "...",
        "entities": [{"view_name": "ZC_PRODUCT", "alias": "Product"}]
    },
    binding_type="odata_v2_web_api",
    binding_name="Z_API_PRODUCT_O2",
    description="Product Web API V2"
)
```

## 오류 처리

### 검증 오류

```json
{
  "status": "error",
  "service_binding": {},
  "summary": {},
  "error": "Validation error: service_definition must contain 'name'"
}
```

### 생성 오류

```json
{
  "status": "error",
  "service_binding": {},
  "summary": {},
  "error": "Service binding generation failed: Invalid binding type"
}
```

## 베스트 프랙티스

1. **바인딩 타입 선택**:
   - 신규 개발: OData V4 사용
   - 레거시 호환: OData V2 사용

2. **앱 타입 선택**:
   - 검색 가능한 목록: List Report
   - 상세 단일 객체 뷰: Object Page
   - 커스텀 UI: Freestyle

3. **명명 규칙**:
   - UI 서비스: `Z_UI_<ENTITY>_O4`
   - API 서비스: `Z_API_<ENTITY>_O4`

4. **자동 생성 활용**:
   - 바인딩 이름 자동 생성 사용
   - 설명 자동 생성 사용

## 요구사항 충족

### 요구사항 13.1 ✅
- 도구 정의 및 매개변수 검증 완료
- Pydantic 모델을 사용한 입력 검증
- 바인딩 타입 및 앱 타입 검증

### 요구사항 13.2 ✅
- Service Definition을 기반으로 Service Binding 생성
- 서비스 이름 참조

### 요구사항 13.3 ✅
- 바인딩 타입 결정 (OData V2/V4)
- UI 및 Web API 바인딩 지원

### 요구사항 13.4 ✅
- Fiori Elements 앱 타입 설정
- List Report, Object Page, Freestyle 지원

### 요구사항 13.5 ✅
- 활성화 가능한 상태로 생성
- 표준 SAP 구문 준수

### 요구사항 13.6 ✅
- 구조화된 JSON 응답 반환
- 상태, 바인딩 정보, 요약, 오류 포함

## 테스트 상태

- ✅ 코드 진단: 오류 없음
- ✅ 입력 검증: Pydantic 모델로 검증
- ✅ 템플릿 렌더링: Jinja2 템플릿 사용
- ✅ Fallback 코드 생성: 수동 생성 지원
- ✅ MCP 서버 통합: 도구 등록 완료

## 다음 단계

Task 30이 완료되었습니다. 다음 작업은:

- **Task 31**: MCP 도구: generate_full_rap_program 구현
- **Task 32**: MCP 도구: validate_generated_code 구현
- **Task 33**: 코드 생성 테스트 작성 (선택 사항)
- **Task 34**: 통합 및 최종 검증

## 참고 문서

- 예시: `examples/generate_service_example.md`
- 설계: `.kiro/specs/sap-rap-pattern-analyzer/design.md`
- 요구사항: `.kiro/specs/sap-rap-pattern-analyzer/requirements.md`
