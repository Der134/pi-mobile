@echo off
echo ready> "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\dup-20261106-131325-cf3a3b3196f3\dup-20261106-131325-cf3a3b3196f3.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\dup-20261106-131325-cf3a3b3196f3\dup-20261106-131325-cf3a3b3196f3.go" goto run
set /a n+=1
if %n% GEQ 600 goto giveup
ping -n 1 -w 100 127.0.0.1 >nul
goto waitgo
:giveup
exit /b 125
:run
"F:\flutter-sdk\bin\flutter.bat" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/r2_gate_duplicate_name_test.dart" "--name" "^gate\ probe\ duplicate\ name$"
exit /b %errorlevel%
