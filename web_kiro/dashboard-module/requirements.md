# Dashboard 모듈 요구사항 문서

## Introduction

Dashboard 모듈은 예산관리시스템의 분석 및 시각화 모듈로, 예산/결재/자금 데이터를 실시간으로 통합하여
사용자별 맞춤형 의사결정을 지원합니다. 개인 담당자, 부서 책임자, CFO/경영층 3개 페르소나를 위한
KPI 카드, 차트, Drill-down 분석 기능을 제공합니다.

## Requirements

### Requirement 1: 개인 담당자 대시보드

**User Story:** As a 예산 담당자, I want 내 예산 잔액과 승인 대기 현황을 한눈에 볼 수 있어야, so that 빠르게 업무를 처리할 수 있습니다.

#### Acceptance Criteria

1. WHEN 담당자가 개인 대시보드에 접근하면 THEN 시스템은 3개의 KPI 카드(예산 집행률, 승인 대기 건수, 가용 잔액)를 표시해야 한다
2. WHEN KPI 카드를 조회하면 THEN 시스템은 실시간 데이터를 표시해야 한다 (캐시 TTL 1분)
3. WHEN 담당자가 품의/결의 현황을 조회하면 THEN 시스템은 내가 작성/승인한 문서를 상태별로 표시해야 한다
4. WHEN 담당자가 예산 잔액 추세를 조회하면 THEN 시스템은 최근 6개월 추세 차트를 표시해야 한다
5. WHEN 결재 대기 알림이 발생하면 THEN 시스템은 알림 위젯에 실시간으로 표시해야 한다
6. WHEN 초과 집행 경보가 발생하면 THEN 시스템은 알림 위젯에 경고 색상으로 표시해야 한다
7. WHEN 마감 임박 알림이 발생하면 THEN 시스템은 알림 위젯에 우선순위 높게 표시해야 한다

### Requirement 2: 부서별 대시보드

**User Story:** As a 부서장, I want 부서의 예산 집행 현황과 팀별 상세 내역을 볼 수 있어야, so that 부서 예산을 효과적으로 관리할 수 있습니다.

#### Acceptance Criteria

1. WHEN 부서장이 부서 대시보드에 접근하면 THEN 시스템은 부서별 총 예산, 집행액, 잔액을 표시해야 한다
2. WHEN 부서 예산 현황을 조회하면 THEN 시스템은 파이 차트로 품의/결의 진행 단계별 분포를 표시해야 한다
3. WHEN 전월 대비 추세를 조회하면 THEN 시스템은 라인/막대 복합 차트로 예산 집행 증감을 표시해야 한다
4. WHEN 부서장이 Drill-down을 요청하면 THEN 시스템은 부서 → 팀 → 담당자 계층으로 상세 내역을 표시해야 한다
5. WHEN Drill-down 테이블을 조회하면 THEN 시스템은 상위 합계가 하위 합계의 합과 일치하도록 보장해야 한다
6. WHEN 조직 필터를 변경하면 THEN 시스템은 1초 이내에 필터링된 데이터를 표시해야 한다
7. WHEN 부서장이 권한이 없는 다른 부서를 조회하려 하면 THEN 시스템은 접근을 차단해야 한다

### Requirement 3: 경영층 대시보드

**User Story:** As a CFO, I want 전사 예산 집행 현황과 주요 지표를 볼 수 있어야, so that 경영 의사결정을 할 수 있습니다.

#### Acceptance Criteria

1. WHEN CFO가 경영층 대시보드에 접근하면 THEN 시스템은 전사/부서별 예산 집행률 TOP5를 표시해야 한다
2. WHEN 초과 집행이 발생하면 THEN 시스템은 알림 위젯에 경보를 표시하고 색상을 강조해야 한다
3. WHEN 자금일보를 조회하면 THEN 시스템은 전일 잔액, 당일 입출금, 잔액 예측을 표시해야 한다
4. WHEN Variance 분석을 조회하면 THEN 시스템은 실적 대비 계획 차트를 라인/바 복합 형태로 표시해야 한다
5. WHEN 제조 KPI를 조회하면 THEN 시스템은 LOT별 재고충당금과 제조/매출원가 추이를 표시해야 한다
6. WHEN 경영층 대시보드를 조회하면 THEN 시스템은 2초 이내에 모든 위젯을 로드해야 한다
7. WHEN 데이터가 업데이트되면 THEN 시스템은 5초 이내에 실시간으로 반영해야 한다

