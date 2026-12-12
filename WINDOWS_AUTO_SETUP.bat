@echo off
REM ========================================
REM AI_Agent - Windows Automatic Setup
REM ========================================

echo.
echo ========================================
echo   YouTube AI Agent - Setup
echo ========================================
echo.

REM Check Python
echo [1/7] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python topilmadi!
    echo Python o'rnating: https://python.org/downloads/
    pause
    exit /b 1
)
echo OK: Python topildi!

REM Check FFmpeg
echo.
echo [2/7] Checking FFmpeg...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo WARNING: FFmpeg topilmadi!
    echo.
    echo FFmpeg o'rnatish:
    echo 1. https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip
    echo 2. Extract: C:\ffmpeg\
    echo 3. PATH qo'shing: C:\ffmpeg\bin
    echo.
    echo Hozir davom etamiz, lekin video ishlamaydi!
    pause
) else (
    echo OK: FFmpeg topildi!
)

REM Create virtual environment
echo.
echo [3/7] Creating virtual environment...
if exist venv (
    echo Virtual environment mavjud, o'tkazib yuborildi
) else (
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Virtual environment yaratilmadi!
        pause
        exit /b 1
    )
    echo OK: Virtual environment yaratildi!
)

REM Activate and install packages
echo.
echo [4/7] Installing Python packages...
call venv\Scripts\activate.bat
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
if errorlevel 1 (
    echo ERROR: Kutubxonalar o'rnatilmadi!
    pause
    exit /b 1
)
echo OK: Barcha kutubxonalar o'rnatildi!

REM Initialize database
echo.
echo [5/7] Initializing database...
if exist db\agent.db (
    echo Database mavjud, o'tkazib yuborildi
) else (
    python scripts\init_db.py
    if errorlevel 1 (
        echo ERROR: Database yaratilmadi!
        pause
        exit /b 1
    )
    echo OK: Database yaratildi!
)

REM Check API keys
echo.
echo [6/7] Checking API keys...
if not exist .env (
    echo ERROR: .env fayli topilmadi!
    echo .env.example dan nusxa oling va API kalitlarni kiriting!
    pause
    exit /b 1
)
findstr /C:"GEMINI_API_KEY" .env >nul
if errorlevel 1 (
    echo WARNING: GEMINI_API_KEY topilmadi .env faylida!
)
echo OK: .env fayli topildi!

REM Run test
echo.
echo [7/7] Running test...
python TEST_SIMPLE.py
if errorlevel 1 (
    echo.
    echo WARNING: Test muvaffaqiyatsiz!
    echo Davom etamizmi? (Ctrl+C = Cancel)
    pause
)

echo.
echo ========================================
echo   SETUP TUGADI!
echo ========================================
echo.
echo Keyingi qadamlar:
echo.
echo 1. Ishga tushirish:
echo    python orchestrator.py
echo.
echo 2. Background ishlatish:
echo    start pythonw orchestrator.py
echo.
echo 3. Loglarni ko'rish:
echo    type logs\orchestrator.log
echo.
echo ========================================
pause
