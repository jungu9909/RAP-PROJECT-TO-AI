# SAP RAP & AI 에이전트 온보딩 가이드 🧭

환영합니다! 이 폴더에는 우리 팀의 **AI 에이전트 기반 SAP RAP 개발 가이드**가 모여 있습니다.
팀원들이 AI 기술을 이해하고 실무에 바로 적용할 수 있도록, 다음 순서대로 읽어보시는 것을 추천합니다.

---

## 📚 추천 학습 경로 (Reading Path)

### 1단계: 왜 써야 하나요? (Motivation)
가장 먼저 읽어보세요. 이 기술이 왜 도입되었고, 여러분에게 어떤 이득이 있는지 설명합니다.
👉 **[01_AI_AGENT_RAP_BENEFITS.ko.md](01_AI_AGENT_RAP_BENEFITS.ko.md)**
*   *핵심 내용: "우리 코드를 아는 AI", 반복 작업 제거, 3배 빠른 개발 속도*

### 2단계: 어떻게 일해야 하나요? (Workflow & Scenarios)
실제 프로젝트를 진행할 때의 협업 방법과, 상황에 맞는 개발 시나리오(Managed/Unmanaged) 선택법을 다룹니다.
👉 **[02_RAG_WORKFLOW.ko.md](02_RAG_WORKFLOW.ko.md)**
👉 **[../../references/internal_standards/02_DEVELOPMENT_SCENARIOS.ko.md](../../references/internal_standards/02_DEVELOPMENT_SCENARIOS.ko.md)**
*   *핵심 내용: 업무 흐름 시뮬레이션 및 Managed vs Unmanaged 판단 기준*

### 3단계: 사용법을 알려주세요 (User Guide)
구체적인 명령어와 설정 방법을 다룹니다. 개발 환경을 세팅하고 실제로 AI를 호출하는 방법입니다.
👉 **[03_USER_GUIDE.ko.md](03_USER_GUIDE.ko.md)**
*   *핵심 내용: 설치, 설정, `ask_sap_rap_expert` 도구 사용법*

### 4단계: 원리가 궁금해요 (Deep Dive)
시간이 날 때 읽어보세요. RAG 시스템이 내부적으로 어떻게 동작하는지 기술적으로 설명합니다.
👉 **[04_HOW_IT_WORKS.ko.md](04_HOW_IT_WORKS.ko.md)**
*   *핵심 내용: Ingestion, Vector DB, Embedding Model 아키텍처*

### 5단계: 새로운 파일을 학습시키고 싶어요 (Maintenance)
새롭게 개발한 프로그램이나 문서를 AI가 알게 하려면 어떻게 해야 하는지 설명합니다.
👉 **[05_ADDING_NEW_PROJECT.ko.md](05_ADDING_NEW_PROJECT.ko.md)**
*   *핵심 내용: `PROCESS_DIRS` 업데이트 및 Ingestion 실행 방법*

---

## 📂 기타 참고 문서
*   **[99_NON_RAG_FOLDERS.ko.md](99_NON_RAG_FOLDERS.ko.md)**: 현재 프로젝트 폴더 구조 설명 (RAG 학습 범위와 비범위 구분)
