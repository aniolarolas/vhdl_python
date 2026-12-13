@echo off
setlocal
set "JUPYTER_NO_CONFIG=1"
cd /d "%~dp0"
set "PY=%USERPROFILE%\Anaconda\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -m notebook
if errorlevel 1 pause
