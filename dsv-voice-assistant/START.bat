@echo off
chcp 65001 >nul
title DSV AI Voice Assistant
cd /d "%~dp0"

echo ==========================================
echo   DSV AI Voice Assistant V1 - Starting...
echo ==========================================

where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo [!] Python install aagavillai.
  echo     https://www.python.org/downloads/ - install seyyum podhu
  echo     "Add Python to PATH" tick seyyavum. Pin START.bat-ai meendum open seyyavum.
  start https://www.python.org/downloads/
  pause
  exit /b
)

if not exist "backend\.env" (
  copy "backend\.env.example" "backend\.env" >nul
)

findstr /C:"OPENAI_API_KEY=sk-..." "backend\.env" >nul
if not errorlevel 1 (
  echo.
  echo [!] OpenAI API key innum serkkappadavillai.
  echo     Notepad thirakkum: OPENAI_API_KEY= pinnaal ungal key-ai paste seydhu Save seyyavum.
  echo     Pin indha window-il edhaavadhu key azhuththavum.
  notepad "backend\.env"
  pause
)

if not exist "backend\.venv" (
  echo.
  echo Mudhal murai setup - 1-2 nimidam aagum...
  python -m venv backend\.venv
)
call backend\.venv\Scripts\activate.bat
python -m pip install -q --disable-pip-version-check -r backend\requirements.txt
if errorlevel 1 (
  echo [!] Package install thOlvi. Internet connection-ai sariparkkavum.
  pause
  exit /b
)

echo.
echo App ready: http://localhost:8000
echo Browser thanaagave thirakkum. Niruththa indha window-ai moodavum.
start "" http://localhost:8000
cd backend
python -m uvicorn main:app --port 8000
pause
