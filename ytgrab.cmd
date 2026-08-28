@echo off
setlocal
if exist "%~dp0ytgrab.py" (
  set "SCRIPT=%~dp0ytgrab.py"
) else (
  echo ytgrab.py not found
  exit /b 1
)
where py >nul 2>&1 && (
  py -3 "%SCRIPT%" %*
  exit /b %ERRORLEVEL%
)
where python >nul 2>&1 && (
  python "%SCRIPT%" %*
  exit /b %ERRORLEVEL%
)
where python3 >nul 2>&1 && (
  python3 "%SCRIPT%" %*
  exit /b %ERRORLEVEL%
)
echo python 3.10+ is missing. install it and tick Add python.exe to PATH.
exit /b 1
