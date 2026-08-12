@echo off
cd /d "%~dp0"

:: 优先使用系统安装的 Python，也可以用虚拟环境
set "PYTHON=pythonw.exe"
if exist "%~dp0venv\Scripts\pythonw.exe" set "PYTHON=%~dp0venv\Scripts\pythonw.exe"
if exist "%~dp0.venv\Scripts\pythonw.exe" set "PYTHON=%~dp0.venv\Scripts\pythonw.exe"

set "PYTHONPATH=%~dp0src"

start "" "%PYTHON%" "%~dp0run.py"
