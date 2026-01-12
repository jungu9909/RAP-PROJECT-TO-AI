param(
    [Parameter(Mandatory=$true)] [string] $Path
)

if (-not (Test-Path $Path)) { Write-Error "File not found: $Path"; exit 2 }

$lines = Get-Content -Path $Path -Raw -Encoding UTF8 -ErrorAction Stop -Split "`r?`n"

$out = New-Object System.Collections.Generic.List[string]
$i = 0
while ($i -lt $lines.Length) {
    $line = $lines[$i]
    if ($line.StartsWith('### ')) {
        $out.Add($line)
        $i++
        # find question line
        while ($i -lt $lines.Length -and $lines[$i].Trim() -eq '') { $out.Add($lines[$i]); $i++ }
        if ($i -lt $lines.Length) {
            $l = $lines[$i]
            if ($l -match ':') { $rest = $l.Substring($l.IndexOf(':') + 1).Trim() } else { $rest = $l.Trim() }
            $out.Add("**질문:** $rest")
            $i++
        }
        # context line
        while ($i -lt $lines.Length -and $lines[$i].Trim() -eq '') { $out.Add($lines[$i]); $i++ }
        if ($i -lt $lines.Length) {
            $l = $lines[$i]
            if ($l -match ':') { $rest = $l.Substring($l.IndexOf(':') + 1).Trim() } else { $rest = $l.Trim() }
            $out.Add("**컨텍스트:** $rest")
            $i++
        }
        # answer label
        $out.Add("**답변:**")
        $out.Add("")
        # collect answer lines until '---' or next header
        while ($i -lt $lines.Length -and -not $lines[$i].StartsWith('---') -and -not $lines[$i].StartsWith('### ')) {
            $out.Add($lines[$i])
            $i++
        }
        # add separator if present
        if ($i -lt $lines.Length -and $lines[$i].Trim() -eq '---') { $out.Add('---'); $i++ }
    } else {
        $out.Add($line)
        $i++
    }
}

[System.IO.File]::WriteAllLines($Path, $out, (New-Object System.Text.UTF8Encoding $true))
Write-Host "Normalized labels in $Path"
