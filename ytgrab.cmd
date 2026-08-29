@echo off
setlocal
where py >nul 2>&1 && (
  py -3 -m ytgrab %*
  exit /b %ERRORLEVEL%
)
where python >nul 2>&1 && (
  python -m ytgrab %*
  exit /b %ERRORLEVEL%
)
where python3 >nul 2>&1 && (
  python3 -m ytgrab %*
  exit /b %ERRORLEVEL%
)
echo python 3.10+ is missing. install it and tick Add python.exe to PATH.
exit /b 1