# CDS View 관련 파일 목록 및 내용 추출 스크립트

$sourcePath = "D:\workspace\saprap\sap_rap_mcp\ZEACCOUNTING\src\zea_core\zea_cmm"
$outputPath = ".\cds_analysis"

# 출력 디렉토리 생성
New-Item -ItemType Directory -Force -Path $outputPath | Out-Null

# 파일 구조 저장
Write-Host "파일 구조 분석 중..."
Get-ChildItem -Path $sourcePath -Recurse | 
    Select-Object FullName, Extension, Length, LastWriteTime |
    Export-Csv -Path "$outputPath\file_structure.csv" -NoTypeInformation -Encoding UTF8

# 파일 타입별 개수
Write-Host "`n파일 타입별 개수:"
Get-ChildItem -Path $sourcePath -Recurse -File | 
    Group-Object Extension | 
    Select-Object Name, Count |
    Format-Table -AutoSize

# .ddls 파일 목록
Write-Host "`n.ddls 파일 목록:"
$ddlsFiles = Get-ChildItem -Path $sourcePath -Filter "*.ddls" -Recurse
$ddlsFiles | ForEach-Object { $_.Name }

# .asddls 파일 목록
Write-Host "`n.asddls 파일 목록:"
$asddlsFiles = Get-ChildItem -Path $sourcePath -Filter "*.asddls" -Recurse
$asddlsFiles | ForEach-Object { $_.Name }

# 샘플 파일 내용 추출 (각 타입별 1개씩)
Write-Host "`n샘플 파일 내용 추출 중..."

# Interface View 샘플
$interfaceView = $ddlsFiles | Where-Object { $_.Name -like "zi_*" } | Select-Object -First 1
if ($interfaceView) {
    Write-Host "Interface View 샘플: $($interfaceView.Name)"
    Get-Content $interfaceView.FullName | Out-File "$outputPath\sample_interface_view.ddls" -Encoding UTF8
    
    # 해당 .asddls 파일도 추출
    $asddlsFile = $interfaceView.FullName -replace '\.ddls$', '.asddls'
    if (Test-Path $asddlsFile) {
        Get-Content $asddlsFile | Out-File "$outputPath\sample_interface_view.asddls" -Encoding UTF8
    }
}

# Root View 샘플
$rootView = $ddlsFiles | Where-Object { $_.Name -like "zr_*" } | Select-Object -First 1
if ($rootView) {
    Write-Host "Root View 샘플: $($rootView.Name)"
    Get-Content $rootView.FullName | Out-File "$outputPath\sample_root_view.ddls" -Encoding UTF8
    
    $asddlsFile = $rootView.FullName -replace '\.ddls$', '.asddls'
    if (Test-Path $asddlsFile) {
        Get-Content $asddlsFile | Out-File "$outputPath\sample_root_view.asddls" -Encoding UTF8
    }
}

# Consumption View 샘플
$consumptionView = $ddlsFiles | Where-Object { $_.Name -like "zc_*" } | Select-Object -First 1
if ($consumptionView) {
    Write-Host "Consumption View 샘플: $($consumptionView.Name)"
    Get-Content $consumptionView.FullName | Out-File "$outputPath\sample_consumption_view.ddls" -Encoding UTF8
    
    $asddlsFile = $consumptionView.FullName -replace '\.ddls$', '.asddls'
    if (Test-Path $asddlsFile) {
        Get-Content $asddlsFile | Out-File "$outputPath\sample_consumption_view.asddls" -Encoding UTF8
    }
}

# Metadata Extension 샘플
$metadataExt = Get-ChildItem -Path $sourcePath -Filter "*.ddlx" -Recurse | Select-Object -First 1
if ($metadataExt) {
    Write-Host "Metadata Extension 샘플: $($metadataExt.Name)"
    Get-Content $metadataExt.FullName | Out-File "$outputPath\sample_metadata_extension.ddlx" -Encoding UTF8
    
    $asddlxFile = $metadataExt.FullName -replace '\.ddlx$', '.asddlx'
    if (Test-Path $asddlxFile) {
        Get-Content $asddlxFile | Out-File "$outputPath\sample_metadata_extension.asddlx" -Encoding UTF8
    }
}

# Behavior Definition 샘플
$bdef = Get-ChildItem -Path $sourcePath -Filter "*.bdef" -Recurse | Select-Object -First 1
if ($bdef) {
    Write-Host "Behavior Definition 샘플: $($bdef.Name)"
    Get-Content $bdef.FullName | Out-File "$outputPath\sample_behavior_definition.bdef" -Encoding UTF8
    
    $asbdefFile = $bdef.FullName -replace '\.bdef$', '.asbdef'
    if (Test-Path $asbdefFile) {
        Get-Content $asbdefFile | Out-File "$outputPath\sample_behavior_definition.asbdef" -Encoding UTF8
    }
}

Write-Host "`n완료! 결과는 $outputPath 폴더에 저장되었습니다."
Write-Host "`n다음 단계:"
Write-Host "1. $outputPath 폴더의 파일들을 확인하세요"
Write-Host "2. 특히 .asddls, .asddlx, .asbdef 파일의 구조를 확인하세요"
