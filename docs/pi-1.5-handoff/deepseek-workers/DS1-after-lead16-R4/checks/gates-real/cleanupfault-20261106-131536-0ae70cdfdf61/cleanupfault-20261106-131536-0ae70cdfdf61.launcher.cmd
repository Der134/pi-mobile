@echo off
echo ready> "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\cleanupfault-20261106-131536-0ae70cdfdf61\cleanupfault-20261106-131536-0ae70cdfdf61.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\cleanupfault-20261106-131536-0ae70cdfdf61\cleanupfault-20261106-131536-0ae70cdfdf61.go" goto run
set /a n+=1
if %n% GEQ 600 goto giveup
ping -n 1 -w 100 127.0.0.1 >nul
goto waitgo
:giveup
exit /b 125
:run
"D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\probes\stub-events.cmd" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/leader_settings_closeout_test.dart" "--name" "^r4\ controlled\ case$"
exit /b %errorlevel%
