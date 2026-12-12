@echo off
start "Backend" cmd /k "cd /d %~dp0backend && uvicorn app.main:app --reload --port 8000"
start "Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"