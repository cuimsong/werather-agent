@echo off
title MCP Agent
cd /d "%~dp0"

set VENV=D:\anaconda3\envs\agent
set PYTHON=%VENV%\python.exe
set STREAM=%VENV%\Scripts\streamlit.exe

if not exist "%PYTHON%" (
    echo ERROR: Cannot find agent env
    pause
    exit /b 1
)

echo Starting Backend...
start "Backend" cmd /k "%PYTHON% api_server.py"

timeout /t 5

echo Starting Frontend...
start "Frontend" cmd /k "%STREAM% run streamlit_app.py"

timeout /t 3

echo All Services Started!