### Requirement 4: KPI 카드 시스템

**User Story:** As a 사용자, I want 주요 지표를 KPI 카드로 볼 수 있어야, so that 중요한 정보를 빠르게 파악할 수 있습니다.

#### Acceptance Criteria

1. WHEN KPI 카드를 표시하면 THEN 시스템은 제목, 현재 값, 전월 대비 증감률, 트렌드 아이콘을 표시해야 한다
2. WHEN 증감률이 양수이면 THEN 시스템은 상승 아이콘과 녹색 색상을 표시해야 한다
3. WHEN 증감률이 음수이면 THEN 시스템은 하락 아이콘과 빨간색 색상을 표시해야 한다
4. WHEN KPI 카드를 클릭하면 THEN 시스템은 상세 페이지로 이동해야 한다
5. WHEN KPI 데이터가 로딩 중이면 THEN 시스템은 스켈레톤 UI를 표시해야 한다
6. WHEN KPI 데이터 조회가 실패하면 THEN 시스템은 에러 메시지를 표시해야 한다

### Requirement 5: 차트 시각화

**User Story:** As a 사용자, I want 데이터를 차트로 시각화할 수 있어야, so that 트렌드와 패턴을 쉽게 이해할 수 있습니다.

#### Acceptance Criteria

1. WHEN 파이 차트를 표시하면 THEN 시스템은 Recharts 라이브러리를 사용하여 렌더링해야 한다
2. WHEN 라인 차트를 표시하면 THEN 시스템은 시간 축과 값 축을 명확히 표시해야 한다
3. WHEN 막대 차트를 표시하면 THEN 시스템은 각 막대에 값을 레이블로 표시해야 한다
4. WHEN 복합 차트를 표시하면 THEN 시스템은 라인과 막대를 동시에 표시해야 한다
5. WHEN 차트에 마우스를 올리면 THEN 시스템은 툴팁으로 상세 정보를 표시해야 한다
6. WHEN 차트 범례를 클릭하면 THEN 시스템은 해당 데이터 시리즈를 토글해야 한다
7. WHEN 차트 데이터가 없으면 THEN 시스템은 "데이터 없음" 메시지를 표시해야 한다

### Requirement 6: Drill-down 분석

**User Story:** As a 부서장, I want 부서에서 팀, 담당자까지 계층적으로 상세 내역을 볼 수 있어야, so that 예산 사용 현황을 정확히 파악할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 Drill-down 테이블을 조회하면 THEN 시스템은 부서 레벨 데이터를 먼저 표시해야 한다
2. WHEN 사용자가 부서 행을 클릭하면 THEN 시스템은 해당 부서의 팀 레벨 데이터를 확장 표시해야 한다
3. WHEN 사용자가 팀 행을 클릭하면 THEN 시스템은 해당 팀의 담당자 레벨 데이터를 확장 표시해야 한다
4. WHEN Drill-down 데이터를 집계하면 THEN 시스템은 상위 합계가 하위 합계의 합과 일치하도록 검증해야 한다
5. WHEN 사용자가 필터를 적용하면 THEN 시스템은 모든 계층에 동일한 필터를 적용해야 한다
6. WHEN Drill-down 테이블을 Excel로 내보내면 THEN 시스템은 계층 구조를 유지하여 내보내야 한다
7. WHEN 사용자가 권한이 없는 조직을 Drill-down하려 하면 THEN 시스템은 접근을 차단해야 한다

### Requirement 7: 실시간 알림 시스템

**User Story:** As a 사용자, I want 중요한 이벤트를 실시간으로 알림받을 수 있어야, so that 즉시 대응할 수 있습니다.

#### Acceptance Criteria

1. WHEN 결재 대기 문서가 발생하면 THEN 시스템은 5초 이내에 알림을 표시해야 한다
2. WHEN 예산 초과 집행이 발생하면 THEN 시스템은 즉시 경보 알림을 표시해야 한다
3. WHEN 마감 임박 이벤트가 발생하면 THEN 시스템은 우선순위 높은 알림을 표시해야 한다
4. WHEN 사용자가 알림을 클릭하면 THEN 시스템은 관련 페이지로 이동해야 한다
5. WHEN 사용자가 알림을 읽음 처리하면 THEN 시스템은 알림 목록에서 제거하거나 읽음 표시를 해야 한다
6. WHEN 알림이 10개 이상 쌓이면 THEN 시스템은 "더보기" 버튼을 표시해야 한다
7. WHEN Supabase Realtime 연결이 끊어지면 THEN 시스템은 자동으로 재연결을 시도해야 한다

