@echo off
title Screenshot to Ollama

echo.
echo ========================================
echo   Screenshot from Clipboard to Ollama
echo ========================================
echo.

REM Try to find Python
set PYTHON_CMD=
where py >nul 2>&1 && set PYTHON_CMD=py
where python >nul 2>&1 && set PYTHON_CMD=python

if "%PYTHON_CMD%"=="" (
    if exist "C:\Python39\python.exe" set PYTHON_CMD=C:\Python39\python.exe
    if exist "C:\Python310\python.exe" set PYTHON_CMD=C:\Python310\python.exe
    if exist "C:\Python311\python.exe" set PYTHON_CMD=C:\Python311\python.exe
    if exist "C:\Python312\python.exe" set PYTHON_CMD=C:\Python312\python.exe
    if exist "%LOCALAPPDATA%\Programs\Python\Python39\python.exe" set PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python39\python.exe
    if exist "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" set PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python310\python.exe
    if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python311\python.exe
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python312\python.exe
)

if "%PYTHON_CMD%"=="" (
    echo ERROR: Python not found!
    echo Install Python from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python found: %PYTHON_CMD%

REM Check Pillow
%PYTHON_CMD% -c "import PIL" >nul 2>&1
if errorlevel 1 (
    echo [!] Installing Pillow...
    %PYTHON_CMD% -m pip install Pillow
) else (
    echo [OK] Pillow installed
)

REM Check Ollama
ollama --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Ollama not found! Install from: https://ollama.ai
    pause
    exit /b 1
)
echo [OK] Ollama found

REM Check model
echo Checking llava model...
ollama list >nul 2>&1
if errorlevel 1 (
    echo [!] Downloading llava model...
    call ollama pull llava
) else (
    echo [OK] Model llava ready
)

echo.
echo ========================================
echo Starting...
echo ========================================
echo.

REM Get script directory (remove trailing backslash)
set SCRIPT_DIR=%~dp0
set SCRIPT_DIR=%SCRIPT_DIR:~0,-1%

REM Create results folder
if not exist "%SCRIPT_DIR%\results" mkdir "%SCRIPT_DIR%\results"

REM Result file with timestamp - use simple name
set RESULT_NAME=result_%date:~-4,4%%date:~-7,2%%date:~-10,2%_%time:~0,2%%time:~3,2%.txt
set RESULT_NAME=%RESULT_NAME: =0%
set RESULT_NAME=%RESULT_NAME::=%

set RESULT_FILE=%SCRIPT_DIR%\results\%RESULT_NAME%

echo [OK] Result will be saved to: %RESULT_FILE%
echo.

REM Check if input is a file (Drag-and-Drop support)
set PARAMS=%*
if exist "%~1" (
    echo [INFO] File detected: %~1
    set PARAMS=--file %*
)

REM Run script and save output (with UTF8 encoding)
powershell -Command "$result='.\results\%RESULT_NAME%'; & '%PYTHON_CMD%' 'clipboard_ollama.py' %PARAMS% | Out-File -FilePath $result -Encoding UTF8"

echo.
echo ========================================
echo Result saved to: %RESULT_FILE%
echo ========================================
if exist "%RESULT_FILE%" (
    echo Content of the result:
    echo ----------------------------------------
    type "%RESULT_FILE%"
    echo ----------------------------------------
)
pause
