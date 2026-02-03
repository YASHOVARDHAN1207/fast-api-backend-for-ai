@echo off
setlocal enabledelayedexpansion

REM Color setup for Windows 10+
for /F %%a in ('copy /Z "%~f0" nul') do set "BS=%%a"

title AI Voice-Bot Monitor - Setup Script
cls

echo ============================================
echo AI Voice-Bot Monitor - Setup Script
echo ============================================
echo.

REM Check Node.js
echo Checking Node.js...
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Node.js not found. Please install from https://nodejs.org
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('node -v') do set NODE_VERSION=%%i
echo [OK] Node.js %NODE_VERSION%
echo.

REM Check Python
echo Checking Python...
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python not found. Please install from https://python.org
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo [OK] %PYTHON_VERSION%
echo.

REM Setup Backend
echo Setting up backend...
cd public\fastapi_backend

REM Check if venv exists
if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

REM Activate venv
call venv\Scripts\activate.bat

REM Install requirements
echo Installing Python packages...
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt >nul 2>&1

REM Setup .env
if not exist ".env" (
    echo Creating .env file...
    copy .env.example .env
    echo.
    echo [IMPORTANT] Please edit .env with your database credentials
    echo Opening .env file...
    timeout /t 2 >nul
    notepad .env
)

echo [OK] Backend setup complete
echo.

REM Go back to root
cd ..\..

REM Setup Frontend
echo Setting up frontend...
echo Installing Node.js packages...
call npm install >nul 2>&1

echo [OK] Frontend setup complete
echo.

REM Summary
cls
echo ============================================
echo Setup Complete!
echo ============================================
echo.
echo To start the application, open 3 Command Prompts:
echo.
echo [Terminal 1] Backend:
echo   cd public\fastapi_backend
echo   venv\Scripts\activate.bat
echo   uvicorn main:app --reload
echo.
echo [Terminal 2] Frontend:
echo   npm run dev
echo.
echo [Terminal 3] Database (if using local PostgreSQL):
echo   postgres -D "C:\Program Files\PostgreSQL\data"
echo.
echo Then open http://localhost:3000
echo.
echo ============================================
echo Before starting, make sure to:
echo 1. Edit .env with your DATABASE_URL
echo 2. Ensure PostgreSQL is running
echo 3. Test connection: python public\fastapi_backend\test_db_connection.py
echo ============================================
echo.
pause
