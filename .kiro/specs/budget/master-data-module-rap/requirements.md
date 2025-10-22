# 마스터데이터 모듈 요구사항 문서 (SAP RAP)

## 소개

본 문서는 SAP BTP ABAP Environment 기반 예산 관리 시스템의 마스터데이터 모듈 요구사항을 정의합니다.

마스터데이터 모듈은 SAP 시스템과 연동하여 회사코드, 코스트센터, GL계정, 프로핏센터, WBS 계층구조 등의 기준정보를 동기화하고 관리하는 시스템입니다.

### 시스템 환경

- 플랫폼: SAP BTP ABAP Environment (Cloud)
- 개발 모델: RAP (RESTful ABAP Programming)
- UI 프레임워크: SAP Fiori Elements
- 데이터베이스: SAP HANA Cloud
- 연동: SAP OData API (V2/V4)

### 핵심 목표

1. SAP 마스터데이터 실시간 동기화
2. 읽기 전용 마스터데이터 관리
3. 공통코드(ZEA_CODE) 기반 일관된 코드 관리
4. SAP Fiori Elements 기반 직관적 UI
5. 대용량 데이터 처리 성능 최적화

### 용어 정의

- System: 마스터데이터 모듈 (Master Data Module)
- CompanyCode: 회사코드 (SAP 법인 단위)
- CostCenter: 코스트센터 (원가 센터)
- GLAccount: GL계정 (총계정원장 계정)
- ProfitCenter: 프로핏센터 (손익 센터)
- WBSElement: WBS 요소 (프로젝트 작업 분해 구조)
- Sync: 동기화 (SAP 시스템과 데이터 동기화)

## 용어집

- **System**: 마스터데이터 모듈
- **CompanyCode**: 회사코드
- **CostCenter**: 코스트센터
- **GLAccount**: GL계정
- **ProfitCenter**: 프로핏센터
- **WBSElement**: WBS 요소
- **OData**: Open Data Protocol
- **SAP**: SAP ERP 시스템

## 요구사항

### 요구사항 1: 회사코드 마스터 데이터 관리

사용자 스토리: 시스템 관리자로서, SAP 회사코드 데이터를 동기화하고 조회하여 예산 시스템에서 정확한 회사 정보를 사용하고 싶습니다.

#### 수락 기준

1. WHEN 사용자가 회사코드 목록 화면에 접근하면 THEN System은 동기화된 회사코드 목록을 표시해야 합니다

   - 회사코드, 회사명, 통화, 국가, 도시, 주소
   - 상태 (공통코드 참조: CODE_GROUP='MD_STATUS')
   - 동기화 일시

2. WHEN 사용자가 "SAP 동기화" 버튼을 클릭하면 THEN System은 SAP OData API를 통해 최신 회사코드 데이터를 가져와야 합니다

   - SAP API 엔드포인트: /API_COMPANYCODE_SRV
   - 배치 처리 (1000건 단위)

3. WHEN 동기화가 성공하면 THEN System은 처리 결과를 표시해야 합니다

   - 처리된 레코드 수
   - 성공/실패 건수
   - 동기화 소요 시간

4. WHEN 회사코드 데이터가 표시되면 THEN 각 레코드는 다음 정보를 포함해야 합니다

   - 회사코드 (company_code)
   - 회사명 (company_name)
   - 통화 코드 (currency_code)
   - 국가 코드 (country_code)
   - 도시 (city)
   - 주소 (address)
   - 상태 코드 (status_code_id, 공통코드 참조)
   - 동기화 일시 (sync_date)

5. WHEN 사용자가 필터를 적용하면 THEN System은 다음 기준으로 데이터를 필터링해야 합니다

   - 회사코드
   - 회사명
   - 통화
   - 상태

6. WHEN 사용자가 검색어를 입력하면 THEN System은 회사명 필드에서 검색을 수행해야 합니다

   - 대소문자 구분 없음
   - 부분 일치 검색

7. WHEN 회사코드 데이터가 읽기 전용이면 THEN System은 생성, 수정, 삭제 기능을 비활성화해야 합니다

   - Behavior Definition에서 create, update, delete 제거

8. WHEN 동기화 중 오류가 발생하면 THEN System은 오류 메시지를 표시하고 로그를 기록해야 합니다
   - 오류 메시지: "SAP 동기화 중 오류가 발생했습니다: [상세 메시지]"
   - 로그 테이블: ZEA_SYNC_LOG

