# 권한 모듈 스펙

## 📋 개요

권한 모듈은 예산관리시스템의 핵심 보안 계층으로, RBAC(Role-Based Access Control) 기반의 세분화된 권한 관리와 SOD(Separation of Duties) 자동 검증을 제공합니다.

### 주요 기능

- ✅ 13개 표준 역할 기반 권한 관리
- ✅ 실시간 권한 검증 (50ms 이내)
- ✅ SOD 자동 검증 및 위반 방지
- ✅ 완전한 감사 추적 (Audit Trail)
- ✅ 조직 범위 기반 접근 제어
- ✅ 모듈 간 원활한 연동

## 📁 문서 구조

```
.kiro/specs/authority-module/
├── README.md              # 이 파일
├── requirements.md        # 요구사항 문서
├── design.md             # 설계 문서
└── tasks.md              # 구현 태스크
```

## 🎯 13개 표준 역할

### 조회 및 기본 역할

1. **SEC_VIEWER**: 전사/부서 예산·실적 조회 전용
2. **BUD_PREPARER**: 편성·조정 작성
3. **BUD_CONTROLLER**: 통제정책 운영·예외 승인 제안

### 결재 역할

4. **APPR_LINE_MANAGER**: 품의/결의 1차 결재
5. **APPR_EXECUTIVE**: 초과·특례 승인
6. **HR_TRAVEL_APPR**: 여비/내부직원 결재 전용

### 전문 관리 역할

7. **VCH_ACCOUNTANT**: 결의→전표화, 정산
8. **CRD_ADMIN**: 카드 수신·매핑 품질 관리
9. **TAX_EINV_ADMIN**: 증빙 수신·매핑·중복 검증

### 시스템 관리 역할

10. **ORG_ADMIN**: 조직 트리/역할 부여
11. **SEC_ADMIN**: 역할·권한 정책 운영
12. **AUDITOR**: 읽기 전용+추적 로그
13. **PM_PROJECT**: 프로젝트 단위 예산·집행 관리

## 🔒 SOD (Separation of Duties) 매트릭스

### 필수 분리 (동시 부여 불가)

- **BUD_PREPARER** ↔ **APPR_LINE_MANAGER**, **APPR_EXECUTIVE**
- **VCH_ACCOUNTANT** ↔ **SEC_ADMIN**
- **CRD_ADMIN** ↔ **VCH_ACCOUNTANT**
- **ORG_ADMIN** ↔ **SEC_ADMIN**
- **APPR_LINE_MANAGER** ↔ **APPR_EXECUTIVE**

### 경고 조합 (승인 필요)

- **SEC_VIEWER** + **BUD_PREPARER**
- **PM_PROJECT** + **BUD_PREPARER**

## 🏗️ 기술 스택

### Frontend

- **Next.js 14** (App Router)
- **shadcn/ui** + TailwindCSS
- **TanStack Query** + Zustand
- **React Hook Form** + Zod
- **TypeScript**

### Backend

- **Supabase** (PostgreSQL + Auth)
- **Row Level Security (RLS)**
- **Next.js API Routes**
- **Redis** (캐싱)

### 보안

- **RBAC** (Role-Based Access Control)
- **SOD** (Separation of Duties)
- **동적 권한 검증** (50ms 이내)
- **완전한 감사 추적**

## 📊 개발 로드맵

### Phase 1: 기반 인프라 (1주)

- [x] 문서화 완료
- [ ] 데이터베이스 스키마 설계
- [ ] 13개 표준 역할 정의
- [ ] SOD 매트릭스 구현
- [ ] 타입 및 스키마 정의

### Phase 2: 핵심 권한 검증 (2주)

- [ ] Permission Verification Engine
- [ ] SOD Validation Engine
- [ ] Audit Logging Engine
- [ ] 실시간/배치 권한 검증 API

### Phase 3: 사용자 및 역할 관리 (1.5주)

- [ ] 사용자 권한 관리 API
- [ ] 역할 관리 API
- [ ] 권한 매트릭스 관리 API

### Phase 4: Frontend 컴포넌트 (1.5주)

- [ ] 사용자 권한 관리 UI
- [ ] 역할 관리 UI
- [ ] 권한 정의 UI
- [ ] 감사 및 모니터링 UI
- [ ] 권한 가드 컴포넌트

### Phase 5: 모듈 연동 (1주)

- [ ] 조직 모듈 연동
- [ ] 공통 모듈 연동
- [ ] 예산 모듈 연동
- [ ] 결재 모듈 연동

### Phase 6: 테스트 및 최적화 (1주)

- [ ] 단위 테스트
- [ ] 통합 테스트
- [ ] 성능 테스트
- [ ] 보안 테스트
- [ ] 문서화

**총 예상 기간:** 7주

## 🚀 빠른 시작

### 1. 요구사항 검토

```bash
# requirements.md 읽기
cat .kiro/specs/authority-module/requirements.md
```

**주요 확인 사항:**

- 10개 기능 요구사항 (FR-AUTH-001 ~ FR-AUTH-010)
- 13개 표준 역할 정의
- SOD 매트릭스
- 성능 요구사항 (50ms 이내)

### 2. 설계 문서 검토

```bash
# design.md 읽기
cat .kiro/specs/authority-module/design.md
```

**주요 확인 사항:**

