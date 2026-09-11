@echo off
title Job Portal - Resume Screening AI Service (Port 8000)
cd /d "%~dp0"
echo ========================================================
echo   Job Portal - Resume Screening AI Service
echo   Running on: http://127.0.0.1:8000
echo ========================================================
if exist "venv\Scripts\python.exe" (
    venv\Scripts\python.exe app.py
) else (
    python app.py
)
pause
