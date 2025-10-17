# 요구사항 문서

## 소개

이 프로젝트는 SAP RAP (RESTful ABAP Programming) 프로그램의 패턴과 규칙을 분석하여 개발 가이드 및 표준을 생성하고, 요구사항 기반으로 완전한 RAP 프로그램 코드를 자동 생성하는 AI MCP (Model Context Protocol) 서버를 구성하는 것을 목표로 합니다. 공식 SAP RAP 가이드와 실제 프로젝트를 분석하여 개발자들이 일관된 패턴과 베스트 프랙티스를 따를 수 있도록 지원하며, 비즈니스 요구사항을 입력받아 테이블 설계부터 서비스 바인딩까지 전체 RAP 아티팩트를 생성합니다.

## 요구사항

### 요구사항 1

**사용자 스토리:** SAP RAP 개발자로서, 공식 SAP RAP 가이드 저장소를 분석하여 표준 패턴과 베스트 프랙티스를 이해하고 싶다

#### 인수 기준

1. WHEN SAP RAP 공식 가이드의 GitHub URL이 제공되면 THEN 시스템은 저장소 콘텐츠를 가져오고 파싱해야 한다
2. WHEN 저장소 콘텐츠가 가져와지면 THEN 시스템은 ABAP 코드 패턴, CDS 뷰 정의, 동작 정의를 추출해야 한다
3. WHEN 패턴이 추출되면 THEN 시스템은 유형별로 분류해야 한다 (엔티티 정의, 연관관계, 액션, 검증, 결정)
4. WHEN 분석이 완료되면 THEN 시스템은 예제가 포함된 구조화된 패턴 보고서를 생성해야 한다
5. IF 저장소에 접근할 수 없으면 THEN 시스템은 명확한 오류 메시지를 반환해야 한다

### 요구사항 2

**사용자 스토리:** SAP RAP 개발자로서, 내가 작성한 커스텀 RAP 프로젝트 저장소를 분석하여 패턴을 식별하고 개선점을 찾고 싶다

#### 인수 기준

1. WHEN 커스텀 RAP 프로젝트의 GitHub URL이 제공되면 THEN 시스템은 프로젝트 콘텐츠를 가져오고 파싱해야 한다
2. WHEN 프로젝트 콘텐츠가 가져와지면 THEN 시스템은 CDS 뷰, 동작 정의, 서비스 정의, 메타데이터 확장을 식별해야 한다
3. WHEN 코드가 분석되면 THEN 시스템은 명명 규칙, 어노테이션 패턴, 구조적 패턴을 감지해야 한다
4. WHEN 분석이 완료되면 THEN 시스템은 커스텀 패턴을 공식 SAP 패턴과 비교해야 한다
5. WHEN 차이점이 발견되면 THEN 시스템은 차이점을 강조하고 개선 사항을 제안해야 한다
6. IF 저장소 구조가 비표준이면 THEN 시스템은 분석을 적절히 조정해야 한다

### 요구사항 3

**사용자 스토리:** SAP RAP 개발자로서, SAP Fiori Element 기능 쇼케이스 예제를 분석하여 UI 어노테이션 패턴과 베스트 프랙티스를 이해하고 싶다

#### 인수 기준

1. WHEN Fiori 기능 쇼케이스 URL이 제공되면 THEN 시스템은 마크다운 문서와 코드 예제를 가져와야 한다
2. WHEN 문서가 가져와지면 THEN 시스템은 UI 어노테이션 패턴을 추출해야 한다 (@UI.lineItem, @UI.fieldGroup 등)
3. WHEN 패턴이 추출되면 THEN 시스템은 기능 유형별로 분류해야 한다 (목록 보고서, 객체 페이지, 헤더, 콘텐츠)
4. WHEN 분석이 완료되면 THEN 시스템은 UI 어노테이션 참조 가이드를 생성해야 한다
5. IF 여러 기능 유형이 분석되면 THEN 시스템은 관련 패턴을 상호 참조해야 한다

### 요구사항 4

**사용자 스토리:** 개발자로서, 로컬 MCP 서버를 설정하여 개발 환경에서 패턴 분석 도구를 사용하고 싶다

#### 인수 기준

1. WHEN MCP 서버를 설정할 때 THEN 시스템은 단계별 설치 지침을 제공해야 한다
2. WHEN 서버가 구성되면 THEN 시스템은 모든 필요한 종속성과 환경 설정을 포함해야 한다
3. WHEN 서버가 시작되면 THEN 시스템은 패턴 분석을 위한 MCP 도구를 노출해야 한다
4. WHEN 도구가 등록되면 THEN 시스템은 MCP 호환 클라이언트를 통해 접근 가능해야 한다
5. IF 구성이 실패하면 THEN 시스템은 명확한 문제 해결 가이드를 제공해야 한다

