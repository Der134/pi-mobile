@echo off
rem Pi Android process-scoped temporary environment. No global settings.
if not exist "D:\PiAndroidTemp\temp\" mkdir "D:\PiAndroidTemp\temp"
if errorlevel 1 exit /b 1
if not exist "D:\PiAndroidTemp\workspaces\" mkdir "D:\PiAndroidTemp\workspaces"
if errorlevel 1 exit /b 1
set "PI_ANDROID_TEMP_ROOT=D:\PiAndroidTemp"
set "PI_ANDROID_WORKSPACE_ROOT=D:\PiAndroidTemp\workspaces"
set "TEMP=D:\PiAndroidTemp\temp"
set "TMP=D:\PiAndroidTemp\temp"
set "TMPDIR=D:\PiAndroidTemp\temp"
if "%~1"=="" exit /b 0
%*
exit /b %errorlevel%
