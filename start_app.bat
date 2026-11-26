@echo off
title Sewa Jas Analytics - React + FastAPI Launcher
echo ========================================================
echo    SEWA JAS TANJUNGPINANG - DATA MINING APPLICATION
echo    Full-Stack Architecture: React (Vite) + FastAPI
echo ========================================================
echo.

set PATH=C:\Program Files\nodejs;%PATH%

echo [1/2] Menjalankan Backend FastAPI (Port 8000)...
start "FastAPI Backend" cmd /k "cd backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

echo [2/2] Menjalankan Frontend React Vite (Port 5173)...
start "React Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================================
echo Sistem sedang berjalan!
echo - Antarmuka Web (Frontend) : http://localhost:5173
echo - Dokumentasi API (Swagger) : http://localhost:8000/docs
echo ========================================================
pause
