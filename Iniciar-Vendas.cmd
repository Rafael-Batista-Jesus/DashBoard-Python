@echo off
setlocal
cd /d "%~dp0"
"%USERPROFILE%\.virtualenvs\Dash_\Scripts\python.exe" -m streamlit run painel_vendas.py
if errorlevel 1 pause