### 요구사항 2: 코스트센터 마스터 데이터 관리

사용자 스토리: 예산 담당자로서, 코스트센터 정보를 조회하고 필터링하여 예산 편성 시 올바른 코스트센터를 선택하고 싶습니다.

#### 수락 기준

1. WHEN 사용자가 코스트센터 목록 화면에 접근하면 THEN System은 동기화된 코스트센터 목록을 표시해야 합니다

   - 코스트센터 코드, 명칭, 회사코드, 관리영역
   - 유효 기간 (유효시작일, 유효종료일)
   - 상태, 담당자

2. WHEN 사용자가 SAP 동기화를 실행하면 THEN System은 SAP API를 호출해야 합니다

   - SAP API 엔드포인트: /API_COSTCENTER_SRV
   - 회사코드별 필터링 지원

3. WHEN 코스트센터 데이터가 표시되면 THEN 각 레코드는 다음 정보를 포함해야 합니다

   - 코스트센터 코드 (cost_center_code)
   - 코스트센터명 (cost_center_name)
   - 회사코드 (company_code, 외래키)
   - 관리영역 (controlling_area)
   - 유효시작일 (valid_from)
   - 유효종료일 (valid_to)
   - 상태 코드 (status_code_id, 공통코드 참조)
   - 담당자 (responsible_person)

4. WHEN 사용자가 기본 필터를 사용하면 THEN System은 다음 기준으로 필터링해야 합니다

   - 코스트센터 코드
   - 코스트센터명
   - 회사코드
   - 상태

5. WHEN 사용자가 고급 필터를 사용하면 THEN System은 추가 기준으로 필터링해야 합니다

   - 관리영역
   - 담당자
   - 유효시작일 범위
   - 유효종료일 범위

6. WHEN 코스트센터가 비활성 상태이면 THEN System은 회색 배지로 표시해야 합니다

   - UI Annotation: criticality 사용

7. WHEN 동기화 중 오류가 발생하면 THEN System은 오류 메시지를 표시하고 동기화 상태를 초기화해야 합니다
   - 부분 성공 지원 (일부 데이터만 동기화 성공)

### 요구사항 3: GL계정 마스터 데이터 관리

사용자 스토리: 회계 담당자로서, GL계정 정보를 조회하고 계정 유형별로 필터링하여 예산 항목에 적절한 계정을 매핑하고 싶습니다.

#### 수락 기준

1. WHEN 사용자가 GL계정 목록 화면에 접근하면 THEN System은 동기화된 GL계정 목록을 표시해야 합니다

   - GL계정 코드, 계정명, 계정과목표, 계정그룹
   - 계정 유형, 대차대조표 여부, 손익계산서 여부
   - 상태

2. WHEN GL계정 데이터가 표시되면 THEN 각 레코드는 다음 정보를 포함해야 합니다

   - GL계정 코드 (gl_account_code)
   - 계정명 (gl_account_name)
   - 계정과목표 (chart_of_accounts)
   - 계정그룹 (gl_account_group)
   - 계정 유형 코드 (account_type_code_id, 공통코드 참조)
   - 외부 계정 (external_account)
   - 대차대조표 계정 여부 (is_balance_sheet_account)
   - 손익계산서 계정 여부 (is_profit_loss_account)
   - 상태 코드 (status_code_id, 공통코드 참조)

3. WHEN 사용자가 대차대조표 계정을 확인하면 THEN System은 녹색 배지를 표시해야 합니다

   - is_balance_sheet_account = true

4. WHEN 사용자가 손익계산서 계정을 확인하면 THEN System은 파란색 배지를 표시해야 합니다

   - is_profit_loss_account = true

5. WHEN 사용자가 상태 필터를 적용하면 THEN System은 다음 상태로 필터링해야 합니다

   - 활성 (ACTIVE)
   - 차단 (BLOCKED)
   - 삭제 (DELETED)
   - 공통코드 참조: CODE_GROUP='MD_STATUS'

6. WHEN GL계정이 차단 상태이면 THEN System은 노란색 배지로 표시해야 합니다

   - status = BLOCKED

7. WHEN GL계정이 삭제 상태이면 THEN System은 빨간색 배지로 표시해야 합니다

   - status = DELETED

