@echo off
set "DS1_CLOSEOUT_ROOT=D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3"
set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"
set "DS1_CLOSEOUT_PHASE=exitcase"
set "DS1_ISO_ROOT=D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\iso"
pwsh.exe -NoProfile -File "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\entry\Run-IsolatedHostCase-R4.ps1" -AppDir "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\repo\app" -TestFile "test/host/r2_gate_missing_done_test.dart" -NamePattern "gate probe missing terminal state" -Phase exitcase -HardTimeoutSec 60 -CleanupGraceSec 10 -ResultDir "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real" -RunnerPath "F:\flutter-sdk\bin\flutter.bat"
exit /b %errorlevel%
