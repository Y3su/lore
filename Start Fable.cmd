@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" -c "import urllib.request as u; assert b'Fable' in u.urlopen('http://127.0.0.1:8764/',timeout=2).read()" >nul 2>&1
if not errorlevel 1 (
  start "" "http://127.0.0.1:8764/"
  exit /b
)
echo Fable runs on this PC. Keep this window open during your session.
".venv\Scripts\python.exe" studio.py --open
if errorlevel 1 pause
