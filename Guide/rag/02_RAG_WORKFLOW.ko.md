# RAG와 결합된 새로운 워크플로우 제안

RAG가 추가됨으로써, AI는 단순히 "일반적인 코딩 지식"이 아니라 **"검증된 SAP RAP 표준/샘플"**을 기반으로 답변할 수 있게 되었습니다.

## 1단계: 요구사항 정의 (Requirements.md)

*   **기존**: "예산 관리 모듈이 필요해." (모호함)
*   **RAG 활용**: AI가 모호한 요구사항을 구체화할 때, SAP 표준 용어나 기능을 기반으로 역질문할 수 있습니다.
    *   *예시: "예산 통제를 위해 'Validation' 기능을 사용할까요, 아니면 'Determination'을 사용할까요?"*

## 2단계: 상세 설계 (Design.md) ✨ *가장 효과가 큰 단계*

*   **기존**: AI가 일반적인 지식으로 설계를 제안 (가끔 SAP 최신 트렌드와 맞지 않을 수 있음).
*   **RAG 활용**:
    *   "공식 샘플(`abap-platform-rap-workshops`)에 있는 **Managed BO 패턴**을 참고해서 설계해줘."
    *   "`abap-cheat-sheets`를 참고해서 가장 효율적인 **CDS View 계층 구조**를 제안해줘."
    *   결과적으로 **SAP 공식 권장 사항(Best Practice)**에 딱 맞는 설계를 얻을 수 있습니다.

## 3단계: 실행 계획 (Tasks.md) & 구현

*   **기존**: 코드를 작성해달라고 하면 AI가 창작해서 작성.
*   **RAG 활용**:
    *   "RAG에서 **Behavior Definition 구현 예시**를 찾아서 그 패턴대로 코드를 작성해줘."
    *   구현 도중 막히는 부분이 생기면 `ask_sap_rap_expert` 도구를 통해 정확한 문법과 해결책을 찾을 수 있습니다.

## 결론

현재 사용하고 계신 `.kiro\specs\...` 구조는 유지하시되, 에이전트에게 지시를 내릴 때 RAG를 적극적으로 활용하도록 멘트만 추가하시면 됩니다.

### 예시 프롬프트
> Sample : Guide\rag\spec_sample
> "새로운 법인카드 모듈을 만들고 싶어.
>
> 1. `Design.md`를 작성할 때, 우리 **RAG 지식 베이스(공식 샘플)**에 있는 'Travel App' 예제의 구조를 참고해서 설계해줘.
> 2. 특히 Validation 로직은 RAG에서 검색된 **표준 패턴**을 따라야 해."

이렇게 하면 훨씬 더 안정적이고 유지보수하기 좋은 SAP RAP 프로그램을 개발하실 수 있을 것입니다.

#### 서버 실행이 안되어 있을때 : python src/rag/ingest.py
#### 질문 예시 : SAP RAP에서 Validation을 구현하는 방법을 알려줘

> 에이전트는 다음을 RAG를 이용하여 수행한다. 
python -c "import sys; sys.path.append('.'); from src.rag.query import query_knowledge_base; print(query_knowledge_base('SAP RAP Validation implementation example', n_results=3))"

> 답변
SAP RAP에서 **Validation(검증)**은 주로 Behavior Definition (BDEF)과 Behavior Pool (ABAP Class) 두 곳에서 정의됩니다.

1. Behavior Definition (.bdef) 정의
데이터가 저장(save)되기 전에 특정 필드의 값을 검증하려면 validation 키워드를 사용합니다.

abap
validation validateFieldName on save { field field_name; create; update; }
on save: 저장 시점에 실행됨을 의미합니다.
field: 검증과 관련된 필드를 명시하여, 에러 발생 시 UI에서 해당 필드를 강조할 수 있게 합니다.
2. Behavior Pool (.abap) 구현
BDEF에서 정의한 검증 로직을 실제 ABAP 코드로 구현합니다.

abap
METHOD validateFieldName.
  " 1. 검증할 데이터 읽기 (Read Entities)
  READ ENTITIES OF zr_entity IN LOCAL MODE
    ENTITY entity
      FIELDS ( field_name )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_entities).
  " 2. 데이터 루프 및 검증
  LOOP AT lt_entities INTO DATA(ls_entity).
    IF ls_entity-field_name IS INITIAL.
      " 3. 에러 리포팅 (Failed & Reported)
      " Failed: 저장 실패 처리
      APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-entity.
      " Reported: 사용자에게 메시지 전달
      APPEND VALUE #(
        %tky = ls_entity-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '필드값은 필수입니다.'
        )
        %element-field_name = if_abap_behv=>mk-on " UI 필드 강조
      ) TO reported-entity.
    ENDIF.
  ENDLOOP.
ENDMETHOD.
핵심 포인트:

READ ENTITIES IN LOCAL MODE: 검증할 데이터를 현재 트랜잭션 버퍼에서 읽어옵니다.
FAILED: 트랜잭션을 중단하고 저장을 막습니다.
REPORTED: UI에 에러 메시지를 표시하고, %element를 사용해 관련 필드를 빨간색으로 표시합니다.
이 패턴은 RAG 지식 베이스(공식 샘플 및 가이드)에서 추출된 표준 구현 방식입니다. 이대로 구현하시면 SAP RAP 표준을 준수하게 됩니다.