### Requirement 8: 자금일보 위젯

**User Story:** As a 자금 담당자, I want 일일 자금 현황을 대시보드에서 볼 수 있어야, so that 자금 흐름을 실시간으로 모니터링할 수 있습니다.

#### Acceptance Criteria

1. WHEN 자금일보 위젯을 조회하면 THEN 시스템은 전일 잔액, 당일 입금, 당일 출금, 당일 잔액을 표시해야 한다
2. WHEN 당일 잔액이 마이너스이면 THEN 시스템은 빨간색으로 강조 표시해야 한다
3. WHEN 잔액 예측을 조회하면 THEN 시스템은 향후 7일간의 예상 잔액을 차트로 표시해야 한다
4. WHEN 예측 잔액이 임계값 미만이면 THEN 시스템은 위험도(HIGH/MEDIUM/LOW)를 색상으로 표시해야 한다
5. WHEN 자금일보 데이터가 업데이트되면 THEN 시스템은 자동으로 위젯을 갱신해야 한다
6. WHEN 자금일보 위젯을 클릭하면 THEN 시스템은 자금일보 상세 페이지로 이동해야 한다

### Requirement 9: Variance 분석

**User Story:** As a 예산 분석가, I want 실적 대비 계획 차이를 분석할 수 있어야, so that 예산 편차를 파악하고 조치할 수 있습니다.

#### Acceptance Criteria

1. WHEN Variance 분석을 조회하면 THEN 시스템은 실적, 계획, 차이(Variance)를 표시해야 한다
2. WHEN Variance를 계산하면 THEN 시스템은 "Variance = Actual - Plan" 공식을 사용해야 한다
3. WHEN Variance 비율을 계산하면 THEN 시스템은 "% = Variance / Plan × 100" 공식을 사용해야 한다
4. WHEN Variance가 양수이면 THEN 시스템은 초과 집행으로 빨간색 표시해야 한다
5. WHEN Variance가 음수이면 THEN 시스템은 미집행으로 파란색 표시해야 한다
6. WHEN Variance 차트를 표시하면 THEN 시스템은 라인/바 복합 차트로 렌더링해야 한다
7. WHEN 사용자가 특정 항목을 클릭하면 THEN 시스템은 해당 항목의 상세 내역을 Drill-down으로 표시해야 한다

### Requirement 10: TOP5 랭킹

**User Story:** As a 경영진, I want 예산 집행률 상위 5개 부서를 볼 수 있어야, so that 집행 현황을 빠르게 파악할 수 있습니다.

#### Acceptance Criteria

1. WHEN TOP5 랭킹을 조회하면 THEN 시스템은 예산 집행률 기준 상위 5개 부서를 표시해야 한다
2. WHEN 동일한 집행률이 발생하면 THEN 시스템은 조직 코드 오름차순으로 정렬해야 한다
3. WHEN TOP5 항목을 표시하면 THEN 시스템은 순위, 부서명, 집행률, 집행액을 표시해야 한다
4. WHEN 1위 부서를 표시하면 THEN 시스템은 금색 배지를 표시해야 한다
5. WHEN TOP5 항목을 클릭하면 THEN 시스템은 해당 부서의 상세 대시보드로 이동해야 한다
6. WHEN TOP5 데이터가 업데이트되면 THEN 시스템은 자동으로 순위를 재계산해야 한다

### Requirement 11: 개인화 대시보드

**User Story:** As a 사용자, I want 내 역할과 조직에 맞는 대시보드를 볼 수 있어야, so that 관련 없는 정보로 인한 혼란을 줄일 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 로그인하면 THEN 시스템은 Authority 모듈에서 역할과 조직 정보를 조회해야 한다
2. WHEN 사용자 역할이 담당자이면 THEN 시스템은 개인 대시보드만 표시해야 한다
3. WHEN 사용자 역할이 부서장이면 THEN 시스템은 개인 및 부서 대시보드를 표시해야 한다
4. WHEN 사용자 역할이 경영진이면 THEN 시스템은 모든 대시보드를 표시해야 한다
5. WHEN 사용자가 접근 권한이 없는 대시보드를 요청하면 THEN 시스템은 403 Forbidden 오류를 반환해야 한다
6. WHEN 사용자가 조직 필터를 변경하면 THEN 시스템은 권한 범위 내의 조직만 선택 가능하도록 제한해야 한다
7. WHEN 대시보드 조회 이력을 기록하면 THEN 시스템은 Common 모듈의 감사 로그에 저장해야 한다

