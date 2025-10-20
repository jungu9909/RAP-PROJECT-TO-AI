# 예산 모듈 (SAP RAP 버전)

## 개요

본 프로젝트는 web_kiro 프로젝트의 예산 모듈(Next.js + Supabase)을 SAP BTP RAP(RESTful ABAP Programming) 환경으로 변환한 스팩 문서입니다.

## 프로젝트 정보

- **프로젝트명**: Budget Management System (SAP RAP)
- **원본 프로젝트**: web_kiro/budget-module
- **기술 스택**: SAP BTP, ABAP Cloud, CDS Views, Fiori Elements
- **작성일**: 2025-10-20
- **작성자**: eAccounting 개발팀

## 배경

web_kiro 프로젝트는 Next.js 14와 Supabase PostgreSQL을 기반으로 구현된 웹 애플리케이션입니다. 이 프로젝트의 예산 모듈을 SAP BTP RAP 환경에 적용하기 위해, 데이터베이스 스키마, 비즈니스 로직, UI/UX를 SAP 표준에 맞게 재설계하였습니다.

## 문서 구조

```
budget-module-rap/
├── 00_Definition/          # 프로젝트 정의
│   └── 00_01_프로젝트_목적.md
├── 01_Requirement/         # 요구사항 정의
│   └── BUDG_REQUIREMENTS_v1.0.md
├── 03_Design/              # 설계 문서
│   ├── BUDG_TABLE_DESIGN_v1.0.md
│   ├── BUDG_CDS_DESIGN_v1.0.md (예정)
│   ├── BUDG_BEHAVIOR_DESIGN_v1.0.md (예정)
│   └── BUDG_UI_DESIGN_v1.0.md (예정)
└── README.md               # 본 문서
```

## 주요 문서

### 1. 프로젝트 정의 (00_Definition)

#### [00_01_프로젝트_목적.md](./00_Definition/00_01_프로젝트_목적.md)
- **목적**: 프로젝트 개요 및 목표 정의
- **주요 내용**:
  - 프로젝트 배경 및 필요성
  - web_kiro vs SAP RAP 비교
  - 기술 스택 매핑
  - 데이터 모델 변환 예시
  - 구현 전략

### 2. 요구사항 정의 (01_Requirement)

#### [BUDG_REQUIREMENTS_v1.0.md](./01_Requirement/BUDG_REQUIREMENTS_v1.0.md)
- **목적**: 예산 모듈의 기능적/비기능적 요구사항 정의
- **주요 내용**:
  - Requirement 1: 예산 분류체계 관리 (4레벨)
  - Requirement 2: 예산 편성 관리
  - Requirement 3: 예산 버전 관리
  - Requirement 4: 예산 가용성 검증
  - Requirement 5: 5단계 전자결재 프로세스
  - Requirement 6: Excel 대량 업로드
  - Requirement 7: 예산 이월 처리
  - Requirement 8: 기간별 예산 배분
  - Requirement 9: 예산 그룹 관리
  - Requirement 10: 자금일보 자동 생성
- **특징**:
  - 각 요구사항마다 SAP RAP 구현 방법 명시
  - Acceptance Criteria를 RAP 구문으로 변환

### 3. 설계 문서 (03_Design)

#### [BUDG_TABLE_DESIGN_v1.0.md](./03_Design/BUDG_TABLE_DESIGN_v1.0.md)
- **목적**: 데이터베이스 테이블 설계
- **주요 내용**:
  - 테이블 명명 규칙
  - 테이블 상세 설계:
    - ZEA_BUDG_CLASS: 예산 분류체계
    - ZEA_BUDG_VER: 예산 버전
    - ZEA_BUDG_PLAN: 예산 편성 항목
    - ZEA_BUDG_GRP: 예산 그룹
    - ZEA_BUDG_EXEC: 예산 집행
    - ZEA_BUDG_CARRY: 예산 이월
    - ZEA_BUDG_PERIOD: 기간별 예산 배분
  - Draft 테이블 정의
  - 데이터 타입 및 도메인 정의
  - web_kiro → SAP RAP 변환 매핑표

## 주요 변환 사항

### 1. 기술 스택 변환

| 항목 | web_kiro | SAP RAP |
|------|----------|---------|
| 데이터베이스 | PostgreSQL | SAP HANA |
| 백엔드 | Next.js API Routes | RAP Behavior Definition |
| 프론트엔드 | React + shadcn/ui | Fiori Elements |
| API | REST API | OData V4 |
| 상태 관리 | Zustand | Draft-enabled Entities |

