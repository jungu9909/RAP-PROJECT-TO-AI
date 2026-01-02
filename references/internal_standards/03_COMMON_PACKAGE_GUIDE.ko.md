# 공통 패키지 구현 가이드 (Z_COMMON_CORE) 📦

이 문서는 시스템 전반에서 재사용되는 공통 오브젝트의 상세 명세와 구현 방법을 정의합니다. 모든 신규 프로젝트는 이 패키지의 오브젝트를 재사용하여 데이터 정규화와 일관성을 유지해야 합니다.

---

## 1. 개요
*   **패키지명**: `Z_COMMON_CORE`
*   **목적**: 중복 개발 방지, 표준화된 데이터 모델 제공, RAP 프레임워크와의 호환성 확보.
*   **Clean Core 준수**: 모든 공통 요소는 Cloud-ready ABAP 형식을 따릅니다.

---

## 2. 도메인 (Domains) - 데이터의 본질 정의

| 도메인명 | 기술적 특성 | 설명 | 고정값 (Fixed Values) |
| :--- | :--- | :--- | :--- |
| `Z_STATUS` | CHAR 1 | 시스템 공통 상태 | `A`: 활성(Active), `I`: 비활성(Inactive), `X`: 삭제(Deleted) |
| `Z_FLAG` | CHAR 1 | Boolean 플래그 | `X`: Yes, ` `: No |
| `Z_MSG_TYP` | CHAR 1 | 메시지 타입 | `S`: Success, `E`: Error, `W`: Warning, `I`: Info |

---

## 3. 데이터 엘리먼트 (Data Elements) - 의미 부여

| 명칭 | 도메인 | 필드 레이블 (한글) | 용도 |
| :--- | :--- | :--- | :--- |
| `Z_STATUS` | `Z_DO_STATUS` | 상태 코드 | 문서나 마스터의 업무 상태 |
| `Z_FLAG` | `Z_DO_FLAG` | 체크 여부 | 스위치나 체크박스 용도 |
| `Z_DESC_S` | CHAR 40 | 설명(단문) | 짧은 명칭이나 레이블 |
| `Z_DESC_L` | CHAR 100 | 설명(장문) | 상세 내용 기술 |
| `Z_REASON` | CHAR 200 | 사유 | 승인 거절 사유, 취소 사유 등 |

---

## 4. 스트럭처 (Structures) - 필드 그룹화

### 4.1. `Z_ST_ADMIN_FIELDS` (RAP 관리 필드)
모든 RAP 기반 테이블은 이 구조체를 **반드시 INCLUDE** 하거나 해당 필드를 포함해야 합니다.

```abap
STRUCTURE z_st_admin_fields {
  created_by            : abp_creation_user;
  created_at            : abp_creation_tstmpl;
  last_changed_by       : abp_locinst_last_changed_user;
  last_changed_at       : abp_lastchange_tstmpl;
  local_last_changed_at : abp_locinst_last_changed_tstmpl;
}
```
*   **매핑 가이드**: RAP Behavior Definition에서 `mapping for ... { ... }` 시 자동 매핑용으로 사용.

### 4.2. `Z_ST_RETURN` (로직 반환 형식)
Action이나 메서드 처리 결과를 일관되게 반환하기 위해 사용합니다.

*   `success` : `Z_FLAG`
*   `message` : `Z_DESC_L`
*   `msg_type`: `Z_MSG_TYP`

---

## 5. 테이블 (Tables) - 공통 마스터 및 설정

### 5.1. `Z_A_APP_CONFIG` (애플리케이션 설정)
코드를 수정하지 않고 시스템 동작을 제어하기 위한 Key-Value 테이블입니다.

| 필드명 | Key | 데이터 엘리먼트 | 설명 |
| :--- | :--- | :--- | :--- |
| `CLIENT` | **X** | MANDT | 클라이언트 |
| `CONFIG_KEY` | **X** | CHAR 30 | 설정 식별자 (예: MAX_RETRY) |
| `CONFIG_VALUE` | | CHAR 255 | 설정 값 |
| `DESCRIPTION` | | `Z_DESC_L` | 설정 용도 설명 |

---

## 6. 개발자 가이드 (How to use)

### 6.1. 신규 테이블 생성 시
반드시 `Z_ST_ADMIN_FIELDS`를 포함하여 생성하십시오. 이를 통해 RAP의 `Managed` 기능을 100% 활용할 수 있습니다.

```sql
/* 예시 코드 */
define table z_a_travel {
  key client      : mandt;
  key travel_id   : z_travel_id;
  ... 비즈니스 필드 ...
  include z_st_admin_fields; // 공통 관리 필드 포함
}
```

### 6.2. 도메인 고정값 활용
상태 값을 비교할 때 리터럴('A', 'I')을 사용하지 말고, 가능한 경우 Interface Class를 정의하여 상수로 관리하십시오. (`Z_CL_COMMON_CONSTANTS=>STATUS-ACTIVE`)

---

## 7. AI 에이전트 준수 사항
1. 사용자가 "데이터 모델 제안"을 요청하면 위 공통 오브젝트를 먼저 제시하십시오.
2. 모든 예제 코드에서 `Z_ST_ADMIN_FIELDS`가 누락되지 않도록 체크하십시오.
3. Clean Core 원칙에 따라 표준 데이터 엘리먼트(예: `UNAME`, `TIMESTAMP`) 대신 Cloud용 데이터 엘리먼트(`ABP_...`)를 사용하도록 장려하십시오.
