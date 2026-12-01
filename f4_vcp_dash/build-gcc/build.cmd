@echo off
rem ===========================================================================
rem  build.cmd - one click entry point for the F4_LCD arm-none-eabi-gcc build
rem
rem  Double-click, or run from any shell:
rem      build.cmd              :: build
rem      build.cmd -Clean       :: clean rebuild
rem      build.cmd -Jobs 8      :: parallel compile with 8 jobs
rem
rem  This wrapper only exists because the machine's PowerShell execution policy
rem  is "Restricted" (unsigned .ps1 files are blocked). It launches build.ps1
rem  with -ExecutionPolicy Bypass, scoped to this process only.
rem ===========================================================================
setlocal

set "PS=powershell.exe"
where pwsh.exe >nul 2>nul && set "PS=pwsh.exe"

"%PS%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0build.ps1" %*
set "RC=%ERRORLEVEL%"

rem Keep the console window open when the script was double-clicked (no args).
if "%~1"=="" (
    echo.
    echo ==== build.cmd finished with exit code %RC% ====
    pause
)

exit /b %RC%
