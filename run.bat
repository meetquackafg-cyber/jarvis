@echo off
title JARVIS
cd /d "%~dp0"
set PYTHONUNBUFFERED=1
echo ==============================
echo   JARVIS AI Assistant
echo ==============================
echo.
pip install -q -r requirements.txt 2>nul
echo [*] Starting server...
echo     Open http://127.0.0.1:8765
python -m uvicorn backend.server:app --host 127.0.0.1 --port 8765 --reload --log-level info
pause
