@echo off
REM =====================================================
REM SAP RAP MCP Server Launcher
REM =====================================================
REM
REM Description: Start MCP server in stdio mode
REM Usage: run start_mcp.bat
REM
REM =====================================================

chcp 65001 >nul
setlocal enabledelayedexpansion

echo.
echo =====================================================
echo   SAP RAP MCP Server (stdio mode)
echo =====================================================
echo.

cd /d D:\workspace\saprap\sap_rap_mcp

echo Starting MCP server...
echo Location: %CD%
echo.

python -m src.server

if errorlevel 1 (
    echo.
    echo ERROR: MCP server failed to start
    echo.
    echo Troubleshooting:
    echo   1. Check Python installation: python --version
    echo   2. Check dependencies: pip install -r requirements.txt
    echo   3. Check ChromaDB: dir chroma_db
    echo.
    pause
    exit /b 1
)

pause
