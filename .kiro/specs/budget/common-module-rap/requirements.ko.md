# 요구사항 문서

## 소개

이 문서는 web_kiro 프로젝트의 공통 모듈(Common Module)을 SAP BTP RAP(RESTful ABAP Programming) 환경으로 전환하기 위한 요구사항을 정의합니다. 공통 모듈은 시스템 전반에서 재사용되는 기반 기능을 제공하며, 공통코드 관리, 시스템 설정, Value Help, 첨부파일 관리, 로그 관리 등의 핵심 기능을 포함합니다.

### SAP RAP 환경에서의 구현 방식

web_kiro의 Common Module 기능을 SAP RAP 환경에 맞춰 다음과 같이 전환합니다:

| web_kiro 기능 | SAP RAP 구현 방식 |
| -------------- | ------------------ |
| 공통코드 관리 | 도메인 고정값 + 커스텀 테이블 |
| 시스템 설정 | 커스텀 설정 테이블 + Customizing |
| ValueHelp 팝업 | CDS View + @Consumption.valueHelpDefinition |
| 첨부파일 관리 | GOS(Generic Object Services) 또는 커스텀 구현 |
| 통합 로그 관리 | Application Log(BAL) + 커스텀 로그 테이블 |
| 회계년도 관리 | 회계년도 마스터 테이블 |
| 배치 작업 | Background Job + 배치 처리 클래스 |
| 공통 템플릿 | Fiori Elements 표준 템플릿 |

## 용어집(Glossary)

- CommonSystem: SAP BTP RAP 기반 공통 모듈 시스템
- CommonCode: 시스템 전반에서 사용되는 공통 코드값(예: 상태코드, 유형코드)
- SystemSetting: 시스템 전역 설정(예: 기본 통화, 기본 언어)
- ValueHelp: 사용자가 데이터를 검색·검증하고 선택할 수 있는 팝업 UI
- GOS: Generic Object Services, SAP 표준 첨부파일 관리 설비
- BAL: Business Application Log, SAP 표준 애플리케이션 로그 시스템
- FiscalYear: 회계년도
- Domain: ABAP Dictionary의 도메인 타입 정의
- FixedValue: 도메인에 정의된 고정값 목록
- Customizing: SAP 시스템 설정 테이블(SE16 등으로 관리)

## 요구사항

### 요구사항 1

User Story: 시스템 관리자로서 공통 코드를 중앙에서 관리하여, 전 시스템이 일관된 코드값을 사용할 수 있도록 하고 싶다.

수용 기준(Acceptance Criteria)

1. 관리자가 새 공통 코드를 생성하면, CommonSystem은 코드 그룹과 코드 값의 유일성을 검증해야 한다.
2. 관리자가 공통 코드를 생성하면, CommonSystem은 코드 그룹, 코드 값, 코드명(한글/영문), 정렬순서를 저장해야 한다.
3. 관리자가 공통 코드를 수정하면, CommonSystem은 사용자와 타임스탬프를 포함한 변경 이력을 기록해야 한다.
4. 관리자가 시스템 코드(is_system=true)를 삭제하려 시도하면, CommonSystem은 적절한 오류 메시지와 함께 삭제를 거부해야 한다.
5. 관리자가 자식 코드가 있는 부모 코드를 삭제하려 시도하면, CommonSystem은 삭제를 거부해야 한다.
6. 사용자가 공통 코드를 조회하면, CommonSystem은 sort_order로 정렬된 결과를 반환해야 한다.
7. 사용자가 코드 그룹으로 필터링하면, CommonSystem은 해당 그룹에 속한 코드만 표시해야 한다.
8. 사용자가 사용/미사용 필터를 적용하면, CommonSystem은 is_active 플래그 기준으로 필터링해야 한다.
9. 다국어 지원이 활성화된 경우, CommonSystem은 사용자의 언어 선호에 맞는 코드명을 표시해야 한다.
10. 공통 코드 데이터에 XSS 공격 패턴이 포함되면, CommonSystem은 입력을 자동으로 정화(sanitize)해야 한다.

### 요구사항 2

User Story: 시스템 관리자로서 애플리케이션 재시작 없이 설정을 변경할 수 있도록, 시스템 전역 설정을 동적으로 관리하고 싶다.

수용 기준

