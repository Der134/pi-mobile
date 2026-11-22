@echo off
echo ready> "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\shortparent-20261106-133303-e8463b085da1\shortparent-20261106-133303-e8463b085da1.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\shortparent-20261106-133303-e8463b085da1\shortparent-20261106-133303-e8463b085da1.go" goto run
set /a n+=1
if %n% GEQ 120 goto giveup
ping -n 2 -w 1000 127.0.0.1 >nul
goto waitgo
:giveup
exit /b 125
:run
"D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\probes\r4-stub-short-parent-job.cmd" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/leader_settings_closeout_test.dart" "--name" "^r4\ controlled\ case$"
exit /b %errorlevel%
