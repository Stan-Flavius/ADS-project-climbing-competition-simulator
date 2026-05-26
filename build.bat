@echo off
REM build.bat - Compiles all three C++ engines
REM Requires g++ (MinGW or MSYS2) to be on your PATH.

echo ======================================================
echo   Rock Climbing Simulator - C++ Build Script
echo ======================================================

cd /d "%~dp0cpp"

echo.
echo [1/3] Compiling BST engine...
g++ -O2 -std=c++17 -o bst_engine.exe bst_engine.cpp
if %errorlevel% neq 0 (
    echo ERROR: bst_engine failed to compile.
    pause
    exit /b 1
)
echo   OK - bst_engine.exe

echo.
echo [2/3] Compiling RBT engine...
g++ -O2 -std=c++17 -o rbt_engine.exe rbt_engine.cpp
if %errorlevel% neq 0 (
    echo ERROR: rbt_engine failed to compile.
    pause
    exit /b 1
)
echo   OK - rbt_engine.exe

echo.
echo [3/3] Compiling Binomial Heap engine...
g++ -O2 -std=c++17 -o heap_engine.exe heap_engine.cpp
if %errorlevel% neq 0 (
    echo ERROR: heap_engine failed to compile.
    pause
    exit /b 1
)
echo   OK - heap_engine.exe

echo.
echo ======================================================
echo   Build complete! All engines compiled successfully.
echo   Run run.bat to launch the application.
echo ======================================================
pause
