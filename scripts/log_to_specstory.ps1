param(
    [Parameter(Mandatory=$true)] [string] $Question,
    [Parameter(Mandatory=$false)] [string] $Context = '',
    [Parameter(Mandatory=$true)] [string] $Answer,
    [string] $HistoryPath = '.specstory/history.md',
    [switch] $Post,
    [string] $ApiUrl,
    [string] $ApiToken
)

# Ensure directory exists
$dir = Split-Path -Path $HistoryPath -Parent
if (-not (Test-Path -Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }

$now = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
 $entry = @"
### $now
**질문:** $Question
**컨텍스트:** $Context
**답변:**

$Answer

"@

$bytes = [System.Text.Encoding]::UTF8.GetBytes($entry)
if (-not (Test-Path -Path $HistoryPath)) {
    $bom = [System.Text.Encoding]::UTF8.GetPreamble()
    [System.IO.File]::WriteAllBytes($HistoryPath, $bom + $bytes)
} else {
    [System.IO.File]::AppendAllText($HistoryPath, $entry, [System.Text.Encoding]::UTF8)
}
Write-Host "Appended entry to $HistoryPath"
Add-Content -Path $HistoryPath -Value $entry -Encoding UTF8
Write-Host "Appended entry to $HistoryPath"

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
