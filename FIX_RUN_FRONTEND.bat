@echo off
echo ========================================
echo Fixing and Starting Frontend Server
echo ========================================
echo.
echo Making sure we're in the frontend directory...
cd /d %~dp0frontend
echo Current directory: %CD%
echo.
echo Checking for package.json...
if exist package.json (
    echo ✓ package.json found
) else (
    echo ✗ ERROR: package.json not found in frontend folder!
    pause
    exit /b 1
)
echo.
echo Checking for index.html...
if exist public\index.html (
    echo ✓ index.html found
) else (
    echo ✗ ERROR: index.html not found in frontend\public folder!
    pause
    exit /b 1
)
echo.
echo Starting React development server...
echo.
npm start

