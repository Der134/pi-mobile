@echo off
echo ready> "D:\PiAndroidTemp\workspaces\lead-ds1r4-d38230d371\checks\kill-on-close\run\close-20261106-143523-235a44bf1780\close-20261106-143523-235a44bf1780.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\lead-ds1r4-d38230d371\checks\kill-on-close\run\close-20261106-143523-235a44bf1780\close-20261106-143523-235a44bf1780.go" goto run
set /a n+=1
if %n% GEQ 120 goto giveup
ping -n 2 -w 1000 127.0.0.1 >nul
goto waitgo
:giveup
exit /b 125
:run
"D:\PiAndroidTemp\workspaces\lead-ds1r4-d38230d371\probes\r4-probe-kill-on-close.cmd" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/leader_settings_closeout_test.dart" "--name" "^r4\ controlled\ case$"
exit /b %errorlevel%
