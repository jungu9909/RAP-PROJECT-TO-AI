# 구현 로드맵 (Implementation Roadmap)

**최종 업데이트:** 2025-01-16  
**작성자:** Kiro AI Assistant

## 📋 개요

본 문서는 예산관리시스템의 12개 모듈을 유기적으로 동작시키기 위한 구현 순서를 정의합니다.
모듈 간 의존성을 고려하여 Phase별로 구현 순서를 제시하며, 각 Phase 내에서도 Task 실행 순서를 명시합니다.

## 🎯 구현 원칙

1. **의존성 우선 (Dependency First)**: 다른 모듈이 의존하는 모듈을 먼저 구현
2. **기반 모듈 우선 (Foundation First)**: 공통 기능을 제공하는 모듈을 먼저 구현
3. **점진적 통합 (Incremental Integration)**: 각 Phase마다 통합 테스트 수행
4. **비즈니스 가치 우선 (Business Value First)**: 핵심 비즈니스 기능을 우선 구현

## 📊 모듈 의존성 레벨

```
Level 0 (기반): Common Module, Log Module
Level 1 (마스터): Master Data Module, Authority Module, Organization Module
Level 2 (비즈니스): Budget Module
Level 3 (워크플로우): Approval Module
Level 4 (연동): Journal Module
Level 5 (분석): Dashboard Module
```

## 🚀 Phase별 구현 계획

### Phase 0: 환경 설정 및 기반 구축 (1-2주)

**목표:** 개발 환경 설정 및 공통 인프라 구축

**작업 항목:**

1. Supabase 프로젝트 설정
2. Next.js 프로젝트 구조 설정
3. 인증 시스템 구축 (Supabase Auth)
4. 기본 라우팅 및 레이아웃 구성

---

### Phase 1: 공통 모듈 구현 (2-3주)

**목표:** 모든 모듈이 사용할 공통 기능 구현

#### 1.1 Common Module - 기본 기능 (1주)

**우선순위:** 🔴 최우선

**Task 실행 순서:**

```
Common Module Tasks (순서대로):
1. ✅ Task 1: 데이터베이스 스키마 설계 및 마이그레이션
   - 공통코드 테이블 (COM_CODE)
   - 시스템 설정 테이블 (COM_SETTING)
   - 첨부파일 테이블 (COM_ATTACHMENT)
   - 로그 테이블 (COM_LOG)

2. ✅ Task 2: 공통코드 관리 API 구현
   - GET /api/common/codes
   - POST /api/common/codes
   - PUT /api/common/codes/:id
   - DELETE /api/common/codes/:id

3. ✅ Task 3: 시스템 설정 관리 API 구현
   - GET /api/common/settings
   - PUT /api/common/settings/:key

4. ✅ Task 4: 공통 템플릿 컴포넌트 구현
   - BasePage 템플릿
   - BaseTable 템플릿
   - BasePageWithTree 템플릿
   - TableFilterBar 컴포넌트

5. 🔄 Task 5: 첨부파일 관리 구현
   - Supabase Storage 설정
   - 파일 업로드 API
   - 파일 다운로드 API
   - 드래그앤드롭 UI

6. 🔄 Task 6: 통합 로그 시스템 구현
   - 로그 기록 API
   - 로그 조회 API
   - 로그 필터링 및 검색
```

**완료 기준:**

- ✅ 공통코드 CRUD 동작
- ✅ 시스템 설정 조회/수정 동작
- ✅ BasePage 템플릿으로 샘플 페이지 생성 가능
- 🔄 파일 업로드/다운로드 동작
- 🔄 로그 기록 및 조회 동작

**의존 모듈:** 없음 (독립 실행 가능)

---

#### 1.2 Log Module - 로그 관리 (0.5주)

**우선순위:** 🟡 중간

**Task 실행 순서:**

```
Log Module Tasks:
1. ✅ Common Module의 통합 로그 시스템 활용
2. 🔄 로그 조회 페이지 구현 (BasePage 템플릿 사용)
3. 🔄 로그 필터링 UI 구현
```

