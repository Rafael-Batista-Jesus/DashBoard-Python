@echo off
setlocal
cd /d "%~dp0"
"%USERPROFILE%\.virtualenvs\Dash_\Scripts\python.exe" -m streamlit run painel_salarios.py --server.port 8502
if errorlevel 1 pause
