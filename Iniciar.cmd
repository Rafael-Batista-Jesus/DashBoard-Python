@echo off
setlocal
cd /d "%~dp0"
"%USERPROFILE%\.virtualenvs\Dash_\Scripts\python.exe" vendas_dash/app.py
if errorlevel 1 pause
