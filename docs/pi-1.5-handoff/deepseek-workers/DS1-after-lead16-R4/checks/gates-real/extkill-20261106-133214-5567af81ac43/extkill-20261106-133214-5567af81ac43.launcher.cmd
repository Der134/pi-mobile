@echo off
echo ready> "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\extkill-20261106-133214-5567af81ac43\extkill-20261106-133214-5567af81ac43.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\extkill-20261106-133214-5567af81ac43\extkill-20261106-133214-5567af81ac43.go" goto run
set /a n+=1
if %n% GEQ 120 goto giveup
ping -n 2 -w 1000 127.0.0.1 >nul
goto waitgo
:giveup
exit /b 125
:run
"F:\flutter-sdk\bin\flutter.bat" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/r2_gate_hard_timeout_test.dart" "--name" "^gate\ probe\ outlives\ hard\ timeout$"
exit /b %errorlevel%
