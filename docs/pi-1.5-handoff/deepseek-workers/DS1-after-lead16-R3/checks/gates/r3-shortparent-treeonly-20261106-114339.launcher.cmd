@echo off
echo ready> "D:\PiAndroidTemp\workspaces\DS1-after-lead16-R3-20261106-113548\checks\gates\r3-shortparent-treeonly-20261106-114339.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\DS1-after-lead16-R3-20261106-113548\checks\gates\r3-shortparent-treeonly-20261106-114339.go" goto run
set /a n+=1
if %n% GEQ 600 goto run
ping -n 1 -w 100 127.0.0.1 >nul
goto waitgo
:run
"D:\PiAndroidTemp\workspaces\DS1-after-lead16-R3-20261106-113548\probes\stub-short-parent-treeonly.cmd" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/leader_settings_closeout_test.dart" "--name" "^r3\ controlled\ case$"
exit /b %errorlevel%
