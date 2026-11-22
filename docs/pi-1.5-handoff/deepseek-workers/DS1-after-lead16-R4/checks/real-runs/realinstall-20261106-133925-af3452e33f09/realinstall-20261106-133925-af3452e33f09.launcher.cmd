@echo off
echo ready> "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\real-runs\realinstall-20261106-133925-af3452e33f09\realinstall-20261106-133925-af3452e33f09.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\real-runs\realinstall-20261106-133925-af3452e33f09\realinstall-20261106-133925-af3452e33f09.go" goto run
set /a n+=1
if %n% GEQ 120 goto giveup
ping -n 2 -w 1000 127.0.0.1 >nul
goto waitgo
:giveup
exit /b 125
:run
"F:\flutter-sdk\bin\flutter.bat" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/leader_settings_closeout_test.dart" "--name" "^first\ save\ prepares\ bundled\ runtime\ then\ takes\ the\ common\ lock$"
exit /b %errorlevel%
