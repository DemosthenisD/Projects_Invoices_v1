@echo off
title InvoiceApp — v1.6 FALLBACK (port 8505)
cd /d "%~dp0"

:: Runs the tagged v1.6 code from a separate checkout (..\InvoiceApp_v1.6),
:: against the SAME data, exports and password as the main app.
:: Created automatically on first use. Run "launch_app_v1.6.bat setup" to only set it up.
set "MAIN=%~dp0"
if "%MAIN:~-1%"=="\" set "MAIN=%MAIN:~0,-1%"
set "FB=%MAIN%\..\InvoiceApp_v1.6"

if not exist "%FB%\frontend\App.py" (
    echo  Creating the v1.6 checkout...
    git worktree add "%FB%" v1.6
    if errorlevel 1 (
        echo  Could not create the checkout. Does the tag v1.6 exist? ^(git tag^)
        pause
        exit /b 1
    )
)

if not exist "%FB%\.linked" (
    echo  Linking data, exports and secrets to the main app...
    if not exist "%MAIN%\exports" mkdir "%MAIN%\exports"
    rmdir /s /q "%FB%\data" 2>nul
    rmdir /s /q "%FB%\exports" 2>nul
    mklink /J "%FB%\data" "%MAIN%\data" >nul
    mklink /J "%FB%\exports" "%MAIN%\exports" >nul
    del "%FB%\.streamlit\secrets.toml" 2>nul
    mklink /H "%FB%\.streamlit\secrets.toml" "%MAIN%\.streamlit\secrets.toml" >nul
    echo linked> "%FB%\.linked"
)

if /i "%~1"=="setup" (
    echo  Setup complete.
    exit /b 0
)

cd /d "%FB%"

echo.
echo  =========================================
echo   InvoiceApp — v1.6 FALLBACK ^(older code^)
echo   Uses the same database as the main app.
echo   URL    : http://localhost:8505
echo   Close this window to stop the app.
echo  =========================================
echo.

:: Open browser after 4 seconds (gives Streamlit time to start)
start "" cmd /c "timeout /t 4 /nobreak >nul && start http://localhost:8505"

streamlit run frontend/App.py --server.port 8505 --server.headless true

pause
