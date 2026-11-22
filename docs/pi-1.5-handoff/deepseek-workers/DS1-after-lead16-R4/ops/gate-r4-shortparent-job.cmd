@echo off
set "DS1_CLOSEOUT_ROOT=D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3"
set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"
set "DS1_CLOSEOUT_PHASE=shortparent"
set "DS1_ISO_ROOT=D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\iso"
set "STUB_EXIT=0"
set "STUB_CASE=r4 controlled case"
pwsh.exe -NoProfile -File "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\entry\Run-IsolatedHostCase-R4.ps1" -AppDir "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\repo\app" -TestFile "test/host/leader_settings_closeout_test.dart" -NamePattern "r4 controlled case" -Phase shortparent -HardTimeoutSec 4 -CleanupGraceSec 10 -ResultDir "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real" -RunnerPath "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\probes\r4-stub-short-parent-job.cmd"
exit /b %errorlevel%
