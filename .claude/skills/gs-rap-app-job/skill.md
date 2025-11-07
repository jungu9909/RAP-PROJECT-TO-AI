---
name: GS RAP Application Job
description: Generate Application Job Catalog class for scheduled tasks, email notifications, and background processing. Use when implementing batch jobs, scheduled reports, or automated notifications.
---

# GS RAP Application Job Skill

이 스킬은 회사의 Application Job Catalog 패턴을 구현합니다. 정기 실행 작업, 이메일 발송, 배치 처리 등에 사용합니다.

## When to Use

- 정기적으로 실행되는 배치 작업이 필요할 때
- 자동 이메일 알림을 보내야 할 때
- 데이터 집계 및 리포트를 스케줄링해야 할 때
- 백그라운드에서 대량 데이터 처리가 필요할 때
- Application Job을 ADT에서 등록하고 관리해야 할 때

## Pattern Components

### 1. Application Job Class Structure

```abap
CLASS zcl_job_name DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    " Application Job 필수 Interface
    INTERFACES if_apj_dt_exec_object.
    INTERFACES if_apj_rt_exec_object.

    " 테스트용 Interface (선택)
    INTERFACES if_oo_adt_classrun.

  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.

CLASS zcl_job_name IMPLEMENTATION.

  METHOD if_apj_dt_exec_object~get_parameters.
    " 파라미터 정의
  ENDMETHOD.

  METHOD if_apj_rt_exec_object~execute.
    " 실제 실행 로직
  ENDMETHOD.

  METHOD if_oo_adt_classrun~main.
    " F9 테스트용 로직
  ENDMETHOD.

ENDCLASS.
```

### 2. Parameter Definition

**get_parameters Method:**
```abap
METHOD if_apj_dt_exec_object~get_parameters.
  et_parameter_def = VALUE #(
    ( selname = 'DOMAIN'
      kind = if_apj_dt_exec_object=>parameter
      datatype = 'C'
      length = 200
      param_text = 'Domain'
      changeable_ind = abap_true
      mandatory_ind = abap_true
      list_ind = abap_false )

    ( selname = 'P_DATE'
      kind = if_apj_dt_exec_object=>parameter
      datatype = 'D'
      length = 8
      param_text = '기준일'
      changeable_ind = abap_true
      mandatory_ind = abap_false
      list_ind = abap_false )
  ).
ENDMETHOD.
```

**Parameter Types:**
- `parameter`: 단일 파라미터
- `select_option`: Range 파라미터 (LOW-HIGH)

**Common Datatypes:**
- `'C'`: Character (length 지정 필요)
- `'D'`: Date (length = 8)
- `'N'`: Numeric text
- `'I'`: Integer
- `'P'`: Packed number

### 3. Execute Method Pattern

**기본 구조:**
```abap
METHOD if_apj_rt_exec_object~execute.
  " 1. 파라미터 읽기
  LOOP AT it_parameters INTO DATA(l_parameter).
    CASE l_parameter-selname.
      WHEN 'DOMAIN'.
        DATA(lv_domain) = l_parameter-low.
      WHEN 'P_DATE'.
        DATA(lv_date) = l_parameter-low.
    ENDCASE.
  ENDLOOP.

  " 2. 기본값 설정
  IF lv_domain IS INITIAL.
    lv_domain = 'default.domain.com'.
  ENDIF.

  IF lv_date IS INITIAL.
    lv_date = cl_abap_context_info=>get_system_date( ).
  ENDIF.

  " 3. 비즈니스 로직 실행
  " ...

ENDMETHOD.
```

### 4. Email Sending Pattern

