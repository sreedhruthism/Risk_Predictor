@echo off
REM Move to the directory where the batch file is located
SET SCRIPT_DIR=%~dp0
CD /D "%SCRIPT_DIR%"

REM Create a virtual environment if it doesn't exist
IF NOT EXIST ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate the virtual environment
call ".venv\Scripts\activate.bat"

REM Install dependencies
echo Installing/updating dependencies...
python -m pip install --upgrade pip
python -m pip install fastapi uvicorn streamlit

REM Run the Python launcher
python run_app.py

pause
