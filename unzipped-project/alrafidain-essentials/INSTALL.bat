@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
set "PY="
for %%C in ("py -3.13" "py -3" "python") do if not defined PY (%%~C -c "import sys; sys.exit(0 if sys.version_info>=(3,12) else 1)" >nul 2>nul && set "PY=%%~C")
if not defined PY (echo [FAIL] Install Python 3.13 64-bit from python.org, then run INSTALL again. & exit /b 1)
if not exist venv\Scripts\python.exe (%PY% -m venv venv || exit /b 1)
if exist wheels (venv\Scripts\python.exe -m pip install --no-index --find-links wheels -r requirements.txt || exit /b 1) else (venv\Scripts\python.exe -m pip install -r requirements.txt || exit /b 1)
echo ok> venv\.installed
venv\Scripts\python.exe -m snowfx doctor || exit /b 1
echo Installed. Start with START.bat