### 요구사항 5

**사용자 스토리:** 개발자로서, SAP RAP 분석을 위한 MCP 도구를 구성하여 특정 분석 기능을 호출하고 싶다

#### 인수 기준

1. WHEN MCP 도구를 구성할 때 THEN 시스템은 다음 도구를 정의해야 한다: analyze_official_guide, analyze_custom_project, analyze_fiori_patterns, generate_standards_guide
2. WHEN 도구가 호출되면 THEN 시스템은 GitHub URL 또는 로컬 경로를 매개변수로 받아야 한다
3. WHEN 분석 도구가 실행되면 THEN 시스템은 패턴과 권장사항이 포함된 구조화된 JSON 응답을 반환해야 한다
4. WHEN generate_standards_guide 도구가 호출되면 THEN 시스템은 분석된 모든 패턴을 종합 가이드로 컴파일해야 한다
5. IF 잘못된 매개변수가 제공되면 THEN 시스템은 도움이 되는 메시지와 함께 검증 오류를 반환해야 한다

### 요구사항 6

**사용자 스토리:** SAP RAP 개발자로서, 표준 및 가이드라인 문서를 생성하여 팀이 일관된 개발 관행을 따를 수 있도록 하고 싶다

#### 인수 기준

1. WHEN 표준을 생성할 때 THEN 시스템은 공식 가이드와 분석된 프로젝트의 패턴을 결합해야 한다
2. WHEN 표준이 컴파일되면 THEN 시스템은 다음 섹션을 포함해야 한다: 명명 규칙, CDS 뷰 패턴, 동작 정의 패턴, 서비스 정의 패턴, UI 어노테이션 패턴
3. WHEN 가이드가 생성되면 THEN 시스템은 각 패턴에 대한 코드 예제를 포함해야 한다
4. WHEN 베스트 프랙티스가 문서화되면 THEN 시스템은 일반적인 함정과 안티패턴을 강조해야 한다
5. WHEN 문서가 완성되면 THEN 시스템은 쉬운 공유를 위해 마크다운 형식으로 출력해야 한다

### 요구사항 7

**사용자 스토리:** 개발자로서, MCP 서버가 GitHub 저장소 접근을 처리하여 수동 클론 없이 원격 저장소를 분석하고 싶다

#### 인수 기준

1. WHEN GitHub URL이 제공되면 THEN 시스템은 GitHub API를 사용하여 저장소 콘텐츠를 가져와야 한다
2. WHEN 콘텐츠를 가져올 때 THEN 시스템은 공개 및 비공개 저장소를 모두 처리해야 한다 (인증 포함)
3. WHEN 대용량 저장소에 접근할 때 THEN 시스템은 효율적인 파일 필터링을 구현해야 한다 (.cds, .abap, .md 파일에 집중)
4. WHEN API 속도 제한에 도달하면 THEN 시스템은 명확한 피드백과 재시도 전략을 제공해야 한다
5. IF 인증이 필요하면 THEN 시스템은 GitHub 토큰 구성을 지원해야 한다

### 요구사항 8

**사용자 스토리:** 개발자로서, MCP 서버를 쉽게 구성하여 분석 매개변수와 출력 형식을 커스터마이징하고 싶다

#### 인수 기준

1. WHEN 서버를 구성할 때 THEN 시스템은 구성 파일을 지원해야 한다 (config.json 또는 .env)
2. WHEN 구성이 로드되면 THEN 시스템은 다음 항목의 커스터마이징을 허용해야 한다: GitHub 토큰, 분석 깊이, 출력 형식, 패턴 매칭 규칙
3. WHEN 구성이 변경되면 THEN 시스템은 서버 재시작 없이 다시 로드해야 한다
4. WHEN 잘못된 구성이 감지되면 THEN 시스템은 제안과 함께 검증 오류를 제공해야 한다
5. IF 구성이 제공되지 않으면 THEN 시스템은 합리적인 기본값을 사용해야 한다

### 요구사항 9

**사용자 스토리:** SAP RAP 개발자로서, 비즈니스 요구사항을 입력하면 데이터베이스 테이블 설계를 자동으로 제안받고 싶다

#### 인수 기준

