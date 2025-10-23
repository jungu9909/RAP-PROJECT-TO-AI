# Design Document: SAP Package Structure Creation

## Overview

이 설계는 eAccounting 시스템의 SAP ABAP 패키지 구조를 생성하는 방법을 정의합니다. 패키지 구조는 3계층 아키텍처를 따르며, 최상위 ZEACCOUNTING 패키지 아래에 코어 패키지와 모듈별 패키지를 조직화합니다.

패키지 생성은 SAP GUI 또는 ADT(ABAP Development Tools)를 통해 수행되며, 각 패키지는 명확한 목적과 계층 관계를 가집니다.

## Architecture

### Package Hierarchy

```
ZEACCOUNTING (Root Package)
├── ZEA_CORE (Core Package)
│   ├── ZEA_DMO (Domain Management)
│   │   └── ZEA_DMO_CMM (Common Domain Objects)
│   ├── ZEA_CMM (Common Module)
│   └── ZEA_ERR (Error Manager)
├── ZEA_ORG (Organization Module)
├── ZEA_GLACCT (General Ledger Account Module)
├── ZEA_APPR (Approval Module)
├── ZEA_AUTH (Authorization Module)
├── ZEA_BUDG (Budget Module)
├── ZEA_CARD (Corporate Card Module)
└── ZEA_DOC (Document Module)
```

### Design Principles

1. **Separation of Concerns**: 각 모듈은 독립적인 패키지를 가지며, 명확한 책임 범위를 가집니다
2. **Hierarchical Organization**: 코어 기능은 ZEA_CORE 아래에, 비즈니스 모듈은 ZEACCOUNTING 직속으로 배치
3. **Reusability**: 공통 도메인 객체와 공통 모듈은 모든 비즈니스 모듈에서 재사용 가능
4. **Maintainability**: 명확한 패키지 구조로 유지보수성 향상

## Components and Interfaces

### Core Packages

#### ZEA_CORE

- **Purpose**: 핵심 공통 기능의 최상위 패키지
- **Superpackage**: ZEACCOUNTING
- **Contains**: 도메인 관리, 공통 모듈, 에러 관리 서브패키지
- **Usage**: 모든 모듈에서 참조 가능한 기반 객체 포함

#### ZEA_DMO (Domain Management)

- **Purpose**: 도메인 및 데이터 엘리먼트 관리
- **Superpackage**: ZEA_CORE
- **Contains**:
  - 도메인 정의 (예: ZEA_D_CODE_TYPE, ZEA_D_AMOUNT)
  - 데이터 엘리먼트 (예: ZEA_DE_CODE, ZEA_DE_DESCRIPTION)
- **Usage**: 모든 테이블과 CDS 뷰에서 사용되는 기본 데이터 타입 정의

#### ZEA_DMO_CMM (Common Domain Objects)

- **Purpose**: 공통 모듈 전용 도메인 객체
- **Superpackage**: ZEA_DMO
- **Contains**: 공통 코드, 설정 등에 사용되는 도메인 객체
- **Usage**: ZEA_CMM 패키지의 객체들이 사용

#### ZEA_CMM (Common Module)

- **Purpose**: 공통 기능 모듈
- **Superpackage**: ZEA_CORE
- **Contains**:
  - 공통 코드 관리 (ZEA_CODE, ZI_EACODE, ZR_EACODE, ZC_EACODE)
  - 시스템 설정 (ZEA_SETTING, ZI_SETTING, ZR_SETTING, ZC_SETTING)
  - 공통 유틸리티 클래스
- **Usage**: 모든 비즈니스 모듈에서 참조

#### ZEA_ERR (Error Manager)

- **Purpose**: 에러 처리 및 로깅
- **Superpackage**: ZEA_CORE
- **Contains**:
  - 에러 메시지 클래스
  - 로깅 유틸리티
  - 예외 처리 헬퍼
- **Usage**: 모든 모듈의 에러 처리에 사용

### Business Module Packages

#### ZEA_ORG (Organization Module)