**회사 표준 이메일 발송:**
```abap
METHOD if_apj_rt_exec_object~execute.
  DATA: lv_mail_subject  TYPE cl_bcs_mail_message=>ty_subject,
        lv_mail_content  TYPE string,
        lv_mail_table    TYPE string,
        lv_system_date   TYPE d,
        lv_curr_date_str TYPE string.

  " 기준일 설정
  lv_system_date = cl_abap_context_info=>get_system_date( ).
  lv_curr_date_str = |{ lv_system_date+0(4) }-{ lv_system_date+4(2) }-{ lv_system_date+6(2) }|.

  " 데이터 조회
  SELECT material, batch, remaining_days, availableStock
    FROM zc_duematlistfinal( p_curr_date = @lv_system_date )
    WITH PRIVILEGED ACCESS
    WHERE remaining_days <= 30
      AND remaining_days >= 1
    INTO TABLE @DATA(lt_data).

  " HTML 테이블 생성
  lv_mail_table = build_html_table( lt_data ).

  " 메일 제목
  lv_mail_subject = |[SAP] 자재 만료일 데일리 { lv_system_date } 일자|.

  " 메일 본문
  lv_mail_content = |<h1>안녕하세요,</h1>| &&
                    |<p>만료일 관리 알림 메일입니다.</p>| &&
                    |<a href="https://{ lv_domain }/ui#ShelfLife-manage?p_curr_date={ lv_curr_date_str }">바로가기</a>| &&
                    |<p></p>| &&
                    lv_mail_table.

  " 수신자 조회
  SELECT * FROM zi_emailreceiver01
    INTO TABLE @DATA(lt_receivers).

  " 이메일 발송
  LOOP AT lt_receivers INTO DATA(ls_receiver).
    send_email(
      iv_address = ls_receiver-useremail
      iv_subject = lv_mail_subject
      iv_content = lv_mail_content
    ).
  ENDLOOP.

ENDMETHOD.
```

### 5. HTML Table Builder

**HTML 테이블 생성 패턴:**
```abap
METHOD build_html_table.
  DATA lv_table TYPE string.

  " 테이블 헤더
  lv_table = |<table border="1" cellpadding="4" cellspacing="0" | &&
             |style="border-collapse:collapse;font-family:Arial;font-size:12px;">| &&
             |<thead style="background:#f2f2f2;">| &&
             |<tr>| &&
               |<th>자재번호</th>| &&
               |<th>배치</th>| &&
               |<th>잔여일</th>| &&
               |<th>가용재고</th>| &&
             |</tr></thead><tbody>|.

  " 데이터 행
  LOOP AT it_data ASSIGNING FIELD-SYMBOL(<row>).
    lv_table &&= |<tr>| &&
                 |<td>{ escape( val = <row>-material format = cl_abap_format=>e_html_text ) }</td>| &&
                 |<td>{ escape( val = <row>-batch format = cl_abap_format=>e_html_text ) }</td>| &&
                 |<td style="text-align:right;">{ <row>-remaining_days }</td>| &&
                 |<td style="text-align:right;">{ <row>-availableStock NUMBER = USER }</td>| &&
                 |</tr>|.
  ENDLOOP.

  lv_table &&= |</tbody></table>|.

  RETURN lv_table.
ENDMETHOD.
```

**날짜 포맷:**
```abap
|<td>{ COND string( WHEN <row>-date IS INITIAL
                     THEN ''
                     ELSE |{ <row>-date DATE = ISO }| ) }</td>|
```

**숫자 포맷:**
```abap
|<td style="text-align:right;">{ <row>-amount NUMBER = USER }</td>|
```

**조건부 포맷:**
```abap
|<td>{ COND string( WHEN <row>-amount IS INITIAL
                     THEN '0.000'
                     ELSE |{ <row>-amount }| ) }</td>|
```

### 6. Email Sending with BCS

**기본 이메일 발송:**
```abap
METHOD send_email.
  DATA(lv_address) = iv_address.

  TRY.
      " 메일 인스턴스 생성
      DATA(lo_mail) = cl_bcs_mail_message=>create_instance( ).

      " 수신자 추가
      lo_mail->add_recipient( iv_address = lv_address ).

      " 메일 제목
      lo_mail->set_subject( iv_subject ).

      " 중요도 및 민감도
      lo_mail->set_importance( cl_bcs_mail_message=>importance-low ).
      lo_mail->set_sensitivity( cl_bcs_mail_message=>sensitivity-confidential ).

      " HTML 본문
      lo_mail->set_main( cl_bcs_mail_textpart=>create_instance(
        iv_content = iv_content
        iv_content_type = 'text/html'
      ) ).

      " 발송
      DATA(lr_result) = lo_mail->send( ).

      " 상태 확인
      DATA: ls_mail_status TYPE cl_bcs_mail_message=>tys_email_status,
            lt_statuses    TYPE cl_bcs_mail_message=>tyt_status.

      TRY.
          lr_result->get_email_status(
            IMPORTING
              es_mail_status = ls_mail_status
              et_recipients_statuses = lt_statuses
          ).
        CATCH cx_bcs_mail INTO DATA(lcx_status_err).
          ls_mail_status-send_status = 'f'.
          ls_mail_status-status_message = lcx_status_err->get_text( ).
      ENDTRY.

      " 로그 저장
      log_email_status(
        iv_address = lv_address
        iv_subject = iv_subject
        iv_content = iv_content
        is_status = ls_mail_status
      ).

    CATCH cx_bcs_mail INTO DATA(lo_bcs_error).
      " 실패 로그
      log_email_failure(
        iv_address = lv_address
        iv_subject = iv_subject
        iv_content = iv_content
        iv_error = lo_bcs_error->get_text( )
      ).
  ENDTRY.
ENDMETHOD.
```

