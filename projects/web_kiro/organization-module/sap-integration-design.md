# SAP 회사코드 마스터데이터와 조직모듈 연동 설계

## 개요

SAP에서 동기화된 회사코드 마스터데이터(`company_codes_master`)와 조직모듈의 회사 테이블(`org_companies`)을 연동하여 데이터 일관성을 유지하고, 중복 관리를 방지하는 통합 설계입니다.

## 현재 상황 분석

### 1. SAP 회사코드 마스터데이터

- **테이블**: `company_codes_master`
- **API**: `/api/masterdata/company-codes`
- **특징**: SAP에서 동기화된 기준정보
- **주요 필드**:
  - `company_code`: SAP 회사코드
  - `company_code_name`: 회사명
  - `currency`: 통화
  - `country`: 국가
  - `city_name`: 도시
  - `is_active`: 활성 상태
  - `sync_date`: 동기화 일시

### 2. 조직모듈 회사 테이블

- **테이블**: `org_companies` (예정)
- **특징**: 조직 관리용 확장 정보
- **주요 필드**:
  - `company_code`: 회사코드 (SAP 연동 키)
  - `company_name`: 회사명
  - `security_level`: 보안 레벨
  - `data_classification`: 데이터 분류
  - 기타 조직 관리 필드

## 통합 전략

### 전략 1: 참조 모델 (권장)

SAP 마스터데이터를 단일 진실 공급원(Single Source of Truth)으로 사용하고, 조직모듈에서는 참조만 유지합니다.

**장점**:

- 데이터 중복 최소화
- SAP 동기화 시 자동 반영
- 데이터 일관성 보장

**단점**:

- 조회 시 JOIN 필요
- 약간의 성능 오버헤드

**구조**:

```sql
-- org_companies 테이블은 company_code만 저장
CREATE TABLE org_companies (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  company_code VARCHAR(4) NOT NULL UNIQUE,  -- SAP 회사코드 참조
  security_level VARCHAR(20) NOT NULL DEFAULT 'INTERNAL',
  data_classification VARCHAR(20) NOT NULL DEFAULT 'NORMAL',
  -- 조직 관리 전용 필드들
  budget_responsible BOOLEAN DEFAULT true,
  approval_authority INTEGER DEFAULT 0,
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),

  -- SAP 마스터데이터 참조
  FOREIGN KEY (company_code) REFERENCES company_codes_master(company_code)
);
```

### 전략 2: 동기화 모델

SAP 마스터데이터를 조직모듈 테이블로 복사하여 독립적으로 관리합니다.

**장점**:

- 빠른 조회 성능
- SAP 의존성 감소
- 유연한 확장 가능

**단점**:

- 데이터 중복
- 동기화 로직 필요
- 일관성 유지 복잡

## 권장 구현: 하이브리드 접근

### 데이터베이스 스키마

```sql
-- 1. SAP 회사코드 마스터 (기존)
CREATE TABLE company_codes_master (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  company_code VARCHAR(4) NOT NULL UNIQUE,
  company_code_name VARCHAR(100) NOT NULL,
  currency VARCHAR(3),
  country VARCHAR(2),
  city_name VARCHAR(50),
  address_id VARCHAR(100),
  is_active BOOLEAN DEFAULT true,
  sync_date TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. 조직 회사 확장 정보
CREATE TABLE org_companies (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  company_code VARCHAR(4) NOT NULL UNIQUE,

  -- 조직 관리 전용 필드
  security_level VARCHAR(20) NOT NULL DEFAULT 'INTERNAL'
    CHECK (security_level IN ('PUBLIC', 'INTERNAL', 'CONFIDENTIAL')),
  data_classification VARCHAR(20) NOT NULL DEFAULT 'NORMAL'
    CHECK (data_classification IN ('NORMAL', 'SENSITIVE', 'RESTRICTED')),

  -- 추가 정보
  business_number VARCHAR(20),
  ceo_name VARCHAR(100),
  phone VARCHAR(20),

  -- 권한 및 설정
  budget_responsible BOOLEAN DEFAULT true,
  approval_authority INTEGER DEFAULT 0,

  -- 상태 관리
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  created_by UUID,
  updated_by UUID,

  -- SAP 마스터데이터 참조
  FOREIGN KEY (company_code)
    REFERENCES company_codes_master(company_code)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
);

-- 인덱스
CREATE INDEX idx_org_companies_code ON org_companies(company_code);
CREATE INDEX idx_org_companies_active ON org_companies(is_active);
CREATE INDEX idx_org_companies_security ON org_companies(security_level);
```

