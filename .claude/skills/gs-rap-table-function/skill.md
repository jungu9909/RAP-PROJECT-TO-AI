---
name: GS RAP Table Function
description: Generate Table Function CDS with AMDP implementation for complex data processing. Use when complex SQL logic, aggregations, or HANA-optimized queries are needed.
---

# GS RAP Table Function Skill

이 스킬은 회사의 Table Function + AMDP 패턴을 구현합니다. HANA SQL Script를 사용한 복잡한 데이터 처리 로직을 구현할 때 사용합니다.

## When to Use

- 복잡한 SQL 로직이 필요할 때
- HANA 최적화된 쿼리가 필요할 때
- 여러 테이블을 조인하고 집계해야 할 때
- 파라미터 기반 동적 쿼리가 필요할 때
- CDS View만으로는 표현이 어려운 비즈니스 로직이 있을 때

## Pattern Components

### 1. Table Function Definition (CDS)

**기본 구조:**
```cds
@EndUserText.label: 'Table Function for [목적]'
@ClientHandling.algorithm: #SESSION_VARIABLE
@ClientHandling.type: #CLIENT_DEPENDENT
define table function ZI_ENTITY_TF
  with parameters
    p_param1 : abap.dats,
    p_param2 : abap.char(10)
returns
{
  client      : abap.clnt;
  key_field1  : abap.char(100);
  key_field2  : abap.char(100);
  field1      : abap.char(100);
  field2      : abap.int4;
  @Semantics.quantity.unitOfMeasure: 'unit'
  amount      : abap.quan(31,14);
  unit        : abap.unit(3);
}
implemented by method
  zcl_entity=>get_data;
```

**실제 예시 1 - Criticality 계산:**
```cds
@EndUserText.label: 'Table Function for CRITICALITY'
@ClientHandling.algorithm: #SESSION_VARIABLE
@ClientHandling.type: #CLIENT_DEPENDENT
define table function ZI_DUEMATLIST02_TF
  with parameters
    p_curr_date : zgsdecm0120
returns
{
  client                    : abap.clnt;
  material                  : abap.char(100);
  plant                     : abap.char(100);
  batch                     : abap.char(100);
  supplier                  : abap.char(100);
  BatchBySupplier           : abap.char(15);
  Customer                  : kunnr;
  InventorySpecialStockType : sobkz;
  storagelocation           : abap.char(100);
  remaining_days            : abap.int4;
  statuscode                : abap.char(100);
  statustext                : abap.char(100);
  MatlDocLatestPostgDate    : abap.dats;
}
implemented by method
  zcl_duematlist02=>get_remainingdays;
```

**실제 예시 2 - 재고 집계:**
```cds
@EndUserText.label: 'Table Function for 재고타입별 수량합계 계산'
@ClientHandling.algorithm: #SESSION_VARIABLE
@ClientHandling.type: #CLIENT_DEPENDENT
define table function ZI_SUMSTOCK_TF
  with parameters
    p_curr_date : zgsdecm0120
returns
{
  client                    : abap.clnt;
  material                  : abap.char(100);
  plant                     : abap.char(100);
  storagelocation           : abap.char(100);
  batch                     : abap.char(100);
  supplier                  : abap.char(100);
  suppliername              : abap.char(100);
  manufacturedate           : abap.dats;
  shelflifeexpirationdate   : abap.dats;
  totalshelflife            : abap.int4;
  remaining_days            : abap.int4;
  materialbaseunit          : abap.unit(3);
  searchdate                : abap.dats;
  progressrate              : abap.dec(10,2);
  statuscode                : abap.char(100);
  statustext                : abap.char(100);
  @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
  availableStock            : abap.quan(31,14);
  @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
  qualityInspectionStock    : abap.quan(31,14);
  @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
  blockedStock              : abap.quan(31,14);
  @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
  restrictedStock           : abap.quan(31,14);
  MatlDocLatestPostgDate    : abap.dats;
  ProductDescription        : abap.char(100);
  ProductType               : abap.char(10);
  MaterialTypeName          : abap.char(100);
  customer                  : abap.char(100);
  customerName              : abap.char(100);
  InventorySpecialStockType : abap.char(10);
}
implemented by method
  zcl_duematlist02=>get_sumstock;
```

### 2. AMDP Implementation Class

