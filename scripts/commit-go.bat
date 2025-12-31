@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ========================================
echo Git 변경사항 자동 커밋 스크립트
echo ========================================
echo.

REM Git 상태 확인
git status >nul 2>&1
if errorlevel 1 (
    echo [오류] Git 저장소가 아닙니다.
    exit /b 1
)

REM 변경사항 확인
git diff --cached --quiet
if errorlevel 1 (
    set HAS_STAGED=1
) else (
    set HAS_STAGED=0
)

git diff --quiet
if errorlevel 1 (
    set HAS_UNSTAGED=1
) else (
    set HAS_UNSTAGED=0
)

if !HAS_STAGED!==0 if !HAS_UNSTAGED!==0 (
    echo [정보] 커밋할 변경사항이 없습니다.
    exit /b 0
)

echo [1단계] 변경된 파일 목록:
echo ----------------------------------------
git status --short
echo.

REM 모든 변경사항 스테이징
if !HAS_UNSTAGED!==1 (
    echo [2단계] 변경사항 스테이징 중...
    git add -A
    echo ✓ 스테이징 완료
    echo.
)

REM 변경사항 요약 생성
echo [3단계] 커밋 메시지 생성 중...
echo ----------------------------------------

REM 변경된 파일 통계
for /f "tokens=*" %%i in ('git diff --cached --numstat ^| find /c /v ""') do set FILE_COUNT=%%i
for /f "tokens=1" %%i in ('git diff --cached --numstat ^| powershell -command "$input | ForEach-Object { $_.Split()[0] } | Measure-Object -Sum | Select-Object -ExpandProperty Sum"') do set ADDITIONS=%%i
for /f "tokens=1" %%i in ('git diff --cached --numstat ^| powershell -command "$input | ForEach-Object { $_.Split()[1] } | Measure-Object -Sum | Select-Object -ExpandProperty Sum"') do set DELETIONS=%%i

REM 변경된 파일 타입 분석
set MSG_PARTS=
for /f "tokens=*" %%f in ('git diff --cached --name-only') do (
    set FILE=%%f
    echo !FILE! | findstr /i "\.ddls$" >nul && set HAS_CDS=1
    echo !FILE! | findstr /i "\.bdef$" >nul && set HAS_BDEF=1
    echo !FILE! | findstr /i "\.clas\.abap$" >nul && set HAS_CLASS=1
    echo !FILE! | findstr /i "\.ddlx$" >nul && set HAS_METADATA=1
    echo !FILE! | findstr /i "\.srvd$" >nul && set HAS_SERVICE=1
    echo !FILE! | findstr /i "\.md$" >nul && set HAS_DOC=1
    echo !FILE! | findstr /i "\.py$" >nul && set HAS_PYTHON=1
)

REM 커밋 메시지 구성
set COMMIT_MSG=

if defined HAS_CDS set COMMIT_MSG=!COMMIT_MSG!CDS View 
if defined HAS_BDEF set COMMIT_MSG=!COMMIT_MSG!Behavior 
if defined HAS_CLASS set COMMIT_MSG=!COMMIT_MSG!Class 
if defined HAS_METADATA set COMMIT_MSG=!COMMIT_MSG!UI Annotations 
if defined HAS_SERVICE set COMMIT_MSG=!COMMIT_MSG!Service 
if defined HAS_DOC set COMMIT_MSG=!COMMIT_MSG!Documentation 
if defined HAS_PYTHON set COMMIT_MSG=!COMMIT_MSG!Python 

if not defined COMMIT_MSG (
    set COMMIT_MSG=코드 
)

set COMMIT_MSG=!COMMIT_MSG!업데이트

REM 상세 정보 추가
set COMMIT_DETAIL=

set COMMIT_DETAIL=!COMMIT_DETAIL!- %FILE_COUNT%개 파일 변경
if defined ADDITIONS set COMMIT_DETAIL=!COMMIT_DETAIL!, +%ADDITIONS% 추가
if defined DELETIONS set COMMIT_DETAIL=!COMMIT_DETAIL!, -%DELETIONS% 삭제

echo.
echo 생성된 커밋 메시지:
echo ========================================
echo !COMMIT_MSG!
echo.
echo !COMMIT_DETAIL!
echo ========================================
echo.

REM 커밋 실행
echo [4단계] 커밋 실행 중...
git commit -m "!COMMIT_MSG!" -m "!COMMIT_DETAIL!"

if errorlevel 1 (
    echo [오류] 커밋 실패
    exit /b 1
)

echo.
echo ✓ 커밋 완료!
echo.
echo [5단계] 최근 커밋 정보:
echo ----------------------------------------
git log -1 --oneline
echo.

endlocal
