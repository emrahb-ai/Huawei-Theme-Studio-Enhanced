@echo off
setlocal
where py >nul 2>&1
if errorlevel 1 (
  python "%~dp0Sleep_Preview_Patch.py" --mode apply %*
) else (
  py -3 "%~dp0Sleep_Preview_Patch.py" --mode apply %*
)
pause
