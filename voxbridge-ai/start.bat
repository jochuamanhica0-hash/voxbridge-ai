@echo off
title VoxBridge AI

echo ============================================================
echo   VoxBridge AI - Starting...
echo ============================================================
echo.

:: Check Python venv
if not exist "venv\Scripts\python.exe" (
    echo [ERROR] Python venv not found.
    echo Run: py -3 -m venv venv ^&^& venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

:: Check Node modules
if not exist "frontend\node_modules" (
    echo [ERROR] Node modules not found.
    echo Run: cd frontend ^&^& npm install
    pause
    exit /b 1
)

echo [1/2] Starting Python backend...
start /B "VoxBridge Backend" venv\Scripts\python.exe main.py

:: Wait for backend to start
timeout /t 3 /nobreak >nul

echo [2/2] Starting Electron frontend...
cd frontend
npm run electron

:: When Electron exits, kill background python process
taskkill /f /im python.exe >nul 2>&1
cd ..
