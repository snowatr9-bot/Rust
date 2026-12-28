@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
if exist venv\.installed goto menu
set "PY="
for %%C in ("py -3.13" "py -3" "python") do if not defined PY (%%~C -c "import sys; sys.exit(0 if sys.version_info>=(3,12) else 1)" >nul 2>nul && set "PY=%%~C")
if not defined PY (echo Install Python 3.13 64-bit from python.org, tick Add to PATH, then run GO again. & pause & exit /b 1)
if exist venv rmdir /s /q venv
%PY% -m venv venv || goto failed
if not exist wheels goto online
venv\Scripts\python.exe -m pip install --no-index --find-links wheels -r requirements.txt && goto done
:online
venv\Scripts\python.exe -m pip install -r requirements.txt || goto failed
echo Saving packages for offline reinstall...
venv\Scripts\python.exe -m pip download -r requirements.txt -d wheels_tmp && (if exist wheels rmdir /s /q wheels) && ren wheels_tmp wheels
:done
echo ok> venv\.installed
:menu
echo.
echo  1 = Run    2 = Backup    3 = Restore last backup    4 = Health check
choice /c 1234 /t 8 /d 1 /n /m "Choose (1 starts automatically): "
if errorlevel 4 (venv\Scripts\python.exe -m snowfx doctor & pause & goto menu)
if errorlevel 3 (venv\Scripts\python.exe tools\backup.py restore & pause & goto menu)
if errorlevel 2 (venv\Scripts\python.exe tools\backup.py backup & pause & goto menu)
echo Keep this window open. Close it to stop the program.
start "" /b powershell -NoProfile -Command "for($i=0;$i -lt 90;$i++){try{Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/api/health | Out-Null; Start-Process http://127.0.0.1:8000; break}catch{Start-Sleep 2}}"
venv\Scripts\python.exe -u -m snowfx serve --data .\snowfx-data --port 8000
echo The server stopped. Send a photo of the lines above.
pause
exit /b
:failed
echo Install failed. Send a photo of the ERROR lines above.
pause
exit /b 1
