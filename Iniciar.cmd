@echo off
setlocal
cd /d "%~dp0"
"%USERPROFILE%\.virtualenvs\Dash_\Scripts\python.exe" app.py
if errorlevel 1 pause