1. 관리자가 시스템 설정에 접근하면, CommonSystem은 카테고리별로 그룹화된 설정을 표시해야 한다.
2. 관리자가 새 설정을 생성하면, CommonSystem은 setting_key의 유일성을 검증해야 한다.
3. 관리자가 설정 값을 수정하면, CommonSystem은 설정 타입(string, number, boolean, json)에 따라 값을 검증해야 한다.
4. 설정 타입이 number이면, CommonSystem은 숫자 형식을 검증해야 한다.
5. 설정 타입이 boolean이면, CommonSystem은 true/false 값만 허용해야 한다.
6. 설정 타입이 json이면, CommonSystem은 JSON 형식을 검증해야 한다.
7. 관리자가 수정 불가 설정(is_editable=false)을 변경하려 하면, CommonSystem은 수정을 거부해야 한다.
8. 관리자가 보호된 시스템 설정(SYSTEM_INITIALIZED, DEFAULT_LANGUAGE)을 삭제하려 하면, CommonSystem은 삭제를 거부해야 한다.
9. 설정 값이 변경되면, CommonSystem은 변경 이력을 자동으로 기록해야 한다.
10. 공개 설정(is_public=true)을 조회할 때, CommonSystem은 인증 없이 접근을 허용해야 한다.
11. 비공개 설정(is_public=false)을 조회할 때, CommonSystem은 관리자 권한을 검증해야 한다.

### 요구사항 3

User Story: 사용자로서 표준화된 검색/선택 팝업을 사용해 일관된 UX로 데이터를 선택하고 싶다.

수용 기준

1. 사용자가 ValueHelp 버튼을 클릭하면, CommonSystem은 설정된 엔티티 타입에 근거한 CDS View 데이터를 팝업으로 표시해야 한다.
2. 사용자가 검색어를 입력하면, CommonSystem은 API 호출 전 300ms 디바운스를 적용해야 한다.
3. 검색 결과가 표시되면, CommonSystem은 설정된 컬럼 구조에 따라 데이터를 보여줘야 한다.
4. 단일 선택 모드에서 사용자가 항목을 선택하면, CommonSystem은 선택 항목을 반환하고 팝업을 닫아야 한다.
5. 다중 선택 모드에서 사용자가 항목을 선택하면, CommonSystem은 체크박스로 복수 선택을 허용해야 한다.
6. 검색 결과가 페이지 크기를 초과하면, CommonSystem은 페이징을 제공해야 한다.
7. 사용자가 필터를 적용하면, CommonSystem은 필터 조건에 부합하는 결과만 표시해야 한다.
8. 사용자가 정렬 가능한 컬럼을 클릭하면, CommonSystem은 해당 컬럼으로 정렬해야 한다.
9. ValueHelp API 응답 시간이 2초를 초과하면, CommonSystem은 로딩 인디케이터를 표시해야 한다.
10. 사용자 권한에 의해 데이터 접근이 제한되는 경우, CommonSystem은 권한 범위 내의 데이터만 표시해야 한다.

### 요구사항 4

User Story: 사용자로서 파일을 안전하게 업로드/관리하여 시스템에 문서와 증빙 자료를 보관하고 싶다.

수용 기준

1. 사용자가 파일을 업로드하면, CommonSystem은 파일 크기(최대 10MB)를 검증해야 한다.
2. 사용자가 파일을 업로드하면, CommonSystem은 허용된 파일 유형(PDF, DOC, DOCX, XLS, XLSX, JPG, PNG)만 수락해야 한다.
3. 파일이 업로드되면, CommonSystem은 SAP Content Server 또는 커스텀 스토리지에 저장하고 메타데이터를 데이터베이스에 기록해야 한다.
4. 파일이 업로드되면, CommonSystem은 바이러스 스캔을 수행해야 한다.
5. 사용자가 파일을 다운로드하면, CommonSystem은 접근 권한을 검증해야 한다.
6. 사용자가 파일을 삭제하면, CommonSystem은 스토리지와 데이터베이스에서 모두 삭제해야 한다.
7. 파일이 특정 엔티티(예: 결재 문서)에 링크되면, CommonSystem은 링크 정보를 기록해야 한다.
8. 파일 버전 관리가 활성화되면, CommonSystem은 동일 파일의 다중 버전을 관리해야 한다.
9. 파일 업로드가 실패하면, CommonSystem은 명확한 오류 메시지를 표시해야 한다.
10. 드래그앤드롭으로 파일을 업로드할 때, CommonSystem은 다중 파일을 동시에 처리해야 한다.

### 요구사항 5

User Story: 시스템 관리자로서 시스템 전역의 로그를 중앙에서 관리하여, 이슈 발생 시 추적·분석할 수 있도록 하고 싶다.

수용 기준

