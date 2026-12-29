@echo off
set PYTHONUTF8=1
if exist "%~dp0.venv\Scripts\python.exe" (
  "%~dp0.venv\Scripts\python.exe" "%~dp0tools\studio\studio.py" %*
) else (
  python "%~dp0tools\studio\studio.py" %*
)
