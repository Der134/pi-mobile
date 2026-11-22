@echo off
call "F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd" python -X utf8 -B "%~dp0review.py"
exit /b %errorlevel%
