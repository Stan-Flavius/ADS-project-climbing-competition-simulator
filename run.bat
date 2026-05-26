@echo off
REM run.bat — Launch the Rock Climbing Competition Simulator

echo ======================================================
echo   Rock Climbing Competition Simulator
echo ======================================================
echo.

REM Check that engines are built
if not exist "%~dp0cpp\bst_engine.exe" (
    echo ERROR: bst_engine.exe not found. Please run build.bat first.
    pause
    exit /b 1
)
if not exist "%~dp0cpp\rbt_engine.exe" (
    echo ERROR: rbt_engine.exe not found. Please run build.bat first.
    pause
    exit /b 1
)
if not exist "%~dp0cpp\heap_engine.exe" (
    echo ERROR: heap_engine.exe not found. Please run build.bat first.
    pause
    exit /b 1
)

REM Check Python dependencies
echo Checking Python dependencies...
python -c "import matplotlib, networkx" 2>nul
if %errorlevel% neq 0 (
    echo Installing required Python packages...
    pip install -r "%~dp0requirements.txt"
)

echo.
echo Launching application...
python "%~dp0python\app.py"
