@echo off
title VoxBridge AI [DEV]

echo ============================================================
echo   VoxBridge AI - Development Mode
echo ============================================================
echo.

:: Start Python backend in a new window
start "VoxBridge Backend" cmd /k "venv\Scripts\python.exe main.py"

:: Wait for backend
timeout /t 3 /nobreak >nul

:: Start Vite + Electron in dev mode
cd frontend
set NODE_ENV=development
npm run dev
cd ..
