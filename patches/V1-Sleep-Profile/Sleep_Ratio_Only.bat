@echo off
setlocal
where py >nul 2>&1
if not errorlevel 1 (
  py -3 "%~dp0Sleep_Profile_Patch.py" --mode ratio %*
) else (
  python "%~dp0Sleep_Profile_Patch.py" --mode ratio %*
)
pause
