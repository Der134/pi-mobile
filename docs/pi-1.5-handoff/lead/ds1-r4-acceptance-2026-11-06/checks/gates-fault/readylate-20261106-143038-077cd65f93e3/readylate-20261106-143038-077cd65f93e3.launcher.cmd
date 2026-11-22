@echo off
ping -n 22 127.0.0.1 >nul
echo ready> "D:\PiAndroidTemp\workspaces\lead-ds1r4-d38230d371\checks\gates-fault\readylate-20261106-143038-077cd65f93e3\readylate-20261106-143038-077cd65f93e3.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\lead-ds1r4-d38230d371\checks\gates-fault\readylate-20261106-143038-077cd65f93e3\readylate-20261106-143038-077cd65f93e3.go" goto run
set /a n+=1
if %n% GEQ 120 goto giveup
ping -n 2 -w 1000 127.0.0.1 >nul
goto waitgo
:giveup
exit /b 125
:run
"D:\PiAndroidTemp\workspaces\lead-ds1r4-d38230d371\probes\stub-events.cmd" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/leader_settings_closeout_test.dart" "--name" "^r4\ controlled\ case$"
exit /b %errorlevel%
