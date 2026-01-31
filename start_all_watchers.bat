@echo off
REM Start all AI Employee watchers for Silver Tier
REM This script launches all monitoring services in separate windows

echo ╔════════════════════════════════════════════════════════════╗
echo ║      Starting All AI Employee Watchers (Silver Tier)      ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

set CURRENT_DIR=%~dp0
set PYTHON_EXE=%CURRENT_DIR%watchers\.venv\Scripts\python.exe

REM Check if Python exists
if not exist "%PYTHON_EXE%" (
    echo ❌ Error: Python virtual environment not found!
    echo Please run: cd watchers ^&^& python -m venv .venv
    pause
    exit /b 1
)

echo 🚀 Launching all watchers...
echo.

REM Start Gmail Watcher
echo 📧 Starting Gmail Watcher...
start "Gmail Watcher" "%PYTHON_EXE%" "%CURRENT_DIR%watchers\gmail_watcher.py"
timeout /t 2 /nobreak >nul

REM Start WhatsApp Watcher
echo 💬 Starting WhatsApp Watcher...
start "WhatsApp Watcher" "%PYTHON_EXE%" "%CURRENT_DIR%watchers\whatsapp_watcher.py"
timeout /t 2 /nobreak >nul

REM Start LinkedIn Watcher
echo 📊 Starting LinkedIn Watcher...
start "LinkedIn Watcher" "%PYTHON_EXE%" "%CURRENT_DIR%watchers\linkedin_watcher.py"
timeout /t 2 /nobreak >nul

REM Start Filesystem Watcher
echo 📁 Starting Filesystem Watcher...
start "Filesystem Watcher" "%PYTHON_EXE%" "%CURRENT_DIR%watchers\filesystem_watcher.py"
timeout /t 2 /nobreak >nul

REM Start Approval Orchestrator
echo ✅ Starting Approval Orchestrator...
start "Approval Orchestrator" "%PYTHON_EXE%" "%CURRENT_DIR%watchers\approval_orchestrator.py"
timeout /t 2 /nobreak >nul

echo.
echo ✅ All watchers started successfully!
echo.
echo 📋 Running Services:
echo    - Gmail Watcher (checks every 2 minutes)
echo    - WhatsApp Watcher (checks every 30 seconds)
echo    - LinkedIn Watcher (checks every 5 minutes)
echo    - Filesystem Watcher (monitors Inbox folder)
echo    - Approval Orchestrator (checks every 60 seconds)
echo.
echo 📊 Each watcher is running in its own window.
echo.
echo ⚠️  Note: First-time setup:
echo    - WhatsApp: Scan QR code in the browser window
echo    - LinkedIn: Log in when browser opens
echo    - Sessions will be saved automatically
echo.
echo 🛑 To stop all watchers: Close all watcher windows or press Ctrl+C in each
echo.
pause
