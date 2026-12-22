@echo off
cd /d "%~dp0"
start "Backend" cmd /k "cd backend && python -m venv .venv && .venv\Scripts\python -m pip install -r requirements.txt && .venv\Scripts\python -m uvicorn app.main:app --port 8000"
start "Frontend" cmd /k "cd frontend && npm install && npm run dev"
echo When both windows are ready, open http://localhost:5173
pause
