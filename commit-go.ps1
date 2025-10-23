# PowerShell 버전 - UTF-8 지원 향상
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Git 변경사항 자동 커밋 스크립트" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Git 상태 확인
try {
    git status | Out-Null
} catch {
    Write-Host "[오류] Git 저장소가 아닙니다." -ForegroundColor Red
    exit 1
}

# 변경사항 확인
$hasStagedChanges = -not (git diff --cached --quiet; $?)
$hasUnstagedChanges = -not (git diff --quiet; $?)

if (-not $hasStagedChanges -and -not $hasUnstagedChanges) {
    Write-Host "[정보] 커밋할 변경사항이 없습니다." -ForegroundColor Yellow
    exit 0
}

Write-Host "[1단계] 변경된 파일 목록:" -ForegroundColor Green
Write-Host "----------------------------------------"
git status --short
Write-Host ""

# 모든 변경사항 스테이징
if ($hasUnstagedChanges) {
    Write-Host "[2단계] 변경사항 스테이징 중..." -ForegroundColor Green
    git add -A
    Write-Host "✓ 스테이징 완료" -ForegroundColor Green
    Write-Host ""
}

# 변경사항 요약 생성
Write-Host "[3단계] 커밋 메시지 생성 중..." -ForegroundColor Green
Write-Host "----------------------------------------"

# 변경된 파일 통계
$stats = git diff --cached --numstat
$fileCount = ($stats | Measure-Object).Count
$additions = ($stats | ForEach-Object { ($_ -split '\s+')[0] } | Where-Object { $_ -match '^\d+$' } | Measure-Object -Sum).Sum
$deletions = ($stats | ForEach-Object { ($_ -split '\s+')[1] } | Where-Object { $_ -match '^\d+$' } | Measure-Object -Sum).Sum

# 변경된 파일 타입 분석
$changedFiles = git diff --cached --name-only
$fileTypes = @()

if ($changedFiles -match '\.ddls$') { $fileTypes += "CDS View" }
if ($changedFiles -match '\.bdef$') { $fileTypes += "Behavior" }
if ($changedFiles -match '\.clas\.abap$') { $fileTypes += "Class" }
if ($changedFiles -match '\.ddlx$') { $fileTypes += "UI Annotations" }
if ($changedFiles -match '\.srvd$') { $fileTypes += "Service" }
if ($changedFiles -match '\.md$') { $fileTypes += "Documentation" }
if ($changedFiles -match '\.py$') { $fileTypes += "Python" }
if ($changedFiles -match '\.bat$|\.ps1$') { $fileTypes += "Script" }

# 커밋 메시지 구성
if ($fileTypes.Count -gt 0) {
    $commitMsg = ($fileTypes -join ", ") + " 업데이트"
} else {
    $commitMsg = "코드 업데이트"
}

# 상세 정보 추가
$commitDetail = "- $fileCount 개 파일 변경"
if ($additions) { $commitDetail += ", +$additions 추가" }
if ($deletions) { $commitDetail += ", -$deletions 삭제" }

Write-Host ""
Write-Host "생성된 커밋 메시지:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host $commitMsg -ForegroundColor White
Write-Host ""
Write-Host $commitDetail -ForegroundColor Gray
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 커밋 실행
Write-Host "[4단계] 커밋 실행 중..." -ForegroundColor Green
git commit -m $commitMsg -m $commitDetail

if ($LASTEXITCODE -ne 0) {
    Write-Host "[오류] 커밋 실패" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "✓ 커밋 완료!" -ForegroundColor Green
Write-Host ""
Write-Host "[5단계] 최근 커밋 정보:" -ForegroundColor Green
Write-Host "----------------------------------------"
git log -1 --oneline
Write-Host ""
