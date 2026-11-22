# DS2-R2 交付目录说明

本目录是 DS2-R2 增量，不是封存基线，也不含任何真机 PASS。先读 REPORT.md。
- REPORT.md：结论/输入复核/5 红见证转绿/实现/产品组合/测试证据/未关闭项。
- checks/：输入、补丁、红见证、脚本测试日志、Dart 证据、公开入口、仓库状态。
- patches/：device-scripts / tests-scripts / dart-test 三份 R2-vs-R1 增量（产品无补丁）。
- ds6/：设备脚本后像；tests/：无设备测试后像 + 公开入口；test-post-image/：新增 Dart 测试。
- 设备执行入口：ds6/APP-WORKFLOW.md（必须 leader 审核后由 DS6 执行）。
- 复核命令（无设备）：
  1) 在 C3 干净解压上套 R1 product+tests patch 与 lead small-fix；2) git -c core.autocrlf=false apply --check 本目录 patches；
  3) cd tests && python -X utf8 run-ds2r2-cases.py（期望 exit 0, 21/21 + 9/9）。
