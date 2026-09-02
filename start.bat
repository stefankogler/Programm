@echo off
REM Startet den Immobilien-Kalkulator lokal (Windows).
cd /d "%~dp0"

if not exist ".venv" (
  python -m venv .venv
)

call .venv\Scripts\activate.bat
pip install -q -r requirements.txt
python app.py
