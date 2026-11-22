@echo off
echo ready> "D:\PiAndroidTemp\workspaces\lead-ds1r4-d38230d371\checks\gates-real\queryfault-20261106-143548-81970d5b1f79\queryfault-20261106-143548-81970d5b1f79.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\lead-ds1r4-d38230d371\checks\gates-real\queryfault-20261106-143548-81970d5b1f79\queryfault-20261106-143548-81970d5b1f79.go" goto run
set /a n+=1
if %n% GEQ 120 goto giveup
ping -n 2 -w 1000 127.0.0.1 >nul
goto waitgo
:giveup
exit /b 125
:run
"D:\PiAndroidTemp\workspaces\lead-ds1r4-d38230d371\probes\stub-events.cmd" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/leader_settings_closeout_test.dart" "--name" "^r4\ controlled\ case$"
exit /b %errorlevel%
