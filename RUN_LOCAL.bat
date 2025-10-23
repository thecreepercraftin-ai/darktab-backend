@echo off
echo DarkTab Local Backend Baslatiliyor...
echo.

cd /d "%~dp0"

REM Virtual environment olustur
if not exist venv (
    echo Virtual environment olusturuluyor...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate

REM Dependencies yukle
echo Dependencies yukleniyor...
pip install -q -r requirements.txt

echo.
echo ========================================
echo   DarkTab Backend Hazir!
echo   URL: http://localhost:8000
echo ========================================
echo.
echo Test: http://localhost:8000/health
echo.

REM Backend'i baslat
python app.py

pause
