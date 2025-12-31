# 실행 계획 (Sample)

> 💡 **Tip**: 이 문서를 바탕으로 AI에게 코딩을 시킬 때, 각 단계마다 RAG를 검증 도구로 사용하세요.

## Phase 1: 데이터베이스 구축

- [ ] 테이블 생성 (`ZEXPENSE_HEAD`)
    - *Prompt*: "위의 디자인 문서를 바탕으로 테이블 DDL을 작성해줘. `Guideline: generate_table_design` 도구를 참고하거나 RAG에서 표준 테이블 정의를 검색해서 맞춰줘."
- [ ] 데이터 생성 클래스 작성
    - *Prompt*: "`zcl_generate_demo_data`와 유사한 샘플 데이터 생성 클래스를 만들어줘."

## Phase 2: CDS 뷰 구현

- [ ] Interface View (`ZI_Expense`) 구현
- [ ] Projection View (`ZC_Expense`) 구현
    - *Prompt*: "RAG에서 검색된 'Fiori Elements List Report'용 어노테이션 패턴을 적용해서 `ZC_Expense`를 코딩해줘."

## Phase 3: Behavior 구현

- [ ] BDEF 정의 (`ZI_Expense.bdef`)
    - *Prompt*: "RAG를 통해 `Managed with Draft` BDEF 템플릿을 가져와서 우리 엔티티에 맞게 수정해줘."
- [ ] Behavior Class 구현 (`zbp_i_expense`)
    - [ ] `validateDates` 구현
        - *Prompt*: "ABAP에서 날짜 비교 로직을 작성할 때, RAG에 있는 validation 구현 예시(`validateDates`)를 참고해서 작성해줘."

## Phase 4: 서비스 노출

- [ ] Service Definition 생성
- [ ] Service Binding 생성

## Phase 5: 테스트

- [ ] Fiori Preview 실행
- [ ] OData API 테스트