- **Purpose**: 조직 및 회사 정보 관리
- **Superpackage**: ZEACCOUNTING
- **Contains**:
  - 회사 마스터 데이터
  - 조직 구조 정의
  - 회사별 설정
- **Dependencies**: ZEA_CMM (공통 코드), ZEA_DMO (도메인)

#### ZEA_GLACCT (General Ledger Account Module)

- **Purpose**: 총계정원장 계정 관리
- **Superpackage**: ZEACCOUNTING
- **Contains**:
  - 계정 마스터 데이터
  - 계정 그룹 정의
  - 계정 매핑
- **Dependencies**: ZEA_CMM, ZEA_ORG

#### ZEA_APPR (Approval Module)

- **Purpose**: 승인 워크플로우 관리
- **Superpackage**: ZEACCOUNTING
- **Contains**:
  - 승인 라인 정의
  - 승인 프로세스 로직
  - 승인 이력 관리
- **Dependencies**: ZEA_CMM, ZEA_ORG, ZEA_AUTH

#### ZEA_AUTH (Authorization Module)

- **Purpose**: 권한 및 인증 관리
- **Superpackage**: ZEACCOUNTING
- **Contains**:
  - 사용자 권한 정의
  - 역할 관리
  - 권한 체크 유틸리티
- **Dependencies**: ZEA_CMM, ZEA_ORG

#### ZEA_BUDG (Budget Module)

- **Purpose**: 예산 관리
- **Superpackage**: ZEACCOUNTING
- **Contains**:
  - 예산 편성
  - 예산 집행 관리
  - 예산 분석
- **Dependencies**: ZEA_CMM, ZEA_ORG, ZEA_GLACCT, ZEA_APPR

#### ZEA_CARD (Corporate Card Module)

- **Purpose**: 법인카드 관리
- **Superpackage**: ZEACCOUNTING
- **Contains**:
  - 카드 마스터 데이터
  - 카드 사용 내역
  - 카드 정산
- **Dependencies**: ZEA_CMM, ZEA_ORG, ZEA_APPR

#### ZEA_DOC (Document Module)

- **Purpose**: 회계 문서 관리
- **Superpackage**: ZEACCOUNTING
- **Contains**:
  - 전표 생성 및 관리
  - 문서 번호 관리
  - 문서 이력
- **Dependencies**: ZEA_CMM, ZEA_ORG, ZEA_GLACCT, ZEA_APPR

## Data Models

### Package Metadata

각 패키지는 다음 속성을 가집니다:

```
Package {
  name: String (예: "ZEA_CORE")
  package_type: "Development"
  description: String (한글, 예: "도메인 및 데이터 엘리먼트 관리 최상위 패키지")
  superpackage: String (예: "ZEACCOUNTING")
  software_component: "HOME" (기본값)
  application_component: String (선택적)
}
```

### Package Creation Order

패키지는 계층 구조에 따라 다음 순서로 생성되어야 합니다:

1. **Phase 1: Core Foundation**

   - ZEA_CORE
   - ZEA_DMO
   - ZEA_DMO_CMM
   - ZEA_CMM
   - ZEA_ERR

2. **Phase 2: Business Modules**
   - ZEA_ORG (조직 - 다른 모듈의 기반)
   - ZEA_GLACCT (계정)
   - ZEA_AUTH (권한)
   - ZEA_APPR (승인)
   - ZEA_BUDG (예산)
   - ZEA_CARD (카드)
   - ZEA_DOC (문서)

## Error Handling

### Package Creation Errors

1. **Superpackage Not Found**

   - Error: 상위 패키지가 존재하지 않음
   - Resolution: 상위 패키지를 먼저 생성

2. **Package Already Exists**

   - Error: 동일한 이름의 패키지가 이미 존재
   - Resolution: 기존 패키지 확인 후 필요시 삭제 또는 재사용

3. **Insufficient Authorization**

   - Error: 패키지 생성 권한 부족
   - Resolution: S_DEVELOP 권한 확인 및 요청

4. **Invalid Package Name**
   - Error: 패키지 이름 규칙 위반
   - Resolution: 네이밍 컨벤션 준수 (ZEA\_\* 형식)

