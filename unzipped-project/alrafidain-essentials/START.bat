@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist venv\.installed (call INSTALL.bat || (pause & exit /b 1))
echo Open http://127.0.0.1:8000 - keep this window open.
venv\Scripts\python.exe -u -m snowfx serve --data .\snowfx-data --port 8000
pause
