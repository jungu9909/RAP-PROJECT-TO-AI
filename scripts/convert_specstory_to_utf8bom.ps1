<#
Re-encode all .specstory markdown files to UTF-8 with BOM.

Usage:
  pwsh .\scripts\convert_specstory_to_utf8bom.ps1

This will read each .md file as text using the system default encoding and re-write it as UTF-8 with BOM.
If your files are already UTF-8 but displayed garbled, try this script to normalize encoding.
#>

$base = Join-Path -Path (Get-Location) -ChildPath '.specstory'
if (-not (Test-Path $base)) { Write-Host 'No .specstory folder found.'; exit 0 }

$files = Get-ChildItem -Path $base -Recurse -Include *.md -File
foreach ($f in $files) {
    try {
        $text = Get-Content -Path $f.FullName -Raw -Encoding Default
        $utf8enc = New-Object System.Text.UTF8Encoding $true
        [System.IO.File]::WriteAllText($f.FullName, $text, $utf8enc)
        Write-Host "Re-encoded: $($f.FullName)"
    } catch {
        Write-Warning "Failed: $($f.FullName) - $_"
    }
}

Write-Host 'Done.'
