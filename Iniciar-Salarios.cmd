@echo off
setlocal
cd /d "%~dp0"
"%USERPROFILE%\.virtualenvs\Dash_\Scripts\python.exe" -m streamlit run salarios/painel_salarios.py --server.port 8502 ^
  --theme.base dark --theme.primaryColor "#AC82FF" --theme.textColor "#F6F2FF" ^
  --theme.backgroundColor "#0A090F" --theme.secondaryBackgroundColor "#211B30" ^
  --theme.borderColor "#382D4C" --theme.dataframeHeaderBackgroundColor "#302149" ^
  --theme.sidebar.backgroundColor "#12101C" --theme.sidebar.secondaryBackgroundColor "#241C34"
if errorlevel 1 pause