### 7. Email Log Table

**로그 테이블 정의:**
```cds
@EndUserText.label : 'application job database table'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm0130 {
  key client        : abap.clnt not null;
  key identifier    : sysuuid_x16 not null;
  mail_subject      : abap.char(200);
  mail_content      : abap.char(1000);
  mail_receiver     : abap.char(1000);
  send_status       : abap.char(10);
  status_detail     : abap.char(1000);
  jobdate           : abap.dats;
  jobtime           : abap.tims;
}
```

**로그 저장:**
```abap
METHOD log_email_status.
  TRY.
      DATA(ls_log) = VALUE ztgsmm0130(
        identifier    = cl_system_uuid=>create_uuid_x16_static( )
        mail_subject  = iv_subject
        mail_content  = iv_content
        mail_receiver = iv_address
        send_status   = is_status-send_status
        status_detail = is_status-status_message
        jobdate       = cl_abap_context_info=>get_system_date( )
        jobtime       = cl_abap_context_info=>get_system_time( )
      ).

      INSERT ztgsmm0130 FROM @ls_log.
      COMMIT WORK.

    CATCH cx_uuid_error INTO DATA(lx_error).
      " Silent error - logging should not break the job
  ENDTRY.
ENDMETHOD.
```

### 8. Testing with if_oo_adt_classrun

**F9 테스트 실행:**
```abap
METHOD if_oo_adt_classrun~main.
  " 테스트 파라미터 설정
  DATA(lv_domain) = 'test.domain.com'.
  DATA(lv_date) = cl_abap_context_info=>get_system_date( ).

  " 데이터 조회 테스트
  SELECT material, batch, remaining_days
    FROM zc_duematlistfinal( p_curr_date = @lv_date )
    WITH PRIVILEGED ACCESS
    WHERE remaining_days <= 30
    INTO TABLE @DATA(lt_data)
    UP TO 10 ROWS.

  " 결과 출력
  out->write( |Found { lines( lt_data ) } records| ).
  out->write( lt_data ).

  " HTML 생성 테스트
  DATA(lv_html) = build_html_table( lt_data ).
  out->write( lv_html ).

ENDMETHOD.
```

## Complete Example