### 통합 뷰 생성

```sql
-- 회사 정보 통합 뷰
CREATE OR REPLACE VIEW v_org_companies_full AS
SELECT
  oc.id,
  oc.company_code,
  ccm.company_code_name AS company_name,
  ccm.currency,
  ccm.country,
  ccm.city_name,
  ccm.address_id,
  oc.security_level,
  oc.data_classification,
  oc.business_number,
  oc.ceo_name,
  oc.phone,
  oc.budget_responsible,
  oc.approval_authority,
  oc.is_active,
  ccm.sync_date AS sap_sync_date,
  oc.created_at,
  oc.updated_at,
  oc.created_by,
  oc.updated_by
FROM org_companies oc
INNER JOIN company_codes_master ccm
  ON oc.company_code = ccm.company_code
WHERE oc.is_active = true
  AND ccm.is_active = true;
```

## API 구현

### 1. 통합 회사 조회 API

```typescript
// app/api/org/companies/route.ts
import { NextRequest, NextResponse } from "next/server";
import supabase from "@/lib/supabase/server";

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    const page = parseInt(searchParams.get("page") || "1");
    const limit = parseInt(searchParams.get("limit") || "20");
    const search = searchParams.get("search") || "";
    const securityLevel = searchParams.get("security_level");

    // 통합 뷰에서 조회
    let query = supabase
      .from("v_org_companies_full")
      .select("*", { count: "exact" });

    // 검색 필터
    if (search) {
      query = query.or(
        `company_code.ilike.%${search}%,company_name.ilike.%${search}%`
      );
    }

    // 보안 레벨 필터
    if (securityLevel) {
      query = query.eq("security_level", securityLevel);
    }

    // 페이징
    const from = (page - 1) * limit;
    const to = from + limit - 1;
    query = query.range(from, to);

    const { data, error, count } = await query;

    if (error) throw error;

    return NextResponse.json({
      success: true,
      data,
      pagination: {
        page,
        limit,
        total: count || 0,
        totalPages: Math.ceil((count || 0) / limit),
      },
    });
  } catch (error: any) {
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    );
  }
}
```

### 2. 회사 등록 API (SAP 코드 검증)

```typescript
// app/api/org/companies/route.ts
export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { company_code, security_level, ...otherFields } = body;

    // 1. SAP 마스터데이터에 존재하는지 확인
    const { data: sapCompany, error: sapError } = await supabase
      .from("company_codes_master")
      .select("company_code, company_code_name, is_active")
      .eq("company_code", company_code)
      .eq("is_active", true)
      .single();

    if (sapError || !sapCompany) {
      return NextResponse.json(
        {
          success: false,
          error:
            "유효하지 않은 SAP 회사코드입니다. SAP 마스터데이터를 먼저 동기화해주세요.",
        },
        { status: 400 }
      );
    }

    // 2. 이미 등록된 회사인지 확인
    const { data: existing } = await supabase
      .from("org_companies")
      .select("id")
      .eq("company_code", company_code)
      .single();

    if (existing) {
      return NextResponse.json(
        { success: false, error: "이미 등록된 회사코드입니다." },
        { status: 409 }
      );
    }

    // 3. 조직 회사 등록
    const { data, error } = await supabase
      .from("org_companies")
      .insert({
        company_code,
        security_level: security_level || "INTERNAL",
        ...otherFields,
      })
      .select()
      .single();

    if (error) throw error;

    // 4. 통합 뷰에서 전체 정보 조회
    const { data: fullData } = await supabase
      .from("v_org_companies_full")
      .select("*")
      .eq("company_code", company_code)
      .single();

    return NextResponse.json({
      success: true,
      data: fullData,
      message: `${sapCompany.company_code_name} 회사가 등록되었습니다.`,
    });
  } catch (error: any) {
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    );
  }
}
```

### 3. SAP 회사코드 선택 컴포넌트

