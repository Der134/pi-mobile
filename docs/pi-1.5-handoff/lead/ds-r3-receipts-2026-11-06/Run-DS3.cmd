@echo off
rem DS3: every invocation enters project-scoped D-drive environment.
if "%~1"=="" (
  echo Usage: Run-DS3.cmd program arguments
  exit /b 2
)
call "F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd" %*
exit /b %errorlevel%