**Shelf Life Expiration Job:**
```abap
CLASS zcl_shelflife_expdt_jobcatlog DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_apj_dt_exec_object.
    INTERFACES if_apj_rt_exec_object.
    INTERFACES if_oo_adt_classrun.

  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.

CLASS zcl_shelflife_expdt_jobcatlog IMPLEMENTATION.

  METHOD if_apj_dt_exec_object~get_parameters.
    et_parameter_def = VALUE #(
      ( selname = 'DOMAIN'
        kind = if_apj_dt_exec_object=>parameter
        datatype = 'C'
        length = 200
        param_text = 'Domain'
        changeable_ind = abap_true
        mandatory_ind = abap_true
        list_ind = abap_false )
    ).
  ENDMETHOD.

  METHOD if_apj_rt_exec_object~execute.
    " 파라미터 읽기
    LOOP AT it_parameters INTO DATA(l_parameter).
      CASE l_parameter-selname.
        WHEN 'DOMAIN'.
          DATA(lv_domain) = l_parameter-low.
      ENDCASE.
    ENDLOOP.

    " 기본값
    IF lv_domain IS INITIAL.
      lv_domain = 'my423435.s4hana.cloud.sap'.
    ENDIF.

    " 변수 선언
    DATA: lv_mail_subject  TYPE cl_bcs_mail_message=>ty_subject,
          lv_mail_content  TYPE string,
          lv_mail_table    TYPE string,
          lv_system_date   TYPE d,
          lv_curr_date_str TYPE string.

    lv_system_date = cl_abap_context_info=>get_system_date( ).
    lv_curr_date_str = |{ lv_system_date+0(4) }-{ lv_system_date+4(2) }-{ lv_system_date+6(2) }|.

    " 데이터 조회
    SELECT material, batch, remaining_days,
           SUM( availableStock ) AS availableStock
      FROM zc_duematlistfinal( p_curr_date = @lv_system_date )
      WITH PRIVILEGED ACCESS
      WHERE remaining_days <= 30
        AND remaining_days >= 1
      GROUP BY material, batch, remaining_days
      ORDER BY remaining_days
      INTO TABLE @DATA(lt_data).

    " HTML 테이블 생성
    lv_mail_table = |<table border="1" cellpadding="4" cellspacing="0" | &&
                    |style="border-collapse:collapse;font-family:Arial;font-size:12px;">| &&
                    |<thead style="background:#f2f2f2;">| &&
                    |<tr>| &&
                      |<th>자재번호</th>| &&
                      |<th>배치</th>| &&
                      |<th>잔여일</th>| &&
                      |<th>가용재고</th>| &&
                    |</tr></thead><tbody>|.

    LOOP AT lt_data ASSIGNING FIELD-SYMBOL(<row>).
      lv_mail_table &&= |<tr>| &&
                        |<td>{ escape( val = <row>-material format = cl_abap_format=>e_html_text ) }</td>| &&
                        |<td>{ escape( val = <row>-batch format = cl_abap_format=>e_html_text ) }</td>| &&
                        |<td style="text-align:right;">{ <row>-remaining_days }</td>| &&
                        |<td style="text-align:right;">{ <row>-availableStock NUMBER = USER }</td>| &&
                        |</tr>|.
    ENDLOOP.

    lv_mail_table &&= |</tbody></table>|.

    " 메일 제목 및 본문
    lv_mail_subject = |[SAP] 자재 만료일 데일리 { lv_system_date } 일자|.
    lv_mail_content = |<h1>안녕하세요,</h1>| &&
                      |<p>만료일 관리 알림에 대한 메일입니다.</p>| &&
                      |<a href="https://{ lv_domain }/ui#ShelfLife-manage?p_curr_date={ lv_curr_date_str }">바로가기</a>| &&
                      |<p></p>| &&
                      lv_mail_table.

    " 수신자 조회
    SELECT * FROM zi_emailreceiver01
      INTO TABLE @DATA(lt_receivers).

    " 이메일 발송
    LOOP AT lt_receivers INTO DATA(ls_receiver).
      IF ls_receiver-useremail IS INITIAL.
        CONTINUE.
      ENDIF.

      DATA(lv_address) = ls_receiver-useremail.

      TRY.
          DATA(lo_mail) = cl_bcs_mail_message=>create_instance( ).
          lo_mail->add_recipient( iv_address = lv_address ).
          lo_mail->set_subject( lv_mail_subject ).
          lo_mail->set_importance( cl_bcs_mail_message=>importance-low ).
          lo_mail->set_sensitivity( cl_bcs_mail_message=>sensitivity-confidential ).
          lo_mail->set_main( cl_bcs_mail_textpart=>create_instance(
            iv_content = lv_mail_content
            iv_content_type = 'text/html'
          ) ).

          DATA(lr_result) = lo_mail->send( ).

          " 상태 확인
          DATA: ls_mail_status TYPE cl_bcs_mail_message=>tys_email_status.

          TRY.
              lr_result->get_email_status(
                IMPORTING es_mail_status = ls_mail_status
              ).
            CATCH cx_bcs_mail INTO DATA(lcx_err).
              ls_mail_status-send_status = 'f'.
              ls_mail_status-status_message = lcx_err->get_text( ).
          ENDTRY.

          " 로그 저장
          TRY.
              DATA(ls_log) = VALUE ztgsmm0130(
                identifier    = cl_system_uuid=>create_uuid_x16_static( )
                mail_subject  = lv_mail_subject
                mail_content  = lv_mail_content
                mail_receiver = lv_address
                send_status   = ls_mail_status-send_status
                status_detail = ls_mail_status-status_message
                jobdate       = cl_abap_context_info=>get_system_date( )
                jobtime       = cl_abap_context_info=>get_system_time( )
              ).

              INSERT ztgsmm0130 FROM @ls_log.
              COMMIT WORK.

            CATCH cx_uuid_error.
              " Silent error
          ENDTRY.

        CATCH cx_bcs_mail INTO DATA(lo_error).
          " 실패 로그
          TRY.
              DATA(ls_failed) = VALUE ztgsmm0130(
                identifier    = cl_system_uuid=>create_uuid_x16_static( )
                mail_subject  = lv_mail_subject
                mail_content  = lv_mail_content
                mail_receiver = lv_address
                send_status   = 'f'
                status_detail = lo_error->get_text( )
                jobdate       = cl_abap_context_info=>get_system_date( )
                jobtime       = cl_abap_context_info=>get_system_time( )
              ).

              INSERT ztgsmm0130 FROM @ls_failed.
              COMMIT WORK.

            CATCH cx_uuid_error.
              " Silent error
          ENDTRY.
      ENDTRY.
    ENDLOOP.

  ENDMETHOD.

  METHOD if_oo_adt_classrun~main.
    " F9 테스트용 로직 (위 execute와 유사)
  ENDMETHOD.

ENDCLASS.
```