```typescript
// components/organization/SapCompanyCodeSelector.tsx
"use client"

import { useState, useEffect } from "react"
import { Combobox, ComboboxOption } from "@/components/ui/combobox"

interface SapCompanyCodeSelectorProps {
  value?: string
  onChange?: (companyCode: string) => void
  onCompanySelect?: (company: any) => void
  excludeRegistered?: boolean
}

export function SapCompanyCodeSelector({
  value,
  onChange,
  onCompanySelect,
  excludeRegistered = true,
}: SapCompanyCodeSelectorProps) {
  const [options, setOptions] = useState<ComboboxOption[]>([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    loadSapCompanyCodes()
  }, [excludeRegistered])

  const loadSapCompanyCodes = async () => {
    setLoading(true)
    try {
      // SAP 마스터데이터 조회
      const sapResponse = await fetch("/api/masterdata/company-codes?$top=1000")
      const sapData = await sapResponse.json()

      let availableCodes = sapData.data || []

      // 이미 등록된 회사코드 제외
      if (excludeRegistered) {
        const orgResponse = await fetch("/api/org/companies?limit=1000")
        const orgData = await orgResponse.json()
        const registeredCodes = new Set(
          (orgData.data || []).map((c: any) => c.company_code)
        )
        availableCodes = availableCodes.filter(
          (c: any) => !registeredCodes.has(c.code)
        )
      }

      // Combobox 옵션 형식으로 변환
      const comboboxOptions: ComboboxOption[] = availableCodes.map((company: any) => ({
        value: company.code,
        label: `${company.code} - ${company.name}`,
      }))

      setOptions(comboboxOptions)
    } catch (error) {
      console.error("SAP 회사코드 로드 실패:", error)
    } finally {
      setLoading(false)
    }
  }

  const handleChange = (selectedValue: string) => {
    onChange?.(selectedValue)

    // 선택된 회사 정보 전달
    const selectedCompany = options.find(opt => opt.value === selectedValue)
    if (selectedCompany && onCompanySelect) {
      onCompanySelect({
        code: selectedValue,
        name: selectedCompany.label.split(" - ")[1],
      })
    }
  }

  return (
    <Combobox
      options={options}
      value={value}
      onChange={handleChange}
      placeholder="SAP 회사코드 선택"
      emptyMessage={
        loading
          ? "로딩 중..."
          : excludeRegistered
          ? "등록 가능한 회사코드가 없습니다."
          : "회사코드가 없습니다."
      }
      searchable
    />
  )
}
```

## 데이터 동기화 전략

### 자동 동기화 트리거

```sql
-- SAP 마스터데이터 변경 시 조직 회사 정보 자동 업데이트
CREATE OR REPLACE FUNCTION sync_org_company_from_sap()
RETURNS TRIGGER AS $$
BEGIN
  -- SAP 회사코드가 비활성화되면 조직 회사도 비활성화
  IF NEW.is_active = false AND OLD.is_active = true THEN
    UPDATE org_companies
    SET is_active = false,
        updated_at = NOW()
    WHERE company_code = NEW.company_code;
  END IF;

  -- SAP 회사코드가 활성화되면 조직 회사도 활성화
  IF NEW.is_active = true AND OLD.is_active = false THEN
    UPDATE org_companies
    SET is_active = true,
        updated_at = NOW()
    WHERE company_code = NEW.company_code;
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_sync_org_company_from_sap
AFTER UPDATE ON company_codes_master
FOR EACH ROW
WHEN (OLD.is_active IS DISTINCT FROM NEW.is_active)
EXECUTE FUNCTION sync_org_company_from_sap();
```

### 수동 동기화 API

```typescript
// app/api/org/companies/sync/route.ts
export async function POST(request: NextRequest) {
  try {
    // 1. SAP 마스터데이터에서 활성 회사코드 조회
    const { data: sapCompanies, error: sapError } = await supabase
      .from("company_codes_master")
      .select("company_code, company_code_name, is_active")
      .eq("is_active", true);

    if (sapError) throw sapError;

    // 2. 조직 회사 테이블의 회사코드 조회
    const { data: orgCompanies, error: orgError } = await supabase
      .from("org_companies")
      .select("company_code, is_active");

    if (orgError) throw orgError;

    const orgCodesMap = new Map(
      orgCompanies?.map((c) => [c.company_code, c.is_active]) || []
    );

    const syncResults = {
      activated: [] as string[],
      deactivated: [] as string[],
      unchanged: [] as string[],
    };

    // 3. 동기화 처리
    for (const orgCompany of orgCompanies || []) {
      const sapExists = sapCompanies?.some(
        (s) => s.company_code === orgCompany.company_code && s.is_active
      );

      if (!sapExists && orgCompany.is_active) {
        // SAP에서 비활성화됨 -> 조직에서도 비활성화
        await supabase
          .from("org_companies")
          .update({ is_active: false, updated_at: new Date().toISOString() })
          .eq("company_code", orgCompany.company_code);

        syncResults.deactivated.push(orgCompany.company_code);
      } else if (sapExists && !orgCompany.is_active) {
        // SAP에서 활성화됨 -> 조직에서도 활성화
        await supabase
          .from("org_companies")
          .update({ is_active: true, updated_at: new Date().toISOString() })
          .eq("company_code", orgCompany.company_code);

        syncResults.activated.push(orgCompany.company_code);
      } else {
        syncResults.unchanged.push(orgCompany.company_code);
      }
    }

    return NextResponse.json({
      success: true,
      message: "동기화가 완료되었습니다.",
      results: syncResults,
    });
  } catch (error: any) {
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    );
  }
}
```