1. 시스템 오류가 발생하면, CommonSystem은 자동으로 오류 로그를 기록해야 한다.
2. 사용자 활동이 발생하면, CommonSystem은 활동 로그를 기록해야 한다.
3. 보안 이벤트가 발생하면, CommonSystem은 보안 로그를 기록해야 한다.
4. 로그 조회 시, CommonSystem은 로그 레벨(ERROR, WARN, INFO, DEBUG)로 필터링을 허용해야 한다.
5. 로그 조회 시, CommonSystem은 기간별 필터링을 허용해야 한다.
6. 로그 조회 시, CommonSystem은 사용자별 필터링을 허용해야 한다.
7. 로그 조회 시, CommonSystem은 모듈별 필터링을 허용해야 한다.
8. 90일이 지난 로그는, CommonSystem이 자동으로 보관(아카이브)해야 한다.
9. 개인정보가 포함된 로그를 조회할 때, CommonSystem은 민감 정보를 자동으로 마스킹해야 한다.
10. 관리자가 로그를 조회할 때, CommonSystem은 읽기 전용 접근만 제공해야 한다(수정/삭제 불가).

### 요구사항 6

User Story: 예산 담당자로서 회계년도를 관리하여, 연도별로 예산 데이터를 구분하고 싶다.

수용 기준

1. 사용자가 회계년도를 생성하면, CommonSystem은 연도 유일성을 검증해야 한다.
2. 회계년도 생성 시, CommonSystem은 시작일과 종료일을 입력받아야 한다.
3. 회계년도 종료일이 시작일보다 이르면, CommonSystem은 생성을 거부해야 한다.
4. 현재 회계년도를 설정하면, CommonSystem은 이전 현재년도 플래그를 자동으로 해제해야 한다.
5. 회계년도가 종료되면, CommonSystem은 상태를 CLOSED로 자동 변경해야 한다.
6. 사용자가 회계년도 목록을 조회하면, CommonSystem은 최신 연도 우선으로 정렬해 표시해야 한다.

### 요구사항 7

User Story: 개발자로서 범용 배치 API를 사용해 대용량 데이터를 효율적으로 처리하고 싶다.

수용 기준

1. 배치 작업이 요청되면, CommonSystem은 CRUDQ 아키텍처에 따라 작업을 처리해야 한다.
2. 배치 작업에 다수의 작업(생성, 수정, 삭제)이 포함되면, CommonSystem은 트랜잭션으로 처리해야 한다.
3. 배치 작업 중 하나라도 실패하면(atomic=true인 경우), CommonSystem은 전체 작업을 롤백해야 한다.
4. 배치 작업이 완료되면, CommonSystem은 각 작업별 성공/실패 결과를 반환해야 한다.
5. 배치 작업 처리 시간이 30초를 초과하면, CommonSystem은 타임아웃 오류를 반환해야 한다.
6. 배치 작업이 1000건을 초과하면, CommonSystem은 청크 단위로 처리해야 한다.
7. dryRun 옵션이 활성화되면, CommonSystem은 실제 저장 없이 검증만 수행해야 한다.

### 요구사항 8

User Story: 개발자로서 공통 템플릿 컴포넌트를 사용하여, 일관된 UI/UX를 빠르게 구현하고 싶다.

수용 기준

1. Fiori Elements List Report 템플릿을 사용할 때, CommonSystem은 표준 목록 페이지 레이아웃을 제공해야 한다.
2. Fiori Elements Object Page 템플릿을 사용할 때, CommonSystem은 표준 상세 페이지 레이아웃을 제공해야 한다.
3. @UI 애노테이션이 적용된 CDS View를 사용할 때, CommonSystem은 애노테이션 기반으로 UI를 자동 생성해야 한다.
4. 템플릿에 필터링이 활성화되어 있으면, CommonSystem은 필터 바를 자동 표시해야 한다.
5. 템플릿에 엑셀 업로드가 활성화되어 있으면, CommonSystem은 업로드 버튼과 처리 로직을 제공해야 한다.
6. 템플릿에 무한 스크롤이 활성화되어 있으면, CommonSystem은 다음 페이지를 자동으로 로드해야 한다.
7. 템플릿에 삭제 불가 행이 설정되어 있으면, CommonSystem은 해당 행의 삭제를 차단해야 한다.
8. 템플릿에 드롭다운 옵션이 제공되면, CommonSystem은 드롭다운을 자동 표시해야 한다.

### 요구사항 9

User Story: 보안 담당자로서 모든 입력 데이터가 검증되어, 시스템 보안이 유지되길 원한다.

수용 기준

1. 사용자가 데이터를 입력하면, CommonSystem은 ABAP 타입 시스템을 이용해 타입을 검증해야 한다.
2. 문자열 데이터가 입력되면, CommonSystem은 XSS 공격 패턴을 제거해야 한다.
3. HTML 태그가 포함된 데이터가 입력되면, CommonSystem은 태그를 제거하거나 이스케이프해야 한다.
4. SQL Injection 패턴이 감지되면, CommonSystem은 입력을 거부해야 한다.
5. 파라미터라이즈드 쿼리를 사용할 때, CommonSystem은 SQL Injection을 예방해야 한다.
6. API 요청을 수신하면, CommonSystem은 인증 토큰을 검증해야 한다.
7. 권한이 필요한 작업을 수행할 때, CommonSystem은 사용자 권한을 검증해야 한다.
8. 민감 정보를 로깅할 때, CommonSystem은 자동으로 마스킹해야 한다.