8. WHEN SAP 동기화가 실행되면 THEN System은 GL계정 코드와 함께 계정명도 동기화해야 합니다
   - SAP API 엔드포인트: /API_GLACCOUNT_SRV
   - 계정과목표별 필터링 지원

### 요구사항 4: 프로핏센터 마스터 데이터 관리

사용자 스토리: 사업부 관리자로서, 프로핏센터 정보를 조회하고 관리하여 사업부별 예산을 정확하게 추적하고 싶습니다.

#### 수락 기준

1. WHEN 사용자가 프로핏센터 목록 화면에 접근하면 THEN System은 동기화된 프로핏센터 목록을 표시해야 합니다

   - 프로핏센터 코드, 명칭, 관리영역, 세그먼트
   - 유효 기간, 상태, 담당자

2. WHEN 프로핏센터 데이터가 표시되면 THEN 각 레코드는 다음 정보를 포함해야 합니다

   - 프로핏센터 코드 (profit_center_code)
   - 프로핏센터명 (profit_center_name)
   - 관리영역 (controlling_area)
   - 세그먼트 (segment)
   - 유효시작일 (valid_from)
   - 유효종료일 (valid_to)
   - 상태 코드 (status_code_id, 공통코드 참조)
   - 담당자 (responsible_person)

3. WHEN 사용자가 기본 필터를 사용하면 THEN System은 다음 기준으로 필터링해야 합니다

   - 프로핏센터 코드
   - 프로핏센터명
   - 상태

4. WHEN 사용자가 고급 필터를 사용하면 THEN System은 추가 기준으로 필터링해야 합니다

   - 관리영역
   - 세그먼트
   - 담당자
   - 유효 기간

5. WHEN 프로핏센터가 활성 상태이면 THEN System은 파란색 배지로 표시해야 합니다

   - status = ACTIVE

6. WHEN SAP 동기화가 실행되면 THEN System은 SAP API를 호출해야 합니다

   - SAP API 엔드포인트: /API_PROFITCENTER_SRV

7. WHEN 동기화가 완료되면 THEN System은 처리된 레코드 수를 표시해야 합니다

   - 성공 메시지: "[N]건의 프로핏센터가 동기화되었습니다"

8. WHEN 담당자 정보가 없으면 THEN System은 "-"를 표시해야 합니다
   - NULL 값 처리

### 요구사항 5: WBS 계층구조 동기화 및 관리

사용자 스토리: 프로젝트 관리자로서, WBS(Work Breakdown Structure) 계층구조를 SAP에서 동기화하여 프로젝트 예산을 계층적으로 관리하고 싶습니다.

#### 수락 기준

1. WHEN 사용자가 WBS 계층구조 화면에 접근하면 THEN System은 동기화된 WBS 데이터를 계층 구조로 표시해야 합니다

   - 트리 구조 표시
   - 레벨별 들여쓰기

2. WHEN 사용자가 WBS 동기화를 실행하면 THEN System은 SAP OData API를 통해 WBS 요소와 계층 관계를 가져와야 합니다

   - SAP API 엔드포인트: /API_PROJECT_SRV
   - 프로젝트별 필터링 지원

3. WHEN WBS 요소가 상위 요소를 가지면 THEN System은 부모-자식 관계를 올바르게 저장해야 합니다

   - parent_wbs_element_id 필드 사용
   - 외래키 제약조건

4. WHEN WBS 계층이 표시되면 THEN 사용자는 트리 구조를 확장하고 축소할 수 있어야 합니다

   - Fiori Elements Tree Table 사용

5. WHEN 사용자가 WBS 요소를 선택하면 THEN System은 해당 요소의 상세 정보를 표시해야 합니다

   - WBS 요소 코드, 설명, 프로젝트 코드
   - 회사코드, 관리영역, 프로핏센터
   - 기능영역, 책임 코스트센터
   - 상태

6. WHEN WBS 동기화 중 오류가 발생하면 THEN System은 오류 로그를 기록하고 사용자에게 알려야 합니다
   - 로그 테이블: ZEA_SYNC_LOG
   - 오류 메시지 표시

### 요구사항 6: ValueHelp 팝업 컴포넌트

