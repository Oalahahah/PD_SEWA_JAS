# Script PowerShell untuk menjalankan Backend FastAPI dan Frontend React Vite
$env:PATH = "C:\Program Files\nodejs;" + $env:PATH

Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "   SEWA JAS TANJUNGPINANG - DATA MINING WEB APP        " -ForegroundColor Cyan
Write-Host "   Full-Stack: React 18 + Vite + Tailwind + FastAPI    " -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/2] Menjalankan Backend FastAPI (Port 8000)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

Start-Sleep -Seconds 2

Write-Host "[2/2] Menjalankan Frontend React Vite (Port 5173)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "`$env:PATH = 'C:\Program Files\nodejs;' + `$env:PATH; cd frontend; npm run dev"

Write-Host ""
Write-Host "Aplikasi berhasil dijalankan:" -ForegroundColor Green
Write-Host " - Frontend React UI : http://localhost:5173" -ForegroundColor White
Write-Host " - Backend API Docs  : http://localhost:8000/docs" -ForegroundColor White
Write-Host "========================================================" -ForegroundColor Cyan