**완료 기준:**

- 🔄 로그 조회 페이지 동작
- 🔄 로그 레벨별 필터링 동작

**의존 모듈:** Common Module (Task 6)

---

### Phase 2: 마스터 데이터 및 권한 모듈 (3-4주)

**목표:** SAP 연동 및 권한 관리 기반 구축

#### 2.1 Master Data Module - SAP 연동 (2주)

**우선순위:** 🔴 최우선

**Task 실행 순서:**

```
Master Data Module Tasks (순서대로):
1. ✅ Task 1: 데이터베이스 스키마 및 마이그레이션
   - company_codes, cost_centers, gl_accounts, profit_centers, wbs_elements

2. ✅ Task 2: 데이터 모델 및 타입 정의
   - TypeScript 인터페이스
   - Zod 스키마

3. ✅ Task 3: SAP OData 클라이언트 구현
   - 3.1 SAP 연결 및 인증
   - 3.2 OData 쿼리 빌더
   - 3.3 재시도 및 에러 핸들링

4. ✅ Task 4: 마스터 데이터 서비스 레이어
   - 4.1 회사코드 동기화
   - 4.2 코스트센터 동기화
   - 4.3 GL계정 동기화
   - 4.4 프로핏센터 동기화
   - 4.5 WBS 계층구조 동기화

5. ✅ Task 5: API Routes 구현
   - 5.1 회사코드 API
   - 5.2 코스트센터 API
   - 5.3 GL계정 API
   - 5.4 프로핏센터 API
   - 5.5 WBS 계층구조 API

6. ✅ Task 6: Custom Hooks 구현
   - 6.1 useCompanyCodes
   - 6.2 useCostCenters
   - 6.3 useGlAccounts
   - 6.4 useProfitCenters
   - 6.5 useMasterDataSync

7. ✅ Task 7: BasePage 템플릿 컴포넌트
   - 7.1 BasePage 구조
   - 7.2 필터링 및 검색 UI
   - 7.3 동기화 섹션 UI
   - 7.4 무한 스크롤 통합

8. ✅ Task 8: 개별 페이지 컴포넌트
   - 8.1 회사코드 페이지
   - 8.2 코스트센터 페이지
   - 8.3 GL계정 페이지
   - 8.4 프로핏센터 페이지
   - 8.5 WBS 계층구조 페이지

9. 🔄 Task 9: ValueHelp 팝업 컴포넌트 ⭐ 중요!
   - 9.1 기본 구조
   - 9.2 데이터 로딩
   - 9.3 선택 처리

10. 🔄 Task 10: 마스터 데이터 대시보드
    - 10.1 대시보드 레이아웃
    - 10.2 전체 동기화 기능
    - 10.3 네비게이션
```

**완료 기준:**

- ✅ SAP 데이터 동기화 동작
- ✅ 5개 엔티티 조회 페이지 동작
- 🔄 ValueHelp 팝업 동작 ⭐
- 🔄 마스터 데이터 대시보드 동작

**의존 모듈:** Common Module (Task 4 - BasePage 템플릿)

**중요:** Task 9 (ValueHelp)는 Budget Module에서 필수로 사용되므로 반드시 완료 필요!

---

#### 2.2 Authority Module - 권한 관리 (1주)

**우선순위:** 🔴 최우선

**Task 실행 순서:**

```
Authority Module Tasks:
1. 데이터베이스 스키마 (역할, 권한, 메뉴)
2. 역할 관리 API
3. 권한 관리 API
4. 메뉴 관리 API
5. 권한 검증 미들웨어
6. 결재선 정책 API ⭐ (Approval Module에서 사용)
```

**완료 기준:**

- 역할 기반 접근 제어 (RBAC) 동작
- 메뉴 권한 검증 동작
- 결재선 정책 조회 API 동작 ⭐

**의존 모듈:** Common Module

---

#### 2.3 Organization Module - 조직 관리 (1주)

**우선순위:** 🔴 최우선

**Task 실행 순서:**

