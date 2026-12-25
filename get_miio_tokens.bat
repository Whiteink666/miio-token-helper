@echo off
chcp 65001 >nul
set "PY=python"
if defined MIIO_PYTHON set "PY=%MIIO_PYTHON%"
"%PY%" "%~dp0get_miio_tokens.py" %*
echo.
pause
