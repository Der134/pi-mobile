@echo off
set "DS1_CLOSEOUT_ROOT=D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3"
set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"
set "DS1_CLOSEOUT_PHASE=termalive"
set "DS1_ISO_ROOT=D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\iso"
set "STUB_EXIT=0"
set "DS1_R4_FAULT=terminate_alive"
set "STUB_CASE=r4 controlled case"
set "STUB_SLEEP=20"
pwsh.exe -NoProfile -File "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\entry\Run-IsolatedHostCase-R4.ps1" -AppDir "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\repo\app" -TestFile "test/host/leader_settings_closeout_test.dart" -NamePattern "r4 controlled case" -Phase termalive -HardTimeoutSec 3 -CleanupGraceSec 3 -ResultDir "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-fault" -RunnerPath "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\probes\stub-events.cmd"
exit /b %errorlevel%