### 요구사항 10

User Story: 사용자로서 시스템이 빠르게 응답하여 업무 효율을 높이고 싶다.

수용 기준

1. API 호출 시, CommonSystem은 평균 200ms 이내로 응답해야 한다.
2. 대용량 데이터 조회 시, CommonSystem은 페이징을 적용해야 한다.
3. 빈번히 조회되는 데이터 접근 시, CommonSystem은 캐싱(TTL 5분)을 적용해야 한다.
4. 검색 기능 사용 시, CommonSystem은 불필요한 API 호출을 줄이기 위해 디바운스를 적용해야 한다.
5. 무한 스크롤 사용 시, CommonSystem은 뷰포트에 진입할 때만 데이터를 로드해야 한다.
6. 이미지를 표시할 때, CommonSystem은 지연 로딩(lazy loading)을 적용해야 한다.
7. 대용량 엑셀 파일 처리 시, CommonSystem은 스트리밍 방식으로 처리해야 한다.
8. 복수 API를 동시에 호출할 때, CommonSystem은 병렬 처리를 적용해야 한다.

### 요구사항 11

User Story: 개발자로서 SAP 3-계층 아키텍처를 따르는 RAP CDS View를 구현하여, 관심사 분리와 유지보수성을 확보하고 싶다.

수용 기준

1. 인터페이스 뷰(ZI_*)를 생성할 때, CommonSystem은 연관관계나 비즈니스 로직 없이 데이터베이스 테이블로부터 필드 매핑을 정의해야 한다.
2. 루트 뷰(ZR_*)를 생성할 때, CommonSystem은 테이블을 직접 참조하지 않고 인터페이스 뷰를 참조하며, 모든 Composition과 Association을 이 계층에서만 정의해야 한다.
3. 컨섬션 뷰(ZC_*)를 생성할 때, CommonSystem은 모든 Association에 대해 "redirected to"를 사용해야 한다.
4. CDS View를 정의할 때, CommonSystem은 모든 뷰에서 클라이언트 필드를 제외하고 시스템 클라이언트 처리를 신뢰해야 한다.
5. 필드 라벨을 추가할 때, CommonSystem은 모든 @UI.label과 필드 주석에 한국어를 사용해야 한다.
6. ADT Generate 기능을 사용할 때, CommonSystem은 자동 생성 후 인터페이스 뷰를 수동으로 작성하고 루트 뷰를 수정하여 이를 참조하도록 해야 한다.
7. 상하위(부모-자식) 관계를 정의할 때, CommonSystem은 인터페이스 뷰에 외래키 Association을 정의해야 한다.

### 요구사항 12

User Story: 개발자로서 SAP 표준을 따르는 RAP Behavior Definition을 구현하여, 일관된 CRUD 동작과 검증을 제공하고 싶다.

수용 기준

1. 루트 엔티티 Behavior를 정의할 때, CommonSystem은 Draft를 지원하는 managed 구현을 적용해야 한다.
2. 자식 엔티티 Behavior를 정의할 때, CommonSystem은 부모-자식 관계를 위해 parent에 대한 association을 사용해야 한다.
3. 검증을 구현할 때, CommonSystem은 Behavior Definition에 검증 메서드를 정의하고 Behavior Pool 클래스에 구현해야 한다.
4. Determination을 구현할 때, CommonSystem은 자동 필드 계산을 위한 Determination 메서드를 정의해야 한다.
5. Action을 정의할 때, CommonSystem은 필요에 따라 커스텀 Action을 구현해야 한다.

### 요구사항 13

User Story: Fiori 사용자로서 직관적인 UI를 통해 공통 모듈 기능에 접근하여, 효율적으로 작업을 수행하고 싶다.

수용 기준

1. 사용자가 공통 코드 목록에 접근하면, CommonSystem은 코드 그룹과 상태 선택 필드를 포함하여 코드를 표시해야 한다.
2. 사용자가 새 공통 코드를 생성할 때, CommonSystem은 코드 그룹에 대한 Value Help를 제공해야 한다.
3. 사용자가 공통 코드 상세를 볼 때, CommonSystem은 논리적 필드 그룹으로 구성된 모든 필드를 표시해야 한다.
4. 사용자가 공통 코드를 편집할 때, CommonSystem은 필수 필드를 검증하고 한국어 오류 메시지를 표시해야 한다.
5. 사용자가 공통 코드를 저장하면, CommonSystem은 성공 메시지를 보여주고 최신 데이터로 목록을 새로고침해야 한다.

