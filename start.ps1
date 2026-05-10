# MCP Agent - Quick Start Script (PowerShell)
$ErrorActionPreference = "Stop"

# Change to script directory
Set-Location $PSScriptRoot

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   MCP Agent - Quick Start" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Virtual environment path
$VENV_PATH = "D:\anaconda3\envs\agent"
$PYTHON_PATH = Join-Path $VENV_PATH "python.exe"
$STREAMLIT_PATH = Join-Path $VENV_PATH "Scripts\streamlit.exe"

# Check if virtual environment exists
if (-not (Test-Path $PYTHON_PATH)) {
    Write-Host "[ERROR] Cannot find agent virtual environment at: $VENV_PATH" -ForegroundColor Red
    Write-Host "Please make sure the environment is created correctly." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "[1/2] Starting Backend API Server..." -ForegroundColor Green
Start-Process -FilePath "cmd.exe" -ArgumentList "/k `"$PYTHON_PATH`" api_server.py" -WindowStyle Normal

Start-Sleep -Seconds 5

Write-Host "[2/2] Starting Frontend UI..." -ForegroundColor Green
Start-Process -FilePath "cmd.exe" -ArgumentList "/k `"$STREAMLIT_PATH`" run streamlit_app.py" -WindowStyle Normal

Start-Sleep -Seconds 3

Write-Host ""
Write-Host "================================================" -ForegroundColor Green
Write-Host "   All Services Started!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Backend API: http://localhost:8000"
Write-Host "Frontend UI: http://localhost:8501"
Write-Host ""
Write-Host "[Tip] Close windows to stop services"
Write-Host ""

Start-Sleep -Seconds 3
Start-Process "http://localhost:8501"