1. WHEN 비즈니스 요구사항이 자연어로 제공되면 THEN 시스템은 요구사항을 파싱하여 엔티티와 속성을 식별해야 한다
2. WHEN 엔티티가 식별되면 THEN 시스템은 SAP 명명 규칙을 따르는 테이블 이름을 제안해야 한다 (예: Z*, Y* 접두사)
3. WHEN 속성이 식별되면 THEN 시스템은 적절한 데이터 타입과 길이를 제안해야 한다 (ABAP Dictionary 타입 기반)
4. WHEN 테이블 설계가 생성되면 THEN 시스템은 키 필드, 클라이언트 필드, 감사 필드를 포함해야 한다
5. WHEN 엔티티 간 관계가 감지되면 THEN 시스템은 외래 키 관계를 제안해야 한다
6. WHEN 설계가 완료되면 THEN 시스템은 DDL 스타일의 테이블 정의 코드를 생성해야 한다
7. IF 요구사항이 불명확하면 THEN 시스템은 명확화 질문을 제시해야 한다

### 요구사항 10

**사용자 스토리:** SAP RAP 개발자로서, 테이블 설계를 기반으로 CDS Data Definition을 자동 생성하고 싶다

#### 인수 기준

1. WHEN 테이블 설계가 제공되면 THEN 시스템은 분석된 패턴을 기반으로 CDS 뷰를 생성해야 한다
2. WHEN CDS 뷰를 생성할 때 THEN 시스템은 Interface 뷰와 Consumption 뷰를 구분하여 생성해야 한다
3. WHEN Interface 뷰를 생성할 때 THEN 시스템은 @AccessControl.authorizationCheck 어노테이션을 포함해야 한다
4. WHEN Consumption 뷰를 생성할 때 THEN 시스템은 @UI 어노테이션을 포함해야 한다 (@UI.headerInfo, @UI.lineItem, @UI.fieldGroup)
5. WHEN 연관관계가 있을 때 THEN 시스템은 Association을 정의해야 한다
6. WHEN Value Help가 필요한 필드가 있을 때 THEN 시스템은 @Consumption.valueHelpDefinition 어노테이션을 추가해야 한다
7. WHEN 생성이 완료되면 THEN 시스템은 표준 명명 규칙을 따르는 CDS 뷰 이름을 사용해야 한다 (예: ZI*\*, ZC*\*)
8. IF 복합 뷰가 필요하면 THEN 시스템은 계층적 뷰 구조를 제안해야 한다

### 요구사항 11

**사용자 스토리:** SAP RAP 개발자로서, CDS 뷰를 기반으로 Behavior Definition을 자동 생성하고 싶다

#### 인수 기준

1. WHEN CDS 뷰가 제공되면 THEN 시스템은 Managed 또는 Unmanaged 시나리오를 결정해야 한다
2. WHEN Behavior Definition을 생성할 때 THEN 시스템은 표준 CRUD 작업을 정의해야 한다 (create, update, delete)
3. WHEN 필드 제어가 필요할 때 THEN 시스템은 field 구문을 생성해야 한다 (readonly, mandatory)
4. WHEN 검증이 필요할 때 THEN 시스템은 validation 정의를 포함해야 한다
5. WHEN 결정 로직이 필요할 때 THEN 시스템은 determination 정의를 포함해야 한다
6. WHEN 액션이 필요할 때 THEN 시스템은 action 정의를 포함해야 한다
7. WHEN 연관관계가 있을 때 THEN 시스템은 association 구문을 포함해야 한다
8. WHEN mapping이 필요할 때 THEN 시스템은 persistent table과 CDS 필드 간 mapping을 정의해야 한다
9. WHEN ETag 필드가 있을 때 THEN 시스템은 etag master 구문과 lock master 구문을 포함해야 한다
10. WHEN 생성이 완료되면 THEN 시스템은 Behavior Implementation 클래스 정의도 함께 생성해야 한다

### 요구사항 11-1

**사용자 스토리:** SAP RAP 개발자로서, Behavior Definition에 정의된 모든 메소드의 구현 코드를 자동 생성하고 싶다

#### 인수 기준

1. WHEN Behavior Definition이 생성되면 THEN 시스템은 Behavior Implementation 클래스를 생성해야 한다
2. WHEN validation이 정의되어 있으면 THEN 시스템은 validation 메소드 구현을 생성해야 한다 (예: validateField)
3. WHEN determination이 정의되어 있으면 THEN 시스템은 determination 메소드 구현을 생성해야 한다 (예: setDefaultValues)
4. WHEN action이 정의되어 있으면 THEN 시스템은 action 메소드 구현을 생성해야 한다 (예: approve, reject)
5. WHEN early numbering이 필요하면 THEN 시스템은 earlynumbering_create 메소드를 구현해야 한다
6. WHEN 메소드를 구현할 때 THEN 시스템은 표준 패턴을 따라야 한다 (READ ENTITIES, MODIFY ENTITIES, reported, failed 처리)
7. WHEN 메소드를 구현할 때 THEN 시스템은 적절한 메시지 처리를 포함해야 한다 (MESSAGE 클래스 사용)
8. WHEN ETag가 정의되어 있으면 THEN 시스템은 lock 메소드를 구현해야 한다
9. WHEN 생성이 완료되면 THEN 시스템은 주석과 함께 이해하기 쉬운 코드를 제공해야 한다
10. IF 복잡한 비즈니스 로직이 필요하면 THEN 시스템은 TODO 주석과 함께 구현 가이드를 제공해야 한다