**클래스 정의:**
```abap
CLASS zcl_entity DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_amdp_marker_hdb.

    CLASS-METHODS:
      get_data FOR TABLE FUNCTION zi_entity_tf,
      get_aggregated FOR TABLE FUNCTION zi_entity_aggr_tf.

  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.

CLASS zcl_entity IMPLEMENTATION.

  METHOD get_data BY DATABASE FUNCTION
    FOR HDB LANGUAGE SQLSCRIPT
    OPTIONS READ-ONLY
    USING zi_base_view zi_master_view.

    " AMDP 로직 구현
    lt_base = SELECT * FROM zi_base_view
              WHERE date_field = :p_param1;

    lt_result = SELECT
                  b.key_field1,
                  b.key_field2,
                  b.field1,
                  m.field2
                FROM :lt_base AS b
                LEFT OUTER JOIN zi_master_view AS m
                  ON b.key_field1 = m.key_field1;

    RETURN SELECT
             session_context('CLIENT') AS client,
             key_field1,
             key_field2,
             field1,
             field2
           FROM :lt_result;

  ENDMETHOD.

ENDCLASS.
```

**실제 예시 - get_remainingdays:**
```abap
CLASS zcl_duematlist02 DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_amdp_marker_hdb.

    CLASS-METHODS:
      get_remainingdays FOR TABLE FUNCTION zi_duematlist02_tf,
      get_sumstock FOR TABLE FUNCTION zi_sumstock_tf.

  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.

CLASS zcl_duematlist02 IMPLEMENTATION.

  METHOD get_remainingdays BY DATABASE FUNCTION
    FOR HDB LANGUAGE SQLSCRIPT
    OPTIONS READ-ONLY
    USING zi_duematlist01 zi_criticality01 zi_productstorage_2.

    " 기본 데이터 조회
    lt_duematlist2 = SELECT duemat01.*
                     FROM zi_duematlist01 AS duemat01
                     LEFT OUTER JOIN zi_productstorage_2 AS prdstrg
                       ON duemat01.Product = prdstrg.Product
                     WHERE prdstrg.TotalShelfLife != 0;

    " Criticality 기준 조회
    lt_criticality = SELECT criticality, daysfrom, daysto, remarks
                     FROM zi_criticality01
                     WHERE deleteflag IS NULL OR deleteflag <> 'X';

    " 잔여일 계산
    lt_base = SELECT
                material,
                plant,
                batch,
                supplier,
                BatchBySupplier,
                Customer,
                InventorySpecialStockType,
                storagelocation,
                days_between(to_date(:p_curr_date), shelflifeexpirationdate) AS remaining_days,
                MatlDocLatestPostgDate
              FROM :lt_duematlist2;

    " Criticality 매칭
    lt_final = SELECT
                 b.material,
                 b.plant,
                 b.batch,
                 b.supplier,
                 b.BatchBySupplier,
                 b.Customer,
                 b.InventorySpecialStockType,
                 b.storagelocation,
                 b.remaining_days,
                 c.criticality AS statuscode,
                 c.remarks AS statustext,
                 b.MatlDocLatestPostgDate
               FROM :lt_base AS b
               LEFT OUTER JOIN :lt_criticality AS c
                 ON b.remaining_days BETWEEN c.daysfrom AND c.daysto;

    " Client 추가하여 반환
    RETURN SELECT
             session_context('CLIENT') AS client,
             material,
             plant,
             batch,
             supplier,
             BatchBySupplier,
             Customer,
             InventorySpecialStockType,
             storagelocation,
             remaining_days,
             statuscode,
             statustext,
             MatlDocLatestPostgDate
           FROM :lt_final;

  ENDMETHOD.

  METHOD get_sumstock BY DATABASE FUNCTION
    FOR HDB LANGUAGE SQLSCRIPT
    OPTIONS READ-ONLY
    USING zi_duematlist02.

    " 기준일 이전 데이터만 조회
    lt_base = SELECT DISTINCT *
              FROM zi_duematlist02(p_curr_date => :p_curr_date)
              WHERE MatlDocLatestPostgDate <= :p_curr_date;

    " 재고 타입별 집계
    lt_result = SELECT
                  material,
                  plant,
                  storagelocation,
                  batch,
                  supplier,
                  suppliername,
                  manufacturedate,
                  shelflifeexpirationdate,
                  totalshelflife,
                  remaining_days,
                  materialbaseunit,
                  searchdate,
                  progressrate,
                  statuscode,
                  statustext,
                  MatlDocLatestPostgDate,
                  ProductDescription,
                  ProductType,
                  MaterialTypeName,
                  customer,
                  customerName,
                  InventorySpecialStockType,
                  SUM(availableStock) AS availableStock,
                  SUM(qualityInspectionStock) AS qualityInspectionStock,
                  SUM(blockedStock) AS blockedStock,
                  SUM(restrictedStock) AS restrictedStock
                FROM :lt_base
                GROUP BY
                  material, plant, storagelocation, batch, supplier,
                  suppliername, manufacturedate, shelflifeexpirationdate,
                  totalshelflife, remaining_days, materialbaseunit,
                  searchdate, progressrate, statuscode, statustext,
                  MatlDocLatestPostgDate, ProductDescription, ProductType,
                  MaterialTypeName, customer, customerName,
                  InventorySpecialStockType;

    " Client 추가하여 반환
    RETURN SELECT
             session_context('CLIENT') AS client,
             material,
             plant,
             storagelocation,
             batch,
             supplier,
             suppliername,
             manufacturedate,
             shelflifeexpirationdate,
             totalshelflife,
             remaining_days,
             materialbaseunit,
             searchdate,
             progressrate,
             statuscode,
             statustext,
             availableStock,
             qualityInspectionStock,
             blockedStock,
             restrictedStock,
             MatlDocLatestPostgDate,
             ProductDescription,
             ProductType,
             MaterialTypeName,
             customer,
             customerName,
             InventorySpecialStockType
           FROM :lt_result;

  ENDMETHOD.

ENDCLASS.
```

