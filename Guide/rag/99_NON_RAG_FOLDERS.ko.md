# 프로젝트 폴더 구조 설명 📂

효율적인 관리를 위해 프로젝트 폴더를 정리했습니다.
(일부 폴더는 사용 중인 파일이 있어 루트 경로에 남아있을 수 있습니다.)

## 1. 🏗️ projects/ (실제 개발 프로젝트)
*   **gs_rap/**: (핵심) SAP RAP 메인 프로젝트
*   **web_kiro/**: 웹 프론트엔드 관련
*   *(참고: `ZEACCOUNTING`, `zsport`는 루트 폴더에 위치)*

## 2. 📚 references/ (RAG 학습용 자료)
AI 에이전트가 참고하는 "교과서" 역할을 하는 폴더들입니다.
*   **abap-cheat-sheets/**: ABAP 문법 가이드
*   **SAP_RAP_SKILLS.markdown**: 핵심 학습 문서
*   **misc/**: 기타 참조 예제 (`examples`, `patterns`, `check`)
*   *(참고: `abap-platform-*` 관련 폴더들은 루트 폴더에 위치)*

## 3. 🛠️ scripts/ (유틸리티)
*   프로젝트 관리(`verify_*.py`), 분석(`analyze_*.py`) 등을 위한 스크립트 모음

## 4. 📦 data/
*   **exports/**: 데이터 내보내기 결과물

## 5. RAG 시스템 전용 (수정 금지)
*   **src/rag/**: RAG 엔진
*   **chroma_db/**: 벡터 데이터베이스
*   **Guide/rag/**: 가이드 문서