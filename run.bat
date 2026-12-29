@echo off
title FoodSense - Run Only
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Virtual environment missing. Run setup_and_demo.bat first.
  pause
  exit /b 1
)
echo Starting FoodSense at http://127.0.0.1:8000
".venv\Scripts\python.exe" Main.py
