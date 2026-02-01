@echo off
chcp 65001 > nul
setlocal
pushd %~dp0

if not exist "venv\Scripts\python.exe" (
    echo [ERROR] 仮想環境 ^(venv^) が見つかりません。
    pause
    exit /b
)

:: PythonにUTF-8を強制
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

echo ------------------------------------------
echo   掃除当番選出アプリ
echo ------------------------------------------

venv\Scripts\python.exe Scripts\main.py

echo.
echo ------------------------------------------
pause
popd
