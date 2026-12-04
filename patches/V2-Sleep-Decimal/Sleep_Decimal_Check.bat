@echo off
setlocal
where py >nul 2>&1
if not errorlevel 1 (
  py -3 "%~dp0Sleep_Decimal_Patch.py" --mode check %*
) else (
  python "%~dp0Sleep_Decimal_Patch.py" --mode check %*
)
pause
