param(
    [Parameter(Mandatory=$true)] [string] $Path
)

if (-not (Test-Path $Path)) { Write-Error "File not found: $Path"; exit 2 }

$bytes = [System.IO.File]::ReadAllBytes($Path)

function Count-Hangul([string]$s) {
    return ([regex]::Matches($s,'[\uAC00-\uD7AF]')).Count
}

# Try multiple decodings
$candidates = @{}

# UTF-8
try { $utf8 = [System.Text.Encoding]::UTF8.GetString($bytes); $candidates['utf-8'] = Count-Hangul $utf8 } catch { $candidates['utf-8'] = 0 }

# UTF-16 LE
try { $u16 = [System.Text.Encoding]::Unicode.GetString($bytes); $candidates['utf-16le'] = Count-Hangul $u16 } catch { $candidates['utf-16le'] = 0 }

# CP949 (Korean)
try { $cp949 = [System.Text.Encoding]::GetEncoding(949).GetString($bytes); $candidates['cp949'] = Count-Hangul $cp949 } catch { $candidates['cp949'] = 0 }

# ASCII (fallback)
try { $ascii = [System.Text.Encoding]::ASCII.GetString($bytes); $candidates['ascii'] = Count-Hangul $ascii } catch { $candidates['ascii'] = 0 }

Write-Host "Hangul counts by encoding:"
$candidates.GetEnumerator() | Sort-Object -Property Value -Descending | ForEach-Object { Write-Host "  $($_.Name): $($_.Value)" }

$best = $candidates.GetEnumerator() | Sort-Object -Property Value -Descending | Select-Object -First 1
Write-Host "Chosen encoding: $($best.Name)"

switch ($best.Name) {
    'utf-8' { $text = $utf8 }
    'utf-16le' { $text = $u16 }
    'cp949' { $text = $cp949 }
    default { $text = $utf8 }
}

# Write back as UTF-8 with BOM
$utf8bom = New-Object System.Text.UTF8Encoding $true
[System.IO.File]::WriteAllText($Path, $text, $utf8bom)
Write-Host "Rewrote $Path as UTF-8 with BOM using best guess ($($best.Name))."
