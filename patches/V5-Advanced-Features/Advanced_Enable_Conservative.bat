@echo off
setlocal
if "%~1"=="" (
 echo Drag Theme Studio installation folder onto this BAT.
 pause
 exit /b 1
)
where py >nul 2>&1
if not errorlevel 1 (
 py -3 "%~dp0Advanced_Features_Patch.py" --mode apply --conservative "%~1"
) else (
 python "%~dp0Advanced_Features_Patch.py" --mode apply --conservative "%~1"
)
set "RC=%errorlevel%"
pause
exit /b %RC%
