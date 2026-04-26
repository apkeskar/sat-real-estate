@echo off
echo ============================================================
echo  Satellite Real Estate Intelligence - First-time Setup
echo ============================================================
echo.

:: Backend setup
echo [1/3] Setting up Python backend...
cd /d %~dp0backend
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
echo Backend setup complete.
echo.

:: Frontend setup
echo [2/3] Setting up React frontend...
cd /d %~dp0frontend
npm install
echo Frontend setup complete.
echo.

:: Build frontend
echo [3/3] Building frontend...
npm run build
echo Build complete.
echo.

echo ============================================================
echo  Setup complete! Run start.bat to launch the app.
echo  App URL: http://localhost:5173
echo  API docs: http://127.0.0.1:8000/docs
echo ============================================================
pause
