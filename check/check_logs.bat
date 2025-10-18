@echo off
echo ========================================
echo Claude Desktop MCP Server Logs Location
echo ========================================
echo.

set "LOG_PATH=%APPDATA%\Claude\logs"

echo MCP Server logs should be in:
echo %LOG_PATH%
echo.

if exist "%LOG_PATH%" (
    echo ✓ Log directory exists
    echo.
    echo Recent log files:
    dir /B /O-D "%LOG_PATH%\mcp*.log" 2>nul | more
    echo.
    echo Opening log directory...
    explorer "%LOG_PATH%"
) else (
    echo ✗ Log directory not found
    echo Please check: %APPDATA%\Claude\logs
)

echo.
echo ========================================
pause
