@echo off
where py >nul 2>&1
if not errorlevel 1 (
 py -3 "%~dp0Sleep_Export_Check.py" %*
) else (
 python "%~dp0Sleep_Export_Check.py" %*
)
pause
