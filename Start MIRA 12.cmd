@echo off
setlocal
pushd "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
 echo MIRA needs its private Python environment.
 pause
 popd
 exit /b 1
)
start "" ".venv\Scripts\pythonw.exe" -m mira.pilot12.manual
popd