사용자 스토리: 사용자로서, 마스터 데이터를 쉽게 검색하고 선택할 수 있는 팝업을 통해 데이터 입력 시 정확한 값을 빠르게 선택하고 싶습니다.

#### 수락 기준

1. WHEN 사용자가 ValueHelp 버튼을 클릭하면 THEN System은 해당 마스터 데이터 선택 팝업을 표시해야 합니다

   - @Consumption.valueHelpDefinition 사용

2. WHEN ValueHelp 팝업이 열리면 THEN System은 검색 가능한 데이터 목록을 표시해야 합니다

   - 페이징 지원 (기본 20건)

3. WHEN 사용자가 검색어를 입력하면 THEN System은 실시간으로 결과를 필터링해야 합니다

   - @Search.searchable 어노테이션 사용

4. WHEN 사용자가 항목을 선택하면 THEN System은 선택된 값을 부모 필드에 전달해야 합니다

   - 자동 바인딩

5. WHEN ValueHelp 데이터 로딩 중이면 THEN System은 로딩 인디케이터를 표시해야 합니다
   - Fiori Elements 표준 동작

### 요구사항 7: SAP OData API 통합

사용자 스토리: 시스템으로서, SAP OData API와 안정적으로 통신하여 마스터 데이터를 정확하게 동기화하고 싶습니다.

#### 수락 기준

1. WHEN System이 SAP API를 호출하면 THEN System은 올바른 인증 헤더를 포함해야 합니다

   - Basic Authentication 또는 OAuth 2.0

2. WHEN API 응답이 성공하면 THEN System은 데이터를 파싱하고 데이터베이스에 저장해야 합니다

   - JSON 파싱
   - UPSERT 로직 (INSERT or UPDATE)

3. WHEN API 호출이 실패하면 THEN System은 재시도 로직을 실행해야 합니다

   - 최대 3회 재시도
   - 지수 백오프 (1초, 2초, 4초)

4. WHEN 대량 데이터를 동기화하면 THEN System은 배치 처리를 사용해야 합니다

   - 1000건 단위 배치
   - 트랜잭션 보장

5. WHEN API 응답에 오류가 포함되면 THEN System은 오류 메시지를 로깅하고 사용자에게 알려야 합니다

   - 로그 테이블: ZEA_SYNC_LOG
   - 토스트 메시지 표시

6. WHEN OData 필터를 사용하면 THEN System은 SAP 표준 OData 쿼리 구문을 따라야 합니다

   - $filter, $select, $expand, $top, $skip

7. WHEN 네트워크 타임아웃이 발생하면 THEN System은 적절한 오류 메시지를 표시해야 합니다

   - 타임아웃: 30초
   - 오류 메시지: "SAP 시스템 연결 시간이 초과되었습니다"

8. WHEN 동기화가 진행 중이면 THEN System은 진행 상태를 사용자에게 표시해야 합니다
   - 진행률 표시 (선택적)

### 요구사항 8: 마스터 데이터 대시보드

사용자 스토리: 시스템 관리자로서, 모든 마스터 데이터의 동기화 상태를 한눈에 보고 데이터 품질을 모니터링하고 싶습니다.

#### 수락 기준

1. WHEN 사용자가 마스터 데이터 대시보드에 접근하면 THEN System은 각 엔티티의 레코드 수를 표시해야 합니다

   - 회사코드, 코스트센터, GL계정, 프로핏센터, WBS 요소

2. WHEN 대시보드가 로드되면 THEN System은 각 엔티티의 마지막 동기화 시간을 표시해야 합니다

   - 동기화 일시 표시

3. WHEN 사용자가 엔티티 카드를 클릭하면 THEN System은 해당 엔티티의 상세 페이지로 이동해야 합니다

   - 네비게이션

4. WHEN 동기화가 24시간 이상 되지 않았으면 THEN System은 경고 표시를 해야 합니다

   - 노란색 경고 아이콘

5. WHEN 사용자가 "전체 동기화" 버튼을 클릭하면 THEN System은 모든 마스터 데이터를 순차적으로 동기화해야 합니다

   - 회사코드 → 코스트센터 → GL계정 → 프로핏센터 → WBS 요소

6. WHEN 동기화 진행 중이면 THEN System은 진행률 바를 표시해야 합니다

   - 진행률 표시

