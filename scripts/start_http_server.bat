@echo off
REM Start SAP RAP Pattern Analyzer HTTP Server
REM
REM Usage: start_http_server.bat [port]
REM Example: start_http_server.bat 8080

setlocal

set PROJECT_DIR=D:\workspace\saprap\sap_rap_mcp
set DEFAULT_PORT=8000

REM Get port from argument or use default
set PORT=%1
if "%PORT%"=="" set PORT=%DEFAULT_PORT%

echo ================================================
echo SAP RAP Pattern Analyzer HTTP Server
echo ================================================
echo Project Directory: %PROJECT_DIR%
echo Port: %PORT%
echo API Documentation: http://localhost:%PORT%/docs
echo ================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Change to project directory
cd /d %PROJECT_DIR%

REM Check if requirements are installed
echo Checking dependencies...
python -c "import fastapi, uvicorn" >nul 2>&1
if errorlevel 1 (
    echo WARNING: Dependencies not found. Installing...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

echo Starting HTTP server on port %PORT%...
echo Press Ctrl+C to stop the server
echo.

REM Start the server
python -m src --http --port %PORT%

REM This will only be reached if server exits
echo.
echo Server stopped.
pause
