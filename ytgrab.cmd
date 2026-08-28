@echo off
setlocal
py -3 "%~dp0ytgrab.py" %*
exit /b %ERRORLEVEL%
