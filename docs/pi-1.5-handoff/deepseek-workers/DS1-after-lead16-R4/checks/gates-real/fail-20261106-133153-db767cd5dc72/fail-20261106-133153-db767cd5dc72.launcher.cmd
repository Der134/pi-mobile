@echo off
echo ready> "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\fail-20261106-133153-db767cd5dc72\fail-20261106-133153-db767cd5dc72.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\fail-20261106-133153-db767cd5dc72\fail-20261106-133153-db767cd5dc72.go" goto run
set /a n+=1
if %n% GEQ 120 goto giveup
ping -n 2 -w 1000 127.0.0.1 >nul
goto waitgo
:giveup
exit /b 125
:run
"F:\flutter-sdk\bin\flutter.bat" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/r2_gate_fail_test.dart" "--name" "^gate\ probe\ failing\ case$"
exit /b %errorlevel%
