@echo off
cd /d "%~dp0"
py -3.12 -m venv .venv
if errorlevel 1 goto fail
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
if errorlevel 1 goto fail
python manage.py migrate
if errorlevel 1 goto fail
echo Setup completed. Run start_windows.bat to launch HireSmart AI.
pause
exit /b 0
:fail
echo Setup failed. Install Python 3.12 and check your internet connection, then retry.
pause
exit /b 1
