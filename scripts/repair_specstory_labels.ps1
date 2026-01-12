param(
    [Parameter(Mandatory=$true)] [string] $Path
)

if (-not (Test-Path $Path)) { Write-Error "File not found: $Path"; exit 2 }

$text = Get-Content -Path $Path -Raw -Encoding UTF8

$lines = $text -split "`r?`n"

$indices = @()
for ($i=0; $i -lt $lines.Length; $i++) {
    if ($lines[$i].StartsWith('### ')) { $indices += $i }
}

$outBuilder = New-Object System.Text.StringBuilder

for ($j=0; $j -lt $indices.Count; $j++) {
    $start = $indices[$j]
    $end = if ($j -lt $indices.Count - 1) { $indices[$j+1] - 1 } else { $lines.Length - 1 }
    $block = $lines[$start..$end]
    $header = $block[0].Trim()

    # question line (first non-empty after header)
    $idx = 1
    while ($idx -lt $block.Length -and $block[$idx].Trim() -eq '') { $idx++ }
    $qLine = if ($idx -lt $block.Length) { $block[$idx].Trim() } else { '' }
    $idx++
    while ($idx -lt $block.Length -and $block[$idx].Trim() -eq '') { $idx++ }
    $cLine = if ($idx -lt $block.Length) { $block[$idx].Trim() } else { '' }
    $idx++

    $answerLines = @()
    for (; $idx -lt $block.Length; $idx++) {
        if ($block[$idx].Trim() -eq '---') { break }
        $answerLines += $block[$idx]
    }
    $answer = ($answerLines -join "`n").Trim()

    function AfterLastColon([string]$s) {
        if ($s.Contains(':')) { return $s.Substring($s.LastIndexOf(':') + 1).Trim() } else { return $s.Trim() }
    }

    $q = AfterLastColon $qLine
    $c = AfterLastColon $cLine

    [void]$outBuilder.AppendLine($header)
    [void]$outBuilder.AppendLine("**질문:** $q")
    [void]$outBuilder.AppendLine("**컨텍스트:** $c")
    [void]$outBuilder.AppendLine("**답변:**")
    [void]$outBuilder.AppendLine("")
    if ($answer -ne '') { [void]$outBuilder.AppendLine($answer) }
    [void]$outBuilder.AppendLine("---")
}

$out = $outBuilder.ToString()
[System.IO.File]::WriteAllText($Path, $out, (New-Object System.Text.UTF8Encoding $true))
Write-Host "Repaired labels in $Path"