## 프론트엔드 통합

### 회사 등록 폼

```typescript
// components/organization/CompanyRegistrationForm.tsx
"use client"

import { useState } from "react"
import { useForm } from "react-hook-form"
import { SapCompanyCodeSelector } from "./SapCompanyCodeSelector"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Input } from "@/components/ui/input"

interface CompanyFormData {
  company_code: string
  security_level: "PUBLIC" | "INTERNAL" | "CONFIDENTIAL"
  data_classification: "NORMAL" | "SENSITIVE" | "RESTRICTED"
  business_number?: string
  ceo_name?: string
  phone?: string
}

export function CompanyRegistrationForm({ onSuccess }: { onSuccess?: () => void }) {
  const [selectedSapCompany, setSelectedSapCompany] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const { register, handleSubmit, setValue, watch } = useForm<CompanyFormData>({
    defaultValues: {
      security_level: "INTERNAL",
      data_classification: "NORMAL",
    },
  })

  const onSubmit = async (data: CompanyFormData) => {
    setLoading(true)
    try {
      const response = await fetch("/api/org/companies", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      })

      const result = await response.json()

      if (result.success) {
        alert(result.message)
        onSuccess?.()
      } else {
        alert(result.error)
      }
    } catch (error) {
      alert("회사 등록 중 오류가 발생했습니다.")
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <div>
        <Label>SAP 회사코드 *</Label>
        <SapCompanyCodeSelector
          value={watch("company_code")}
          onChange={(code) => setValue("company_code", code)}
          onCompanySelect={setSelectedSapCompany}
          excludeRegistered
        />
        {selectedSapCompany && (
          <p className="text-sm text-muted-foreground mt-1">
            선택된 회사: {selectedSapCompany.name}
          </p>
        )}
      </div>

      <div>
        <Label>보안 레벨 *</Label>
        <Select
          value={watch("security_level")}
          onValueChange={(value) => setValue("security_level", value as any)}
        >
          <SelectTrigger>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="PUBLIC">공개 (PUBLIC)</SelectItem>
            <SelectItem value="INTERNAL">내부 (INTERNAL)</SelectItem>
            <SelectItem value="CONFIDENTIAL">기밀 (CONFIDENTIAL)</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div>
        <Label>데이터 분류 *</Label>
        <Select
          value={watch("data_classification")}
          onValueChange={(value) => setValue("data_classification", value as any)}
        >
          <SelectTrigger>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="NORMAL">일반 (NORMAL)</SelectItem>
            <SelectItem value="SENSITIVE">민감 (SENSITIVE)</SelectItem>
            <SelectItem value="RESTRICTED">제한 (RESTRICTED)</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div>
        <Label>사업자등록번호</Label>
        <Input {...register("business_number")} placeholder="000-00-00000" />
      </div>

      <div>
        <Label>대표자명</Label>
        <Input {...register("ceo_name")} />
      </div>

      <div>
        <Label>대표 전화번호</Label>
        <Input {...register("phone")} placeholder="02-0000-0000" />
      </div>

      <Button type="submit" disabled={loading || !watch("company_code")}>
        {loading ? "등록 중..." : "회사 등록"}
      </Button>
    </form>
  )
}
```

## 구현 순서

### Phase 1: 데이터베이스 설정

1. ✅ `company_codes_master` 테이블 확인 (이미 존재)
2. `org_companies` 테이블 생성
3. 통합 뷰 `v_org_companies_full` 생성
4. 동기화 트리거 생성
5. 인덱스 및 제약조건 설정

