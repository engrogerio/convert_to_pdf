@echo off
title PDF Converter — Build Tool
echo ============================================================
echo   PDF Converter — one-time build setup
echo ============================================================
echo.
REM Install Python
REM for /f "delims=" %%i in ('uv python find 3.12') do set PYDIR=%%~dpi
REM set PATH=%PYDIR%;%PATH%

REM ── Check Python ────────────────────────────────────────────
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found.
    echo         Download it from https://www.python.org/downloads/
    echo         Make sure to check "Add Python to PATH" during install.
    pause
    exit /b 1
)
echo [OK] Python found.


REM ── Install / upgrade dependencies ──────────────────────────
echo.
echo [1/3] Installing required libraries...
C:\Users\rsilva\AppData\Local\Programs\Python\Python314\python.exe -m pip install --quiet --upgrade reportlab Pillow pypdf pyinstaller
if errorlevel 1 (
    echo [ERROR] pip install failed. Check your internet connection.
    pause
    exit /b 1
)
echo [OK] Libraries installed.

REM ── Build the exe ────────────────────────────────────────────
echo.
echo [2/3] Building convert_to_pdf.exe (this may take a minute)...
pyinstaller --onefile --console --name convert_to_pdf convert_to_pdf.py
if errorlevel 1 (
    echo [ERROR] PyInstaller build failed.
    pause
    exit /b 1
)
echo [OK] Build complete.

REM ── Copy exe to current folder ───────────────────────────────
echo.
echo [3/3] Copying exe...
copy /Y "dist\convert_to_pdf.exe" "convert_to_pdf.exe" >nul
echo [OK] convert_to_pdf.exe is ready in this folder.

REM ── Clean up build artifacts ─────────────────────────────────
rmdir /s /q build >nul 2>&1
rmdir /s /q dist  >nul 2>&1
del /q convert_to_pdf.spec >nul 2>&1

echo.
echo ============================================================
echo   Done! Double-click convert_to_pdf.exe to use it.
echo   Copy it to any folder you want to convert.
echo ============================================================
echo.
pause