7. WHEN 동기화 중 오류가 발생하면 THEN System은 오류가 발생한 엔티티를 강조 표시해야 합니다
   - 빨간색 오류 아이콘

### 요구사항 9: 데이터 내보내기 기능

사용자 스토리: 사용자로서, 마스터 데이터를 Excel 파일로 내보내어 오프라인에서 데이터를 분석하거나 보고서를 작성하고 싶습니다.

#### 수락 기준

1. WHEN 사용자가 "내보내기" 버튼을 클릭하면 THEN System은 현재 필터링된 데이터를 Excel 파일로 생성해야 합니다

   - XLSX 형식

2. WHEN Excel 파일이 생성되면 THEN System은 모든 표시된 컬럼을 포함해야 합니다

   - 숨겨진 컬럼 제외

3. WHEN 사용자가 특정 컬럼을 숨겼으면 THEN System은 해당 컬럼을 내보내기에서 제외해야 합니다

   - 사용자 설정 반영

4. WHEN 내보내기가 완료되면 THEN System은 파일 다운로드를 자동으로 시작해야 합니다

   - 브라우저 다운로드

5. WHEN 내보낼 데이터가 10,000건 이상이면 THEN System은 경고 메시지를 표시해야 합니다

   - 경고 메시지: "대량 데이터 내보내기는 시간이 소요될 수 있습니다"

6. WHEN Excel 파일이 생성되면 THEN 파일명은 "엔티티명\_YYYYMMDD_HHMMSS.xlsx" 형식이어야 합니다
   - 예: "회사코드\_20250122_143000.xlsx"

### 요구사항 10: 성능 최적화 및 캐싱

사용자 스토리: 시스템으로서, 마스터 데이터를 효율적으로 로드하고 캐싱하여 사용자에게 빠른 응답 시간을 제공하고 싶습니다.

#### 수락 기준

1. WHEN 사용자가 마스터 데이터 페이지에 접근하면 THEN System은 페이징을 사용해야 합니다

   - 기본 페이지 크기: 30건
   - 최대 페이지 크기: 1000건

2. WHEN 데이터가 캐시에 있으면 THEN System은 API 호출 없이 캐시된 데이터를 표시해야 합니다

   - SAP HANA 캐싱 활용

3. WHEN 캐시가 오래되었으면 THEN System은 백그라운드에서 데이터를 갱신해야 합니다

   - 캐시 TTL: 1시간

4. WHEN 대량 데이터를 렌더링하면 THEN System은 가상 스크롤링을 사용하여 성능을 최적화해야 합니다

   - Fiori Elements 표준 동작

5. WHEN 필터가 변경되면 THEN System은 디바운싱을 적용하여 API 호출을 최소화해야 합니다

   - 디바운스 시간: 300ms

6. WHEN 데이터가 로드되면 THEN System은 로딩 스켈레톤을 표시하여 사용자 경험을 개선해야 합니다
   - Fiori Elements 표준 동작

## 비기능 요구사항

### 성능

- 마스터 데이터 목록 조회: 1,000건 기준 2초 이내
- SAP 동기화: 10,000건 기준 30초 이내
- ValueHelp 조회: 1초 이내

### 가용성

- 시스템 가동률: 99.9% 이상
- SAP BTP 표준 SLA 준수

### 확장성

- 최대 100,000건 회사코드 지원
- 최대 1,000,000건 코스트센터 지원
- 최대 10,000,000건 GL계정 지원

### 보안

- SAP BTP 통합 인증 사용
- 모든 데이터 전송 암호화 (HTTPS)
- 읽기 전용 접근 제어

### 감사

- 모든 동기화 이력 기록
- 오류 로그 보관

## 공통코드 그룹 정의

| 코드 그룹      | 설명              | 예시 값                                                           |
| -------------- | ----------------- | ----------------------------------------------------------------- |
| MD_STATUS      | 마스터데이터 상태 | ACTIVE, INACTIVE, BLOCKED, DELETED                                |
| MD_SYNC_STATUS | 동기화 상태       | SUCCESS, FAILED, IN_PROGRESS                                      |
| MD_ENTITY_TYPE | 엔티티 타입       | COMPANY_CODE, COST_CENTER, GL_ACCOUNT, PROFIT_CENTER, WBS_ELEMENT |

---

작성일: 2025-01-22
작성자: Kiro AI Assistant
버전: 1.0.0