### 3. Table Function 사용 in CDS View

**파라미터 전달:**
```cds
define root view entity ZI_ENTITY
  with parameters
    p_date : abap.dats
  as select from ZI_ENTITY_TF( p_curr_date: $parameters.p_date )
{
  key material,
  key batch,
      remaining_days,
      statuscode,
      statustext
}
```

**Association 사용:**
```cds
define root view entity ZI_MAIN
  with parameters
    p_date : abap.dats
  as select from ZI_BASE
  association [1..1] to ZI_ENTITY_TF as _tf
    on  Main.material = _tf.material
    and Main.batch = _tf.batch
{
  key material,
  key batch,
      _tf( p_curr_date: $parameters.p_date ).statuscode,
      _tf( p_curr_date: $parameters.p_date ).statustext
}
```

## AMDP Key Patterns

### 1. Session Context for Client
```sqlscript
RETURN SELECT
  session_context('CLIENT') AS client,
  field1,
  field2
FROM :lt_result;
```

### 2. Internal Tables
```sqlscript
lt_base = SELECT * FROM view_name WHERE condition;
lt_result = SELECT * FROM :lt_base;  -- 내부 테이블 참조는 :prefix
```

### 3. Parameter Reference
```sqlscript
WHERE date_field = :p_param1  -- 파라미터 참조는 :prefix
```

### 4. Date Functions
```sqlscript
days_between(to_date(:p_curr_date), target_date) AS remaining_days
```

### 5. JOIN Patterns
```sqlscript
FROM :lt_base AS b
LEFT OUTER JOIN view_name AS m
  ON b.key = m.key
```

### 6. BETWEEN Condition
```sqlscript
WHERE remaining_days BETWEEN daysfrom AND daysto
```

### 7. Aggregation
```sqlscript
SELECT
  key_field,
  SUM(amount) AS total_amount,
  COUNT(*) AS count
FROM :lt_base
GROUP BY key_field
```

### 8. DISTINCT
```sqlscript
SELECT DISTINCT * FROM view_name
```

## Best Practices

### 1. READ-ONLY Option
항상 `OPTIONS READ-ONLY` 사용:
```abap
METHOD get_data BY DATABASE FUNCTION
  FOR HDB LANGUAGE SQLSCRIPT
  OPTIONS READ-ONLY
  USING ...
```

### 2. USING Clause
사용하는 모든 CDS View를 명시:
```abap
USING zi_view1 zi_view2 zi_view3
```

### 3. Client Handling
```cds
@ClientHandling.algorithm: #SESSION_VARIABLE
@ClientHandling.type: #CLIENT_DEPENDENT
```

