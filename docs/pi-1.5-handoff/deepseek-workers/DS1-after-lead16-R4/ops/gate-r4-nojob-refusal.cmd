@echo off
set "DS1_CLOSEOUT_ROOT=D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3"
set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"
set "DS1_CLOSEOUT_PHASE=nojob"
set "DS1_ISO_ROOT=D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\iso"
set "STUB_CASE=r4 controlled case"
set "STUB_EXIT=0"
set "DS1_R3_ALLOW_TREE_ONLY=1"
set "DS1_R2_DISABLE_JOB=1"
pwsh.exe -NoProfile -File "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\entry\Run-IsolatedHostCase-R4.ps1" -AppDir "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\repo\app" -TestFile "test/host/leader_settings_closeout_test.dart" -NamePattern "r4 controlled case" -Phase nojob -HardTimeoutSec 4 -CleanupGraceSec 10 -ResultDir "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\checks\gates-real" -RunnerPath "D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\probes\r4-stub-short-parent-treeonly.cmd"
exit /b %errorlevel%
