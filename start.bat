@echo off
echo Starting Satellite Real Estate Intelligence Platform...
echo.

:: Start backend
echo [1/2] Starting FastAPI backend on http://127.0.0.1:8000
start "Backend" cmd /k "cd /d %~dp0backend && .venv\Scripts\python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload"

:: Wait a moment then start frontend
timeout /t 3 /nobreak >nul
echo [2/2] Starting React frontend on http://localhost:5173
start "Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo Both servers starting. Open http://localhost:5173 in your browser.
echo (Backend API docs: http://127.0.0.1:8000/docs)
pause
