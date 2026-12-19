@echo off
setlocal
pushd "%~dp0"
start "" ".venv\Scripts\pythonw.exe" -m mira.pilot10.desktop
popd
