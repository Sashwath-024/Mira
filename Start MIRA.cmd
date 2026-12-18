@echo off
setlocal
pushd "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
  echo MIRA needs the project Python environment.
  pause
  popd
  exit /b 1
)
start "" ".venv\Scripts\pythonw.exe" -m mira.pilot8.desktop
popd