### Requirement 12: 대시보드 성능 최적화

**User Story:** As a 사용자, I want 대시보드가 빠르게 로드되어야, so that 업무 효율성을 높일 수 있습니다.

#### Acceptance Criteria

1. WHEN 대시보드 초기 로딩 시 THEN 시스템은 2초 이내에 완료해야 한다
2. WHEN Drill-down 전환 시 THEN 시스템은 1초 이내에 완료해야 한다
3. WHEN KPI 데이터를 조회하면 THEN 시스템은 Materialized View를 사용하여 성능을 최적화해야 한다
4. WHEN 차트 데이터를 조회하면 THEN 시스템은 캐싱을 적용해야 한다 (TTL 5분)
5. WHEN 대량 데이터를 표시하면 THEN 시스템은 가상 스크롤링을 적용해야 한다
6. WHEN 위젯을 로드하면 THEN 시스템은 Lazy Loading을 적용하여 필요한 위젯만 로드해야 한다
7. WHEN 실시간 업데이트를 구독하면 THEN 시스템은 Supabase Realtime을 사용하여 WebSocket 연결을 유지해야 한다

### Requirement 13: 대시보드 접근성

**User Story:** As a 사용자, I want 대시보드가 접근성 표준을 준수해야, so that 모든 사용자가 편리하게 사용할 수 있습니다.

#### Acceptance Criteria

1. WHEN KPI 카드를 표시하면 THEN 시스템은 WCAG AA 이상의 색상 대비를 유지해야 한다
2. WHEN 차트를 표시하면 THEN 시스템은 색맹 사용자를 위한 패턴을 함께 사용해야 한다
3. WHEN 키보드로 네비게이션하면 THEN 시스템은 모든 인터랙티브 요소에 접근 가능해야 한다
4. WHEN 스크린 리더를 사용하면 THEN 시스템은 적절한 ARIA 레이블을 제공해야 한다
5. WHEN 모바일에서 접근하면 THEN 시스템은 반응형 레이아웃을 제공해야 한다
6. WHEN 다크 모드를 사용하면 THEN 시스템은 다크 모드에 최적화된 색상을 사용해야 한다

### Requirement 14: 메뉴 연동

**User Story:** As a 사용자, I want 메뉴에서 대시보드로 쉽게 이동할 수 있어야, so that 원하는 분석 화면을 빠르게 찾을 수 있습니다.

#### Acceptance Criteria

1. WHEN 메뉴에서 "예산 집행 분석"을 클릭하면 THEN 시스템은 개인 대시보드로 이동해야 한다
2. WHEN 메뉴에서 "Drill-down 분석"을 클릭하면 THEN 시스템은 부서별 대시보드로 이동해야 한다
3. WHEN 메뉴에서 "시뮬레이션 분석"을 클릭하면 THEN 시스템은 경영층 대시보드로 이동해야 한다
4. WHEN 메뉴 즐겨찾기에 대시보드를 추가하면 THEN 시스템은 빠른 접근을 제공해야 한다
5. WHEN 메뉴 권한이 없는 대시보드는 THEN 시스템은 메뉴에 표시하지 않아야 한다

## 비기능 요구사항

### 성능

- 대시보드 초기 로딩: 2초 이내
- Drill-down 전환: 1초 이내
- 실시간 알림: 5초 이내
- KPI 카드 조회: 500ms 이내

### 가용성

- 시스템 가동률: 99.9% 이상
- Realtime 연결 끊김 시 자동 재연결

### 확장성

- 최대 100개 위젯 지원
- 최대 10,000건 Drill-down 데이터 지원
- 동시 접속 500명 지원

### 보안

- 역할 기반 데이터 필터링
- 조직 범위 기반 접근 제어
- 감사 로그 기록

### 접근성

- WCAG AA 이상 준수
- 키보드 네비게이션 지원
- 스크린 리더 지원
- 반응형 디자인
