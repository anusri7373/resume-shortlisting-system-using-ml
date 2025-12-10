@echo off
echo ========================================
echo Resume Shortlisting - First Time Setup
echo ========================================
echo.

echo Step 1: Installing Python dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)
echo.

echo Step 2: Downloading SpaCy language model...
python -m spacy download en_core_web_sm
if errorlevel 1 (
    echo ERROR: Failed to download SpaCy model
    pause
    exit /b 1
)
echo.

echo Step 3: Installing Node.js dependencies...
cd frontend
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install Node.js dependencies
    pause
    exit /b 1
)
cd ..
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo You can now run the application using:
echo 1. Double-click START_SERVER.bat
echo OR
echo 2. Follow the manual steps in README_RUN_INSTRUCTIONS.md
echo.
pause