- 시스템 아키텍처
- 데이터베이스 설계 (ER 다이어그램)
- API 설계
- 보안 설계 (SOD, 권한 검증 플로우)
- 성능 최적화 (캐싱 전략)

### 3. 태스크 확인

```bash
# tasks.md 읽기
cat .kiro/specs/authority-module/tasks.md
```

**주요 확인 사항:**

- 6개 Phase, 24개 주요 태스크
- 각 태스크별 요구사항 매핑
- 예상 개발 기간

### 4. 개발 시작

#### Phase 1부터 순차적으로 진행:

```bash
# 1. 데이터베이스 마이그레이션 생성
supabase migration new create_authority_tables

# 2. 스키마 작성 (design.md 참조)
# 3. 마이그레이션 실행
supabase db push

# 4. 타입 정의 생성
mkdir -p lib/types
touch lib/types/authority.ts

# 5. 스키마 정의 생성
mkdir -p lib/schemas
touch lib/schemas/authority.ts
```

## 📖 문서 사용 가이드

### AI 개발 워크플로우

#### 1. 새 기능 개발 시

```markdown
AI에게 다음과 같이 요청:

"requirements.md, design.md를 참조하여
[기능명] 모듈을 완전히 구현해주세요.
tasks.md의 해당 태스크를 완료로 표시하세요."
```

#### 2. 모듈 연동 개발 시

```markdown
"authority-module과 organization-module의 requirements.md를 참조하여
조직 범위 기반 권한 제어를 구현해주세요.
SOD 분리 원칙이 적용되도록 설계하세요."
```

#### 3. 보안 강화 개발 시

```markdown
"requirements.md의 보안 요구사항을 기반으로
현재 권한 시스템을 검증하고 보안 취약점을 개선하세요."
```

## 🔗 모듈 연동

### 조직 모듈

- **조직 범위 제한**: 사용자별 접근 가능한 조직 범위 설정
- **부서장 권한**: 부서 관리자 자동 권한 부여
- **조직 변경 승인**: 조직 구조 변경 시 권한 기반 승인
- **PII 접근 제어**: 개인정보 접근 권한 관리

### 공통 모듈

- **공통코드**: 역할 유형, 권한 카테고리 코드 관리
- **시스템설정**: 권한 정책 설정
- **로그관리**: 권한 감사 로그 통합 저장
- **파일관리**: 권한 매트릭스 Excel 업로드/다운로드

### 예산 모듈

- **예산 편성 권한**: BUD_PREPARER 역할 검증
- **예산 승인 권한**: APPR\_\* 역할 검증
- **예산 조회 범위**: 조직 범위 기반 제한

### 결재 모듈

- **결재 권한**: APPR\_\* 역할 검증
- **승인 라인**: 권한 기반 승인 라인 구성
- **SOD 분리**: 작성자와 승인자 분리

## 📊 성능 목표

| 지표           | 목표      | 측정 방법      |
| -------------- | --------- | -------------- |
| 권한 검증 시간 | < 50ms    | 평균 응답 시간 |
| 배치 검증 시간 | < 200ms   | P95 응답 시간  |
| 동시 권한 검증 | 10,000/초 | 부하 테스트    |
| 캐시 히트율    | > 80%     | 모니터링       |
| 시스템 가용성  | 99.9%     | SLA            |

## 🛡️ 보안 체크리스트

- [ ] 13개 표준 역할 정의 완료
- [ ] SOD 매트릭스 구현 완료
- [ ] 자동 SOD 검증 동작
- [ ] 권한 변경 승인 프로세스
- [ ] 실시간 권한 모니터링
- [ ] 감사 로그 완전성 보장
- [ ] PII 데이터 마스킹
- [ ] 이상 접근 탐지

## 📞 참조 문서

### 내부 문서

- [요구사항 문서](./requirements.md)
- [설계 문서](./design.md)
- [태스크 문서](./tasks.md)

### 외부 참조

- [조직 모듈 스펙](../organization-module/README.md)
- [공통 모듈 문서](../../docs/Common/README.md)
- [권한 모듈 원본 설계](../../docs/Authority/README.md)

## 🤝 기여 가이드

### 태스크 진행 시

1. tasks.md에서 태스크 선택
2. 태스크 상태를 "진행 중"으로 변경
3. requirements.md와 design.md 참조하여 구현
4. 테스트 작성 및 실행
5. 태스크 상태를 "완료"로 변경
6. 다음 태스크 진행

### 코드 리뷰 체크리스트

- [ ] 요구사항 충족 확인
- [ ] 설계 문서 준수 확인
- [ ] 타입 안정성 확보
- [ ] 테스트 커버리지 > 80%
- [ ] 성능 목표 달성
- [ ] 보안 검증 통과
- [ ] 문서 업데이트

## 📝 변경 이력

| 버전  | 날짜       | 변경 내용      | 작성자            |
| ----- | ---------- | -------------- | ----------------- |
| 1.0.0 | 2024-01-14 | 초기 스펙 생성 | Kiro AI Assistant |

---

**작성일:** 2024-01-14  
**작성자:** Kiro AI Assistant  
**버전:** 1.0.0  
**상태:** 문서화 완료, 개발 대기  
**참조:** docs/Authority/README.md, CORE_CONTEXT.md, REQUIREMENTS_MAP.md, TECH_SPECS.md
