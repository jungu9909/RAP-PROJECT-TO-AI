# Start SAP RAP Pattern Analyzer HTTP Server
# 
# Usage: 
#   .\start_http_server.ps1
#   .\start_http_server.ps1 -Port 8080
#   .\start_http_server.ps1 -Host "0.0.0.0" -Port 8000

param(
    [string]$Host = "127.0.0.1",
    [int]$Port = 8000,
    [switch]$Reload
)

$ProjectDir = "D:\workspace\saprap\sap_rap_mcp"
$ErrorActionPreference = "Stop"

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "SAP RAP Pattern Analyzer HTTP Server" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "Project Directory: $ProjectDir"
Write-Host "Host: $Host"
Write-Host "Port: $Port"
Write-Host "API Documentation: http://localhost:$Port/docs"
Write-Host "================================================`n" -ForegroundColor Cyan

# Check Python installation
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "  Please install Python 3.8+ from https://www.python.org/" -ForegroundColor Yellow
    exit 1
}

# Change to project directory
Set-Location $ProjectDir

# Check dependencies
Write-Host "`nChecking dependencies..."
try {
    python -c "import fastapi, uvicorn" 2>&1 | Out-Null
    Write-Host "✓ Dependencies installed" -ForegroundColor Green
} catch {
    Write-Host "⚠ WARNING: Dependencies not found. Installing..." -ForegroundColor Yellow
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ ERROR: Failed to install dependencies" -ForegroundColor Red
        exit 1
    }
    Write-Host "✓ Dependencies installed" -ForegroundColor Green
}

# Build command arguments
$args = @("-m", "src", "--http", "--host", $Host, "--port", $Port)
if ($Reload) {
    $args += "--reload"
    Write-Host "`n⚠ Development mode: Auto-reload enabled" -ForegroundColor Yellow
}

Write-Host "`nStarting HTTP server on ${Host}:${Port}..."
Write-Host "Press Ctrl+C to stop the server`n" -ForegroundColor Yellow

# Start the server
try {
    python @args
} catch {
    Write-Host "`n✗ Server stopped with error: $_" -ForegroundColor Red
    exit 1
} finally {
    Write-Host "`nServer stopped." -ForegroundColor Gray
}