```
Organization Module Tasks:
1. 데이터베이스 스키마 (회사, 부서, 직원)
2. 조직 계층 구조 API
3. 직원 관리 API
4. 조직도 시각화 컴포넌트
5. SAP 조직 데이터 동기화
```

**완료 기준:**

- 조직 계층 조회 동작
- 직원 정보 조회 동작
- 조직도 표시 동작

**의존 모듈:** Common Module, Master Data Module (SAP 연동)

---

### Phase 3: 예산 모듈 구현 (3-4주)

**목표:** 예산 편성 및 관리 핵심 기능 구현

#### 3.1 Budget Module - 예산 관리 (3-4주)

**우선순위:** 🔴 최우선

**Task 실행 순서:**

```
Budget Module Tasks (순서대로):
1. 🔄 Task 1: 데이터베이스 스키마
   - 예산 분류체계 (4레벨)
   - 예산 편성 데이터
   - 예산 버전
   - 예산 예약/확정

2. 🔄 Task 2: 예산 분류체계 관리
   - 2.1 분류체계 CRUD API
   - 2.2 계층 구조 관리
   - 2.3 GL계정 연계 ⭐ (Master Data Module 필요)
   - 2.4 분류체계 페이지 (BasePageWithTree 사용)

3. 🔄 Task 3: 예산 편성 관리
   - 3.1 SAP 데이터 동기화 ⭐ (Master Data Module 필요)
   - 3.2 예산 편성 CRUD API
   - 3.3 예산 편성 페이지
   - 3.4 ValueHelp 통합 ⭐ (Master Data Module Task 9 필요)

4. 🔄 Task 4: 예산 가용성 검증 API ⭐ 중요!
   - 4.1 가용성 계산 로직
   - 4.2 POST /api/budget/availability
   - 4.3 성능 최적화 (500ms 이내)

5. 🔄 Task 5: 예산 예약/확정 API ⭐ 중요!
   - 5.1 POST /api/budget/reservations
   - 5.2 POST /api/budget/executions
   - 5.3 DELETE /api/budget/reservations/:id

6. 🔄 Task 6: Excel 업로드/다운로드
   - 6.1 Excel 템플릿 생성
   - 6.2 Excel 업로드 처리
   - 6.3 Excel 다운로드

7. 🔄 Task 7: 예산 버전 관리
   - 7.1 버전 생성/조회
   - 7.2 버전 제출
   - 7.3 버전 비교
```

**완료 기준:**

- 🔄 예산 분류체계 4레벨 관리 동작
- 🔄 예산 편성 데이터 CRUD 동작
- 🔄 예산 가용성 검증 API 동작 ⭐
- 🔄 예산 예약/확정 API 동작 ⭐
- 🔄 Excel 업로드/다운로드 동작

**의존 모듈:**

- Common Module (BasePage, Excel 처리)
- Master Data Module (Task 9 - ValueHelp) ⭐ 필수
- Master Data Module (회사코드, 코스트센터, GL계정)

**중요:** Task 4, 5는 Approval Module에서 필수로 사용!

---

### Phase 4: 전자결재 모듈 구현 (4-5주)

**목표:** 결재 워크플로우 및 예산 통제 구현

#### 4.1 Approval Module - 전자결재 (4-5주)

**우선순위:** 🔴 최우선

**Task 실행 순서:**

