@echo off
echo ========================================
echo   Resume Shortlisting Application
echo   Starting Servers...
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.7+ and try again
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js and try again
    pause
    exit /b 1
)

echo [1/2] Starting Flask Backend Server...
echo.
start "Flask Backend" cmd /k "cd /d %~dp0 && python app.py"
timeout /t 3 /nobreak >nul

echo [2/2] Starting React Frontend Server...
echo.
REM Set environment variable to fix webpack dev server issue
set DANGEROUSLY_DISABLE_HOST_CHECK=true
start "React Frontend" cmd /k "cd /d %~dp0frontend && set DANGEROUSLY_DISABLE_HOST_CHECK=true && npm start"
echo.

echo ========================================
echo   Servers Starting...
echo ========================================
echo Backend:  http://localhost:5000
echo Frontend: http://localhost:3000
echo.
echo Opening browser in 5 seconds...
echo Press Ctrl+C in each window to stop servers
echo.
timeout /t 5 /nobreak >nul
start http://localhost:3000
echo.
pause