### Phase 2: API 구현

1. GET `/api/org/companies` - 회사 목록 조회 (통합 뷰 사용)
2. POST `/api/org/companies` - 회사 등록 (SAP 코드 검증)
3. PUT `/api/org/companies/[id]` - 회사 정보 수정
4. DELETE `/api/org/companies/[id]` - 회사 삭제 (soft delete)
5. POST `/api/org/companies/sync` - SAP 동기화

### Phase 3: 컴포넌트 구현

1. `SapCompanyCodeSelector` - SAP 회사코드 선택
2. `CompanyRegistrationForm` - 회사 등록 폼
3. `CompanySelector` 업데이트 - 통합 뷰 데이터 사용
4. 회사 관리 페이지 구현

### Phase 4: 테스트 및 검증

1. SAP 마스터데이터 동기화 테스트
2. 회사 등록/수정/삭제 테스트
3. 자동 동기화 트리거 테스트
4. 통합 뷰 성능 테스트

## 주의사항

### 1. 데이터 일관성

- SAP 마스터데이터가 단일 진실 공급원
- `org_companies`는 SAP 코드 없이 생성 불가
- 외래키 제약조건으로 참조 무결성 보장

### 2. 동기화 정책

- SAP 비활성화 → 조직 자동 비활성화
- SAP 활성화 → 조직 수동 활성화 (관리자 승인)
- 삭제는 soft delete만 허용

### 3. 성능 고려사항

- 통합 뷰는 자주 조회되므로 인덱스 최적화 필수
- 대량 동기화 시 배치 처리 고려
- 캐싱 전략 수립 (Redis 등)

### 4. 보안

- SAP 마스터데이터 접근 권한 제어
- 조직 회사 등록은 관리자만 가능
- 감사 로그 기록

## 마이그레이션 가이드

### 기존 데이터가 있는 경우

```sql
-- 1. 기존 org_companies 데이터 백업
CREATE TABLE org_companies_backup AS
SELECT * FROM org_companies;

-- 2. SAP 코드 매핑 확인
SELECT
  oc.company_code,
  oc.company_name,
  ccm.company_code_name AS sap_name,
  CASE
    WHEN ccm.company_code IS NULL THEN 'SAP에 없음'
    WHEN ccm.is_active = false THEN 'SAP 비활성'
    ELSE '정상'
  END AS status
FROM org_companies oc
LEFT JOIN company_codes_master ccm
  ON oc.company_code = ccm.company_code;

-- 3. 매핑되지 않은 데이터 처리
-- (수동으로 SAP 코드 수정 또는 비활성화)

-- 4. 외래키 제약조건 추가
ALTER TABLE org_companies
ADD CONSTRAINT fk_org_companies_sap_code
FOREIGN KEY (company_code)
REFERENCES company_codes_master(company_code)
ON UPDATE CASCADE
ON DELETE RESTRICT;
```

## 예상 질문 및 답변

**Q: SAP에 없는 회사코드를 조직에 등록할 수 있나요?**
A: 아니요. 반드시 SAP 마스터데이터에 먼저 존재해야 합니다. SAP 동기화를 먼저 실행해주세요.

**Q: SAP에서 회사코드가 삭제되면 어떻게 되나요?**
A: 외래키 제약조건이 `ON DELETE RESTRICT`이므로 조직에서 사용 중인 회사코드는 SAP에서 삭제할 수 없습니다.

**Q: 회사명을 조직 모듈에서 변경할 수 있나요?**
A: 아니요. 회사명은 SAP 마스터데이터에서 관리되며, 조직 모듈에서는 읽기 전용입니다.

**Q: 성능 문제가 발생하면 어떻게 하나요?**
A: 통합 뷰 대신 materialized view를 사용하거나, 필요한 필드만 복사하는 동기화 모델로 전환할 수 있습니다.

## 다음 단계

이 설계를 바탕으로 다음 작업을 진행할 수 있습니다:

1. **Task 7**: 회사 관리 페이지 구현
   - SAP 통합 회사 등록 폼
   - 회사 목록 (통합 뷰 사용)
   - 동기화 기능

2. **Task 8**: 부서 관리 페이지 구현
   - 회사 선택 시 SAP 정보 표시
   - 부서 등록 시 회사 검증

3. **Task 9**: 직원 관리 페이지 구현
   - 부서 선택 시 회사 정보 표시
