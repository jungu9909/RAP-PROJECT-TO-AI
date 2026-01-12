param(
    [Parameter(Mandatory=$true)] [string] $Question,
    [Parameter(Mandatory=$false)] [string] $Context = '',
    [Parameter(Mandatory=$true)] [string] $Answer,
    [string] $BaseDir = '.specstory',
    [switch] $Post,
    [string] $ApiUrl,
    [string] $ApiToken
)

# Monthly folder (yyyy-MM) and daily file (yyyy-MM-dd.md)
$month = (Get-Date).ToString('yyyy-MM')
$dayFile = (Get-Date).ToString('yyyy-MM-dd') + '.md'
$monthDir = Join-Path -Path $BaseDir -ChildPath $month
if (-not (Test-Path -Path $monthDir)) { New-Item -ItemType Directory -Path $monthDir -Force | Out-Null }
$filePath = Join-Path -Path $monthDir -ChildPath $dayFile

$now = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
 $entry = @"
### $now
**질문:** $Question
**컨텍스트:** $Context
**답변:**

$Answer

"@

$bytes = [System.Text.Encoding]::UTF8.GetBytes($entry)
if (-not (Test-Path -Path $filePath)) {
    $bom = [System.Text.Encoding]::UTF8.GetPreamble()
    [System.IO.File]::WriteAllBytes($filePath, $bom + $bytes)
} else {
    [System.IO.File]::AppendAllText($filePath, $entry, [System.Text.Encoding]::UTF8)
}
Write-Host "Appended entry to $filePath"
Add-Content -Path $filePath -Value $entry -Encoding UTF8
Write-Host "Appended entry to $filePath"

if ($Post.IsPresent) {
    if (-not $ApiUrl) { Write-Error "--ApiUrl required when using --Post"; exit 1 }
    if (-not $ApiToken) { Write-Error "--ApiToken required when using --Post"; exit 1 }

    $payload = @{ date = (Get-Date).ToString('o'); question = $Question; context = $Context; answer = $Answer } | ConvertTo-Json -Depth 4
    try {
        $resp = Invoke-RestMethod -Uri $ApiUrl -Method Post -Headers @{ Authorization = "Bearer $ApiToken"; 'Content-Type' = 'application/json' } -Body $payload
        Write-Host "Posted to SpecStory: $($resp | ConvertTo-Json -Compress)"
    } catch {
        Write-Error "Failed to POST to SpecStory: $_"
    }
}
