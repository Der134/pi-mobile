@echo off
echo ready> "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\victim-20261106-130526-74cb8c9d3f2d\victim-20261106-130526-74cb8c9d3f2d.ready"
set /a n=0
:waitgo
if exist "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real\victim-20261106-130526-74cb8c9d3f2d\victim-20261106-130526-74cb8c9d3f2d.go" goto run
set /a n+=1
if %n% GEQ 600 goto giveup
ping -n 1 -w 100 127.0.0.1 >nul
goto waitgo
:giveup
exit /b 125
:run
"F:\flutter-sdk\bin\flutter.bat" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/leader_settings_closeout_test.dart" "--name" "^first\ save\ fails\ closed\ if\ bundled\ runtime\ cannot\ be\ prepared$"
exit /b %errorlevel%