```
Approval Module Tasks (순서대로):
1. 🔄 Task 1: 데이터베이스 스키마
   - 결재 문서 헤더/라인
   - 결재선
   - 결재 이력
   - 문서 템플릿

2. 🔄 Task 2: 문서 작성 및 관리
   - 2.1 17종 문서 템플릿 정의
   - 2.2 문서 작성 API
   - 2.3 문서 작성 페이지
   - 2.4 첨부파일 통합 (Common Module)

3. 🔄 Task 3: 상태머신 구현
   - 3.1 상태 전환 로직
   - 3.2 상태 검증
   - 3.3 이력 기록

4. 🔄 Task 4: 결재선 자동 산출 ⭐
   - 4.1 결재선 정책 조회 (Authority Module)
   - 4.2 조직 계층 조회 (Organization Module)
   - 4.3 결재선 생성 로직
   - 4.4 대리자 자동 지정

5. 🔄 Task 5: 예산 가용성 검증 연동 ⭐
   - 5.1 Budget Module API 호출
   - 5.2 예산 부족 시 처리
   - 5.3 상위 결재자 추가

6. 🔄 Task 6: 결재 처리
   - 6.1 결재 대기함 조회
   - 6.2 승인/반려 처리
   - 6.3 알림 발송

7. 🔄 Task 7: 예산 예약/확정 연동 ⭐
   - 7.1 승인 시 예산 예약 (Budget Module)
   - 7.2 집행지시 시 예산 확정 (Budget Module)
   - 7.3 반려 시 예약 취소

8. 🔄 Task 8: 품의→결의 전환
   - 8.1 전환 로직
   - 8.2 예약액 이관
   - 8.3 문서 링크

9. 🔄 Task 9: 집행지시 생성
   - 9.1 집행지시 API
   - 9.2 전표 생성 요청 (Journal Module)
   - 9.3 집행 완료 처리
```

**완료 기준:**

- 🔄 17종 문서 작성 동작
- 🔄 결재선 자동 산출 동작
- 🔄 예산 가용성 검증 연동 동작 ⭐
- 🔄 결재 처리 동작
- 🔄 예산 예약/확정 연동 동작 ⭐
- 🔄 품의→결의 전환 동작

**의존 모듈:**

- Common Module (첨부파일, 로그)
- Budget Module (Task 4, 5 - 예산 API) ⭐ 필수
- Authority Module (결재선 정책)
- Organization Module (조직 계층)

---

### Phase 5: 전표 모듈 구현 (2-3주)

**목표:** 회계 전표 생성 및 관리

#### 5.1 Journal Module - 전표 관리 (2-3주)

**우선순위:** 🟡 중간

**Task 실행 순서:**

```
Journal Module Tasks:
1. 🔄 데이터베이스 스키마 (전표 헤더/라인)
2. 🔄 전표 생성 API ⭐
   - POST /api/voucher/requests
   - Approval Module에서 호출
3. 🔄 전표 조회 API
4. 🔄 전표 관리 페이지
5. 🔄 Excel 업로드/다운로드
```

**완료 기준:**

- 🔄 전표 생성 API 동작 ⭐
- 🔄 전표 조회 페이지 동작
- 🔄 Excel 업로드/다운로드 동작

**의존 모듈:**

- Common Module
- Approval Module (집행지시)

---

### Phase 6: 대시보드 모듈 구현 (3-4주)

**목표:** 데이터 시각화 및 분석 기능

#### 6.1 Dashboard Module - 대시보드 (3-4주)

**우선순위:** 🟢 낮음 (마지막)

**Task 실행 순서:**

```
Dashboard Module Tasks (순서대로):
1. 🔄 Task 1: KPI 카드 시스템
   - 1.1 KPI 계산 로직
   - 1.2 KPI 카드 컴포넌트
   - 1.3 Budget/Approval Module 데이터 조회

2. 🔄 Task 2: 차트 시각화
   - 2.1 Recharts 통합
   - 2.2 파이/라인/막대 차트
   - 2.3 복합 차트

3. 🔄 Task 3: 개인 담당자 대시보드
   - 3.1 예산 집행률 (Budget Module)
   - 3.2 승인 대기 건수 (Approval Module)
   - 3.3 가용 잔액 (Budget Module)

4. 🔄 Task 4: 부서별 대시보드
   - 4.1 부서 예산 현황
   - 4.2 Drill-down 분석
   - 4.3 전월 대비 추세

5. 🔄 Task 5: 경영층 대시보드
   - 5.1 전사 예산 집행률
   - 5.2 자금일보 (Budget Module)
   - 5.3 Variance 분석
   - 5.4 TOP5 랭킹

6. 🔄 Task 6: 실시간 알림
   - 6.1 Supabase Realtime 통합
   - 6.2 알림 위젯
   - 6.3 알림 처리
```