### 4. 명명 규칙
- Table Function CDS: `ZI_[ENTITY]_TF`
- AMDP Class: `zcl_[entity]`
- Method: `get_[purpose]`

### 5. Return 구조
항상 `client` 필드를 첫 번째로 반환:
```sqlscript
RETURN SELECT
  session_context('CLIENT') AS client,
  -- other fields
```

### 6. Parameter Type
파라미터는 도메인 타입 사용:
```cds
p_curr_date : zgsdecm0120  -- 도메인 타입
```

### 7. Semantics Annotations
수량 필드는 단위 지정:
```cds
@Semantics.quantity.unitOfMeasure: 'unit_field'
amount : abap.quan(31,14);
```

## Common Use Cases

### 1. Criticality 계산
- 날짜 차이 계산
- Range 기반 상태 매칭
- 동적 색상 코드 반환

### 2. 재고 집계
- 여러 재고 타입 합산
- 파라미터 기준일 기반 필터링
- GROUP BY 집계

### 3. 복잡한 조인
- 여러 테이블 조인
- 조건부 조인
- Association 대체

### 4. 동적 계산
- 진척률 계산
- 비율 계산
- 파생 필드 생성

## Implementation Checklist

새로운 Table Function 구현 시:

- [ ] Table Function CDS 정의 (ZI_*_TF)
- [ ] Return 구조 정의 (client 필드 포함)
- [ ] Parameter 정의
- [ ] @ClientHandling annotations 추가
- [ ] AMDP Class 생성 (zcl_*)
- [ ] if_amdp_marker_hdb interface 구현
- [ ] METHOD ... FOR TABLE FUNCTION 정의
- [ ] USING clause에 사용 View 명시
- [ ] SQL Script 로직 구현
- [ ] session_context('CLIENT') 추가
- [ ] 호출하는 CDS View 생성
- [ ] 파라미터 전달 확인

## Testing

### F8 실행 (CDS View)
```cds
-- ZI_ENTITY_TF를 직접 실행할 수 없음
-- 호출하는 View를 통해 테스트

define root view entity ZI_TEST
  as select from ZI_ENTITY_TF( p_curr_date: '20250107' )
{
  *
}
```

### ABAP Console (if_oo_adt_classrun)
```abap
CLASS zcl_test DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
ENDCLASS.

CLASS zcl_test IMPLEMENTATION.
  METHOD if_oo_adt_classrun~main.
    SELECT * FROM zi_entity_tf( p_curr_date = @sy-datum )
      INTO TABLE @DATA(lt_result)
      UP TO 10 ROWS.

    out->write( lt_result ).
  ENDMETHOD.
ENDCLASS.
```

## Error Handling

### Common Errors

1. **Missing USING clause:**
```
Error: Unknown object 'ZI_VIEW'
Solution: Add to USING clause
```

2. **Client mismatch:**
```
Error: CLIENT column missing
Solution: Add session_context('CLIENT')
```

3. **Parameter type mismatch:**
```
Error: Type mismatch for parameter
Solution: Check domain type consistency
```

4. **Syntax error in SQL Script:**
```
Error: SQL Syntax error
Solution: Check semicolons, quotes, table aliases
```

## Example Usage

사용자: "만료일까지 남은 일수를 계산하고, Criticality 테이블의 기준에 따라 상태코드를 반환하는 Table Function을 만들어주세요"

Assistant should:
1. ZI_DUEMATLIST_TF Table Function CDS 생성
2. Parameter p_curr_date 정의
3. Return 구조 정의 (remaining_days, statuscode, statustext)
4. zcl_duematlist AMDP Class 생성
5. get_remainingdays method 구현
6. days_between 함수로 잔여일 계산
7. Criticality 테이블과 BETWEEN 조인
8. session_context('CLIENT') 추가

## Important Notes

- Table Function은 CDS View에서만 호출 가능 (ABAP에서 직접 호출 불가)
- AMDP는 HANA DB에서만 실행됨
- SQL Script는 ABAP 문법과 다름 (세미콜론, 따옴표 주의)
- 성능 최적화를 위해 내부 테이블 변수 적극 활용
- 복잡한 로직은 여러 내부 테이블로 단계별 처리
- USING clause 누락 시 런타임 에러 발생
- 파라미터는 반드시 호출 시 전달해야 함