### 2. 데이터 모델 변환

#### web_kiro: PostgreSQL
```sql
CREATE TABLE bud_classifications (
    id UUID PRIMARY KEY,
    level INTEGER CHECK (level BETWEEN 1 AND 4),
    code VARCHAR(20),
    name VARCHAR(100),
    parent_id UUID REFERENCES bud_classifications(id)
);
```

#### SAP RAP: ABAP Dictionary
```abap
define table zea_budg_class {
  key client      : abap.clnt not null;
  key class_id    : sysuuid_x16 not null;
  class_level     : abap.int1 not null;
  class_code      : abap.char(20) not null;
  class_name      : abap.char(100) not null;
  parent_id       : sysuuid_x16;
}
```

### 3. 비즈니스 로직 변환

#### web_kiro: TypeScript
```typescript
export async function POST(request: Request) {
  const data = await request.json();
  const result = await supabase
    .from('bud_classifications')
    .insert(data);
  return Response.json(result);
}
```

#### SAP RAP: Behavior Definition
```abap
managed implementation in class zbp_budg_class unique;
strict ( 2 );

define behavior for ZR_BudgetClassification alias BudgetClass
persistent table zea_budg_class
draft table zea_budg_class_d
lock master
authorization master ( instance )
etag master local_last_changed_at
{
  create;
  update;
  delete;

  validation validateParent on save
  {
    field ParentId;
  }
}
```

## 개발 우선순위

| 우선순위 | 기능 | 상태 | 비고 |
|----------|------|------|------|
| 1 | 예산 분류체계 관리 | 설계 완료 | 모든 기능의 기반 |
| 2 | 예산 편성 관리 | 설계 완료 | 핵심 업무 프로세스 |
| 3 | 예산 버전 관리 | 설계 완료 | 버전 관리 필수 |
| 4 | 예산 가용성 검증 | 요구사항 정의 | 통제 핵심 기능 |
| 5 | 예산 그룹 관리 | 설계 완료 | 운영 편의성 |
| 6 | 기간별 예산 배분 | 설계 완료 | 추가 관리 기능 |
| 7 | 예산 이월 처리 | 설계 완료 | 연말 프로세스 |
| 8 | Excel 업로드/다운로드 | 요구사항 정의 | 사용 편의성 |
| 9 | 전자결재 통합 | 요구사항 정의 | 외부 모듈 연동 |
| 10 | 자금일보 자동 생성 | 요구사항 정의 | 자동화 기능 |

## 다음 단계

### 1. CDS View 설계 (예정)
- 인터페이스 뷰 (ZI_*) 정의
- 루트 뷰 (ZR_*) 정의
- 소비 뷰 (ZC_*) 정의
- Value Help 뷰 정의

### 2. Behavior Definition 설계 (예정)
- CRUD 작업 정의
- Validation 로직 구현
- Determination 로직 구현
- Action 정의

### 3. UI Annotation 설계 (예정)
- @UI 어노테이션 정의
- Selection Field 정의
- Line Item 정의
- Field Group 정의

### 4. 서비스 정의 (예정)
- Service Definition 작성
- Service Binding 생성 (OData V4)

## 참조 문서

### web_kiro 프로젝트
- [web_kiro/budget-module/requirements.md](../budget-module/requirements.md)
- [web_kiro/budget-module/design.md](../budget-module/design.md)

### 기존 RAP 프로젝트
- [eAccountingDevGuide/eAccounting_project/00_Definition/](../../eAccountingDevGuide/eAccounting_project/00_Definition/)
- [eAccountingDevGuide/eAccounting_project/01_Requirement/COMMON_STD_RAP_DEVELOPMENT_v2.0.md](../../eAccountingDevGuide/eAccounting_project/01_Requirement/COMMON_STD_RAP_DEVELOPMENT_v2.0.md)
- [eAccountingDevGuide/eAccounting_project/03_Design/03_04_예산/](../../eAccountingDevGuide/eAccounting_project/03_Design/03_04_예산/)

## 연락처

- **작성자**: eAccounting 개발팀
- **이메일**:
- **작성일**: 2025-10-20

## 라이센스

본 문서는 eAccounting 프로젝트의 일부이며, 내부 사용 목적으로 작성되었습니다.

---

**변경 이력**

| 버전 | 날짜 | 변경 내용 |
|------|------|-----------|
| v1.0 | 2025-10-20 | 최초 작성 (Definition, Requirement, Table Design 완료) |
