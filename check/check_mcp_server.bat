@echo off
echo ========================================
echo MCP Server Process Check
echo ========================================
echo.

echo Checking for Python processes running MCP server...
tasklist /FI "IMAGENAME eq python.exe" /V | findstr /I "sap_rap_mcp"

echo.
echo ========================================
echo If you see processes above, MCP server is running
echo To restart: Close Claude Desktop completely and reopen
echo ========================================
pause