## Job Registration in ADT

### 1. Job Catalog Entry 생성
- ADT에서 Application Job 생성
- Class: zcl_shelflife_expdt_jobcatlog
- Name: Z_SHELFLIFE_EXPDT_JOB
- Description: 자재 만료일 데일리 알림

### 2. Job Template 생성
- 파라미터 기본값 설정
- 실행 주기 설정 (매일, 매주 등)

### 3. Job 스케줄링
- Fiori App "Application Jobs" 사용
- 또는 ADT에서 직접 스케줄 등록

## Best Practices

### 1. Error Handling
- Try-Catch로 모든 예외 처리
- 로그는 조용히 실패 (Silent Fail)
- Job 중단 방지

### 2. Performance
- WITH PRIVILEGED ACCESS 사용 시 주의
- 대량 데이터는 패키지 단위로 처리
- 커밋은 적절한 단위로

### 3. Email
- HTML Escape 사용 (`escape( ... format = cl_abap_format=>e_html_text )`)
- 수신자 없을 때 처리
- 발송 상태 로깅

### 4. Parameter
- 기본값 제공
- 필수/선택 명확히 구분
- 사용자 친화적 텍스트

### 5. Testing
- if_oo_adt_classrun으로 F9 테스트
- 소량 데이터로 먼저 테스트
- 이메일은 테스트 계정으로

## Implementation Checklist

- [ ] Job Class 생성 (zcl_*_jobcatlog)
- [ ] if_apj_dt_exec_object, if_apj_rt_exec_object 구현
- [ ] get_parameters 파라미터 정의
- [ ] execute 비즈니스 로직 구현
- [ ] 이메일 로그 테이블 생성 (필요 시)
- [ ] HTML 테이블 생성 로직
- [ ] 이메일 발송 로직
- [ ] 에러 핸들링 및 로깅
- [ ] if_oo_adt_classrun~main 테스트 로직
- [ ] ADT에서 Job Catalog Entry 생성
- [ ] Job Template 설정
- [ ] 스케줄 등록 및 테스트

## Common Patterns

### 1. Daily Report
- 매일 특정 시간 실행
- 데이터 집계 후 이메일 발송
- 로그 저장

### 2. Data Cleanup
- 주기적으로 오래된 데이터 삭제
- 로그 아카이빙
- 통계 생성

### 3. Notification
- 특정 조건 만족 시 알림
- 다중 수신자 지원
- HTML 포맷 이메일

### 4. Integration
- 외부 시스템 연동
- 파일 생성 및 전송
- API 호출

## Important Notes

- Application Job은 BTP ABAP Environment에서 제공하는 기능
- Classic ABAP의 Background Job과 다름
- if_apj_* interfaces는 필수 구현
- 파라미터는 런타임에 사용자가 입력 가능
- 이메일 발송은 cl_bcs_mail_message 사용
- HTML 이메일 지원
- 로그는 별도 테이블에 저장 권장
- Job 실행 이력은 Fiori App에서 확인
