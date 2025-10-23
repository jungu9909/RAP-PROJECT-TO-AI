예산 시스템 패키지 사전 생성

1. ZEA_CORE

- Package Type: Development
- Description: 도메인 및 데이터 엘리먼트 관리 최상위 패키지
- Superpackage: ZEACCOUNTING
- _Requirements: 모든 요구사항의 기반_

2. ZEA_DMO 패키지 생성

- Package Type: Development
- Description: 도메인 및 데이터 엘리먼트 관리 최상위 패키지
- Superpackage: ZEA_CORE
- _Requirements: 모든 요구사항의 기반_

3. ZEA_DMO_CMM 패키지 생성 (Domain Objects)

- Package Type: Development
- Description: 공통 모듈 도메인 객체
- Superpackage: ZEA_DMO
- _Requirements: 모든 요구사항의 기반_

4. ZEA_CMM 패키지 생성 (Common Module)

- Package Type: Development
- Description: 공통 모듈
- Superpackage: ZEA_CORE
- _Requirements: 모든 요구사항의 기반_

5. ZEA_ORG 패키지 생성 (eAccounting Company)

- Package Type: Development
- Description: eAccounting Company Package
- Superpackage: ZEACCOUNTING
- _Requirements: 모든 요구사항의 기반_

6. ZEA_GLACCT 패키지 생성 (General Ledger Account)

- Package Type: Development
- Description: eAccounting General Ledger Account Package
- Superpackage: ZEACCOUNTING
- _Requirements: 모든 요구사항의 기반_

7. ZEA_APPR 패키지 생성 (eAccounting Approval)

- Package Type: Development
- Description: eAccounting Approval Package
- Superpackage: ZEACCOUNTING
- _Requirements: 모든 요구사항의 기반_

8. ZEA_AUTH 패키지 생성 (eAccounting Auth)

- Package Type: Development
- Description: eAccounting Auth Package
- Superpackage: ZEACCOUNTING
- _Requirements: 모든 요구사항의 기반_

9. ZEA_BUDG 패키지 생성 (eAccounting Budget)

- Package Type: Development
- Description: eAccounting Budget Package
- Superpackage: ZEACCOUNTING
- _Requirements: 모든 요구사항의 기반_

10. ZEA_CARD 패키지 생성 (eAccounting Cort Card)

- Package Type: Development
- Description: eAccounting Cort Card Package
- Superpackage: ZEACCOUNTING
- _Requirements: 모든 요구사항의 기반_

11. ZEA_ERR 패키지 생성 (eAccounting Error Manager)

- Package Type: Development
- Description: eAccounting Error Manager Package
- Superpackage: ZEA_CORE
- _Requirements: 모든 요구사항의 기반_

11. ZEA_DOC 패키지 생성 (eAccounting Document)

- Package Type: Development
- Description: eAccounting Document Package
- Superpackage: ZEACCOUNTING
- _Requirements: 모든 요구사항의 기반_
