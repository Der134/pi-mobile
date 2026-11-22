@echo off
set "DS1_CLOSEOUT_ROOT=D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3"
set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"
set "DS1_CLOSEOUT_PHASE=realinstall"
set "DS1_ISO_ROOT=D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\iso"
pwsh.exe -NoProfile -File "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\entry\Run-IsolatedHostCase-R4.ps1" -AppDir "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\repo\app" -TestFile "test/host/leader_settings_closeout_test.dart" -NamePattern "first save prepares bundled runtime then takes the common lock" -Phase realinstall -HardTimeoutSec 300 -CleanupGraceSec 15 -ResultDir "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\real-runs" -RunnerPath "F:\flutter-sdk\bin\flutter.bat"
exit /b %errorlevel%