### 요구사항 12

**사용자 스토리:** SAP RAP 개발자로서, Behavior Definition을 기반으로 Service Definition을 자동 생성하고 싶다

#### 인수 기준

1. WHEN Behavior Definition이 제공되면 THEN 시스템은 Service Definition을 생성해야 한다
2. WHEN Service Definition을 생성할 때 THEN 시스템은 노출할 엔티티를 식별해야 한다
3. WHEN 엔티티를 노출할 때 THEN 시스템은 alias를 사용하여 의미있는 이름을 제공해야 한다
4. WHEN 연관관계가 있을 때 THEN 시스템은 관련 엔티티도 함께 노출해야 한다
5. WHEN 생성이 완료되면 THEN 시스템은 표준 명명 규칙을 따르는 서비스 이름을 사용해야 한다 (예: ZUI*\*, ZAPI*\*)
6. IF 여러 소비 시나리오가 있으면 THEN 시스템은 각 시나리오별 Service Definition을 제안해야 한다

### 요구사항 13

**사용자 스토리:** SAP RAP 개발자로서, Service Definition을 기반으로 Service Binding을 자동 생성하고 싶다

#### 인수 기준

1. WHEN Service Definition이 제공되면 THEN 시스템은 Service Binding을 생성해야 한다
2. WHEN Service Binding을 생성할 때 THEN 시스템은 바인딩 타입을 결정해야 한다 (OData V2, OData V4, UI)
3. WHEN OData UI 바인딩을 생성할 때 THEN 시스템은 Fiori Elements 앱 타입을 제안해야 한다 (List Report, Object Page)
4. WHEN 바인딩이 생성되면 THEN 시스템은 활성화 가능한 상태로 제공해야 한다
5. WHEN 생성이 완료되면 THEN 시스템은 표준 명명 규칙을 따르는 바인딩 이름을 사용해야 한다
6. IF 여러 프로토콜이 필요하면 THEN 시스템은 각 프로토콜별 바인딩을 생성해야 한다

### 요구사항 14

**사용자 스토리:** SAP RAP 개발자로서, 전체 RAP 프로그램을 한 번에 생성하는 통합 도구를 사용하고 싶다

#### 인수 기준

1. WHEN 비즈니스 요구사항이 제공되면 THEN 시스템은 전체 RAP 아티팩트를 순차적으로 생성해야 한다
2. WHEN 생성 프로세스가 시작되면 THEN 시스템은 다음 순서로 생성해야 한다: 테이블 설계 → Data Definition → Behavior Definition → Service Definition → Service Binding
3. WHEN 각 단계가 완료되면 THEN 시스템은 생성된 코드를 검증하고 다음 단계로 진행해야 한다
4. WHEN 모든 아티팩트가 생성되면 THEN 시스템은 프로젝트 구조와 파일 목록을 제공해야 한다
5. WHEN 생성이 완료되면 THEN 시스템은 배포 가이드와 테스트 방법을 제공해야 한다
6. IF 생성 중 오류가 발생하면 THEN 시스템은 해당 단계를 중단하고 오류 상세 정보를 제공해야 한다
7. IF 사용자가 중간 단계를 수정하고 싶으면 THEN 시스템은 해당 단계부터 재생성을 지원해야 한다

### 요구사항 15

**사용자 스토리:** SAP RAP 개발자로서, 생성된 코드가 분석된 베스트 프랙티스를 따르는지 확인하고 싶다

#### 인수 기준

1. WHEN 코드가 생성되면 THEN 시스템은 공식 패턴과 비교하여 검증해야 한다
2. WHEN 검증이 수행되면 THEN 시스템은 명명 규칙 준수 여부를 확인해야 한다
3. WHEN 검증이 수행되면 THEN 시스템은 필수 어노테이션 포함 여부를 확인해야 한다
4. WHEN 검증이 수행되면 THEN 시스템은 구조적 패턴 준수 여부를 확인해야 한다
5. WHEN 검증이 완료되면 THEN 시스템은 품질 점수와 개선 제안을 제공해야 한다
6. IF 베스트 프랙티스 위반이 발견되면 THEN 시스템은 경고와 함께 수정 방법을 제안해야 한다
