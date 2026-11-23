@echo off
setlocal
REM Launcher for Windows: installs uv if needed, then starts the Streamlit app.

REM Always run from the folder this script lives in
cd /d "%~dp0"

REM uv's default install location
set "PATH=%USERPROFILE%\.local\bin;%PATH%"

where uv >nul 2>nul
if %errorlevel%==0 goto have_uv

echo uv not found. Installing uv...
powershell -NoProfile -ExecutionPolicy ByPass -Command "irm https://astral.sh/uv/install.ps1 | iex"
if errorlevel 1 (
    echo Failed to install uv. Check your internet connection and try again.
    pause
    exit /b 1
)

where uv >nul 2>nul
if errorlevel 1 (
    echo uv was installed but could not be found on PATH.
    pause
    exit /b 1
)

:have_uv
REM Skip Streamlit's first-run email prompt
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
    if not exist "%USERPROFILE%\.streamlit" mkdir "%USERPROFILE%\.streamlit"
    > "%USERPROFILE%\.streamlit\credentials.toml" (
        echo [general]
        echo email = ""
    )
)

echo Starting the app (first run may take a minute while dependencies download)...
uv run --frozen streamlit run app.py

REM Keep the window open if something went wrong
if errorlevel 1 pause
endlocal
