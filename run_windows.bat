@echo off
title Face Recognition Attendance System - One-Click Launcher
echo ============================================================
echo   Face Recognition Attendance System - Auto Setup ^& Runner
echo ============================================================
echo.

cd /d "%~dp0"

REM 1. Check if Python 3 is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [INFO] Python 3 is not installed on your system.
    where winget >nul 2>nul
    if %errorlevel% equ 0 (
        echo [INFO] Installing Python 3 automatically using winget...
        winget install -e --id Python.Python.3.11 --accept-package-agreements --accept-source-agreements
        echo.
        echo [DONE] Python 3 installed! Please close this window and double-click run_windows.bat again.
        pause
        exit /b
    ) else (
        echo [INFO] Opening Python official download page in your browser...
        echo Please install Python 3 and make sure to check "Add Python to PATH".
        start "" "https://www.python.org/downloads/"
        pause
        exit /b
    )
)

echo [OK] Python detected.

REM 2. Create virtual environment if it does not exist
if not exist "venv\Scripts\python.exe" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

REM 3. Install required packages
echo [INFO] Installing / verifying required Python libraries...
venv\Scripts\python.exe -m pip install --upgrade pip --quiet
venv\Scripts\python.exe -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies. Please check your internet connection.
    pause
    exit /b 1
)

echo.
echo [OK] Setup complete! Launching application at http://127.0.0.1:5000 ...
echo (Keep this window open while using the application. Press Ctrl+C to stop.)
echo.

REM 4. Open browser after 3 seconds and start Flask server
start "" /b cmd /c "timeout /t 3 /nobreak >nul && start http://127.0.0.1:5000"
venv\Scripts\python.exe app.py

pause