### Validation Checks

생성 후 다음 사항을 검증해야 합니다:

1. 모든 패키지가 생성되었는지 확인
2. Superpackage 관계가 올바른지 확인
3. 패키지 타입이 "Development"인지 확인
4. 패키지 설명이 한글로 정확히 입력되었는지 확인

## Testing Strategy

### Manual Testing (ADT)

1. **Package Creation Test**

   - ADT에서 각 패키지를 순서대로 생성
   - 각 패키지의 속성 확인
   - Superpackage 관계 확인

2. **Hierarchy Verification Test**

   - Package Explorer에서 계층 구조 시각적 확인
   - 각 패키지를 확장하여 서브패키지 확인

3. **Object Assignment Test**
   - 테스트 객체(예: 클래스)를 각 패키지에 생성
   - 객체가 올바른 패키지에 할당되는지 확인

### Verification Checklist

```
[ ] ZEA_CORE 패키지 생성 완료
[ ] ZEA_DMO 패키지 생성 완료 (Superpackage: ZEA_CORE)
[ ] ZEA_DMO_CMM 패키지 생성 완료 (Superpackage: ZEA_DMO)
[ ] ZEA_CMM 패키지 생성 완료 (Superpackage: ZEA_CORE)
[ ] ZEA_ERR 패키지 생성 완료 (Superpackage: ZEA_CORE)
[ ] ZEA_ORG 패키지 생성 완료 (Superpackage: ZEACCOUNTING)
[ ] ZEA_GLACCT 패키지 생성 완료 (Superpackage: ZEACCOUNTING)
[ ] ZEA_APPR 패키지 생성 완료 (Superpackage: ZEACCOUNTING)
[ ] ZEA_AUTH 패키지 생성 완료 (Superpackage: ZEACCOUNTING)
[ ] ZEA_BUDG 패키지 생성 완료 (Superpackage: ZEACCOUNTING)
[ ] ZEA_CARD 패키지 생성 완료 (Superpackage: ZEACCOUNTING)
[ ] ZEA_DOC 패키지 생성 완료 (Superpackage: ZEACCOUNTING)
[ ] 모든 패키지의 계층 구조 검증 완료
[ ] 모든 패키지 설명이 한글로 정확히 입력됨
```

## Implementation Notes

### ADT (ABAP Development Tools) 사용

1. **New Package Creation**

   ```
   File > New > ABAP Package
   - Name: ZEA_CORE
   - Description: 도메인 및 데이터 엘리먼트 관리 최상위 패키지
   - Package Type: Development
   - Superpackage: ZEACCOUNTING
   - Software Component: HOME
   ```

2. **Package Properties**
   - 모든 패키지는 "Development" 타입으로 생성
   - Transport Request는 프로젝트 표준에 따라 할당
   - Application Component는 선택적으로 할당 가능

### Best Practices

1. **Naming Convention**: 모든 패키지는 ZEA\_ 접두사 사용
2. **Description Language**: 모든 설명은 한글로 작성
3. **Hierarchical Clarity**: 패키지 계층은 3레벨을 초과하지 않도록 유지
4. **Documentation**: 각 패키지의 목적과 포함 객체를 문서화
5. **Transport Management**: 패키지별로 적절한 Transport Request 할당

## Dependencies

### External Dependencies

- SAP NetWeaver ABAP Stack
- ABAP Development Tools (ADT) for Eclipse
- S_DEVELOP authorization object

### Internal Dependencies

- ZEACCOUNTING 최상위 패키지가 사전에 존재해야 함
- 패키지 생성 순서는 계층 구조를 따라야 함 (상위 패키지 먼저 생성)

## Future Considerations

1. **Package Interfaces**: 향후 패키지 간 의존성 관리를 위한 Package Interface 정의 고려
2. **Transport Layer**: 프로덕션 배포를 위한 Transport Layer 설정
3. **Package Checks**: 패키지 체크 설정으로 의존성 규칙 강제
4. **Documentation**: 각 패키지별 상세 문서화 및 가이드 작성
