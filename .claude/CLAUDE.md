# SAP RAP Budget 프로젝트 Memory

## 프로젝트 개요
SAP BTP ABAP Environment 기반의 RAP(RESTful ABAP Programming) 예산 관리 시스템 개발 프로젝트

---

## 최근 작업 이력
<!-- 최근 3일간의 작업 로그를 자동으로 참조 -->
@.specstory/2025-10/2025-10-23.md

---

## 프로젝트 가이드라인
@.kiro/steering/sap-rap-core.md
@.kiro/steering/sap-rap-patterns.md

---

## 코딩 규칙

### ABAP 명명 규칙
- **테이블**: `Z` + 도메인 + 일련번호 (예: `ZBUDG001`)
- **CDS View**:
  - Interface View: `ZI_` + 엔티티명 (예: `ZI_BUDGET_001`)
  - Root View: `ZR_` + 엔티티명 (예: `ZR_BUDGET_001`)
  - Consumption View: `ZC_` + 엔티티명 (예: `ZC_BUDGET_001`)
  - Value Help: `ZI_` + 엔티티명 + `_VH` (예: `ZI_COMPANY_VH`)
- **Behavior Definition**: CDS View와 동일한 이름
- **Metadata Extension**: `ZC_` + 엔티티명 + `_ME` (예: `ZC_BUDGET_001_ME`)

### 들여쓰기 및 포맷
- 2칸 공백 사용
- CDS View는 계층 구조 명확히 표시
- 주석은 한국어로 작성

---

## 아키텍처 패턴

### 3-Layer RAP Architecture
1. **Interface View (ZI_*)**: 데이터베이스 테이블과 1:1 매핑
2. **Root/Restricted View (ZR_*)**: 비즈니스 로직 및 권한 제어
3. **Consumption View (ZC_*)**: Fiori UI에 노출되는 최종 View

### Managed RAP with Draft
- Draft 기능 활용한 사용자 친화적 편집 환경
- Optimistic Lock (ETag) 사용
- Early/Late Numbering 패턴 적용

---

## 작업 프로세스

### 문서 구조
모든 모듈은 다음 3종 세트로 구성:
- `requirements.md` - 요구사항 정의
- `design.md` - 상세 설계
- `tasks.md` - 구현 작업 목록

### 작업 완료 시
- `IMPROVEMENTS.md` 또는 `TASK_COMPLETION_SUMMARY.md`에 개선 사항 기록
- `.specstory/YYYY-MM/YYYY-MM-DD.md`에 일일 작업 로그 작성

### 이력 관리
- **일일 로그**: `.specstory/YYYY-MM/YYYY-MM-DD.md`
- **임시 메모**: `.kiro/specs/note.md` (메모장 용도)
- **Git 커밋**: `[모듈명] 타입: 내용` 형식, 한국어 사용

---

## Skills 활용 가이드

### SAP RAP 전용 Skills
프로젝트에서 사용 가능한 Skills:

1. **sap-cds-generator**: CDS View 생성 (Interface, Root, Consumption)
2. **sap-behavior-impl**: Behavior Definition 및 구현 (Validation, Determination, Action)
3. **sap-eml-operations**: EML(Entity Manipulation Language) CRUD 작업
4. **sap-fiori-annotations**: 고급 UI 어노테이션 (Chart, Criticality, Value Help 등)
5. **sap-korean-labels**: 한국어 라벨 및 UI 어노테이션
6. **sap-metadata-extension**: Metadata Extension 생성
7. **sap-odata-streams**: 파일 업로드/다운로드 (LOB 처리)
8. **sap-rap-advanced**: Late Numbering, Side Effects, Virtual Elements 등
9. **sap-test-generator**: ABAP Unit Test 생성

### Superpowers Plugin Skills
- `/superpowers:write-plan` - 상세 구현 계획 작성
- `/superpowers:execute-plan` - 계획 실행 및 배치 처리
- `superpowers:requesting-code-review` - 코드 리뷰 요청
- `superpowers:verification-before-completion` - 완료 전 검증
- `superpowers:test-driven-development` - TDD 방식 개발

---

## 자주 사용하는 명령어

### Git 워크플로우
```bash
git status
git add .
git commit -m "[모듈명] feat: 기능 설명"
git push
```

### Skills 호출
```markdown
Skill(sap-cds-generator)
Skill(sap-behavior-impl)
Skill(sap-korean-labels)
```

### 슬래시 커맨드
```bash
/superpowers:write-plan
/superpowers:execute-plan
/memory
/init
```

---

## 디렉토리 구조

```
D:\workspace\saprap\sap_rap_mcp\
├── .claude/
│   ├── CLAUDE.md              # 이 파일
│   ├── settings.local.json    # 로컬 설정
│   └── skills/                # 프로젝트 Skills
├── .kiro/
│   ├── specs/                 # 설계 문서
│   │   ├── note.md            # 임시 메모장
│   │   ├── budget/            # 모듈별 설계
│   │   │   ├── common-module-rap/
│   │   │   ├── budget-module-rap/
│   │   │   ├── organization-module-rap/
│   │   │   └── ...
│   │   └── fiori_element_type.md
│   └── steering/              # 가이드라인
│       ├── sap-rap-core.md
│       └── sap-rap-patterns.md
├── .specstory/                # 작업 이력
│   ├── README.md
│   ├── TEMPLATE.md
│   └── 2025-10/
│       └── 2025-10-23.md
└── src/                       # ABAP 소스 (ADT 프로젝트)
```

---

## 작업 스타일 선호

### 언어
- 설명 및 커뮤니케이션: 한국어
- 코드 주석: 한국어
- Git 커밋 메시지: 한국어
- UI 라벨: 한국어 (영어 병기 가능)

### 작업 방식
- 작업 시작 전 항상 `TodoWrite` 도구 사용하여 진행 상황 추적
- 복잡한 작업은 `/superpowers:write-plan`으로 계획 수립 후 진행
- 주요 기능 완료 시 `superpowers:requesting-code-review` 호출
- 모든 변경사항은 Git 커밋 전 검증

### 품질 기준
- 모든 CDS View는 3-Layer Architecture 준수
- Behavior Definition에는 적절한 Validation 포함
- UI 어노테이션으로 사용자 경험 향상
- 한국어 라벨로 접근성 개선

---

## Value Help 설계 원칙
@.kiro/specs/budget/common-module-rap/value-help-design.md

---

## Fiori Element Type 가이드
@.kiro/specs/fiori_element_type.md

---

## 메모
- 이 파일은 Claude가 세션 시작 시 자동으로 로드
- 프로젝트 진행에 따라 지속적으로 업데이트
- 팀원과 Git을 통해 공유
