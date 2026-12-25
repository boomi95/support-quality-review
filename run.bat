@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
py build_review.py
if errorlevel 1 (
  echo.
  echo Something went wrong. Check that Python is installed from python.org
  pause
  exit /b
)
start "" quality-review.html
pause
