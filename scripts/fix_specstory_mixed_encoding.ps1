param(
    [Parameter(Mandatory=$true)] [string] $Path
)

if (-not (Test-Path $Path)) { Write-Error "File not found: $Path"; exit 2 }

$bytes = [System.IO.File]::ReadAllBytes($Path)

# Split into lines by 0x0A (LF), keep CR if present
$lines = New-Object System.Collections.Generic.List[byte[]]
$current = New-Object System.Collections.Generic.List[byte]
for ($i=0; $i -lt $bytes.Length; $i++) {
    $b = $bytes[$i]
    $current.Add($b)
    if ($b -eq 0x0A) {
        $lines.Add($current.ToArray())
        $current = New-Object System.Collections.Generic.List[byte]
    }
}
if ($current.Count -gt 0) { $lines.Add($current.ToArray()) }

function Count-Hangul([string]$s) { return ([regex]::Matches($s,'[\uAC00-\uD7AF]')).Count }
function Count-Replacement([string]$s) { return ([regex]::Matches($s, [char]0xFFFD)).Count }

$outBuilder = New-Object System.Text.StringBuilder

foreach ($lb in $lines) {
    # Candidate 1: direct UTF-8
    try { $t_utf8 = [System.Text.Encoding]::UTF8.GetString($lb) } catch { $t_utf8 = '' }
    $r_utf8 = Count-Replacement $t_utf8
    $h_utf8 = Count-Hangul $t_utf8

    # Candidate 2: direct CP949
    try { $t_cp949 = [System.Text.Encoding]::GetEncoding(949).GetString($lb) } catch { $t_cp949 = '' }
    $r_cp949 = Count-Replacement $t_cp949
    $h_cp949 = Count-Hangul $t_cp949

    # Candidate 3: double-encoded (UTF8 -> Latin1 bytes -> CP949)
    try {
        $s_utf8 = [System.Text.Encoding]::UTF8.GetString($lb)
        $latin1 = [System.Text.Encoding]::GetEncoding(28591).GetBytes($s_utf8)
        $t_double = [System.Text.Encoding]::GetEncoding(949).GetString($latin1)
    } catch { $t_double = '' }
    $r_double = Count-Replacement $t_double
    $h_double = Count-Hangul $t_double

    # Choose by minimal replacements, then maximal Hangul
    $candidates = @(
        @{name='utf8'; text=$t_utf8; repl=$r_utf8; hangul=$h_utf8},
        @{name='cp949'; text=$t_cp949; repl=$r_cp949; hangul=$h_cp949},
        @{name='double'; text=$t_double; repl=$r_double; hangul=$h_double}
    )

    $best = $candidates | Sort-Object -Property @{Expression={ $_.repl }}, @{Expression={ -$_.hangul }} | Select-Object -First 1
    [void]$outBuilder.Append($best.text)
}

$result = $outBuilder.ToString()

# Write back as UTF-8 with BOM
$utf8bom = New-Object System.Text.UTF8Encoding $true
[System.IO.File]::WriteAllText($Path, $result, $utf8bom)
Write-Host "Rewrote $Path with per-line detection and UTF-8 BOM (including double-encoding recovery)."
