@echo off
title CareBridge AI - Local Launcher
echo ============================================
echo   CareBridge AI - Starting Application
echo ============================================
if not exist ".venv\Scripts\activate.bat" (
    echo Creating Python virtual environment...
    python -m venv .venv
)
call .venv\Scripts\activate.bat
echo Installing/verifying dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo Initializing database and synthetic demo data...
python -m flask --app app init-db
python -m flask --app app seed-demo
echo Launching CareBridge AI at http://127.0.0.1:5000 ...
python app.py
pause