**완료 기준:**

- 🔄 KPI 카드 표시 동작
- 🔄 차트 시각화 동작
- 🔄 3개 대시보드 동작
- 🔄 실시간 알림 동작

**의존 모듈:**

- Common Module
- Budget Module (예산 데이터)
- Approval Module (결재 데이터)
- Authority Module (권한 검증)

---

## 📅 전체 일정 요약

| Phase | 모듈                                 | 기간  | 의존성                              | 상태                            |
| ----- | ------------------------------------ | ----- | ----------------------------------- | ------------------------------- |
| 0     | 환경 설정                            | 1-2주 | 없음                                | ✅                              |
| 1     | Common, Log                          | 2-3주 | 없음                                | ⚠️ 70%                          |
| 2     | Master Data, Authority, Organization | 3-4주 | Common                              | ⚠️ 70% (Master), 🔄 (Auth, Org) |
| 3     | Budget                               | 3-4주 | Common, Master Data                 | 🔄 30%                          |
| 4     | Approval                             | 4-5주 | Common, Budget, Authority, Org      | 🔄 0%                           |
| 5     | Journal                              | 2-3주 | Common, Approval                    | 🔄 0%                           |
| 6     | Dashboard                            | 3-4주 | Common, Budget, Approval, Authority | 🔄 0%                           |

**총 예상 기간:** 18-25주 (약 4.5-6개월)

---

## 🎯 크리티컬 패스 (Critical Path)

시스템이 유기적으로 동작하기 위한 최소 구현 경로:

```
1. Common Module (Task 1-4) ⭐ 필수
   ↓
2. Master Data Module (Task 1-9) ⭐ 필수
   - 특히 Task 9 (ValueHelp) 필수!
   ↓
3. Budget Module (Task 1-5) ⭐ 필수
   - 특히 Task 4, 5 (예산 API) 필수!
   ↓
4. Authority Module (결재선 정책) ⭐ 필수
   ↓
5. Organization Module (조직 계층) ⭐ 필수
   ↓
6. Approval Module (Task 1-9) ⭐ 필수
   ↓
7. Journal Module (전표 생성 API) ⭐ 필수
   ↓
8. Dashboard Module (선택)
```

**최소 구현 기간:** 14-18주 (약 3.5-4.5개월)

---

## ⚠️ 주의사항 및 리스크

### 1. ValueHelp 팝업 (Master Data Module Task 9)

**리스크:** Budget Module에서 필수로 사용하므로 지연 시 전체 일정 영향

**대응:**

- Master Data Module Phase에서 Task 9를 최우선으로 완료
- Common Module에 ValueHelp 기본 구조 먼저 구현
- Budget Module 시작 전 반드시 완료 확인

### 2. 예산 API (Budget Module Task 4, 5)

**리스크:** Approval Module의 핵심 기능이므로 지연 시 결재 프로세스 구현 불가

**대응:**

- Budget Module Phase에서 Task 4, 5를 최우선으로 완료
- API 인터페이스 먼저 정의하고 Mock 데이터로 Approval Module 개발 시작
- 통합 테스트 철저히 수행

### 3. 결재선 정책 (Authority Module)

**리스크:** Approval Module의 결재선 자동 산출에 필수

**대응:**

- Authority Module에서 결재선 정책 API 우선 구현
- 기본 정책 데이터 미리 준비

### 4. 모듈 간 API 호출 성능

**리스크:** 모듈 간 API 호출이 많아 응답 시간 증가

**대응:**

- 캐싱 전략 적용 (TanStack Query)
- 배치 API 사용
- 비동기 처리 적용

---

## 📝 다음 단계

1. **Phase 1 완료:** Common Module Task 5, 6 구현
2. **Phase 2 시작:** Master Data Module Task 9 (ValueHelp) 우선 구현
3. **통합 테스트:** 각 Phase 완료 시 통합 테스트 수행
4. **문서 업데이트:** 구현 진행 상황 지속적으로 업데이트

---

**문서 관리:** Kiro AI Assistant  
**최종 검증:** 2025-01-16
