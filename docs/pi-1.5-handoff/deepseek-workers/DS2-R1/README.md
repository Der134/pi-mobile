# DS2-R1 交付目录说明（返工轮）

**结论口径**：本目录是 **DS2 返工增量**，不是新封存基线；封存基线仍是 deepseek-workers/DS2（本轮只读、未改）。
设备证据不存在于此目录——DS6 尚未执行，任何"真机 PASS"都不在本轮范围。

## 先读顺序

1. REPORT.md —— 14 条返工项对照、红→绿、最终字节质量门、已知限制。
2. checks/ —— 原始日志与机器可读结果（红/绿都保留）：02/03 红证据、analyze/startup/resolver/linux-*/logic-wrapper、negative-results、patch-verify、license-artifacts。
3. product/POST-IMAGES.json + CHANGED_FILES.json —— 12 个后镜像 hash、base/overlay 溯源。
4. patches/ —— 4 份独立增量：product、tests、route（未变，byte-identical）、device-scripts。
5. INTERFACE-DS5.json —— DS5 可合并/不可声称的边界。
6. ds6/APP-WORKFLOW.md + ds6/ —— 交 DS6 执行前必须 leader 先审；tests/test_no_device_negatives.py 是无设备负例入口。
7. OPEN-ITEMS.json —— 8 项未知/限制（真机、blocking 字段、启动成本、Windows runner 挂起、TSSERVER_PATH、link set、正式包深度证据、待审）。

## 目录

- product/：后镜像（app/lib/*.dart、app/pubspec.*、app/test/**、engine/pi-apk/.../package-manager.js）+ POST-IMAGES.json。
- patches/：product-r1-vs-c3r4.patch、tests-r1-vs-c3r4.patch、route-r1-vs-asset14-pi.patch、device-scripts-r1-vs-ds2.patch。
- checks/：analyze-r1.log、startup-r1.log、resolver-result-r1.json / resolver-run-r1.log、linux-*.log、logic-wrapper-r1.json/.log、logic-runner-hung-r1.log、negative-results.json、patch-verify-r1.json、license-artifacts-r1.json、01-base-reconstruction.json、02-reset-red.json、03-script-red.json、04-overlay-assets.json。
- ds6/：EXPECTED.template.json、ds6_common.py、ds6_preflight.py、ds6_workspace.py、ds6_pid.py、ds6_events.py、ds6_cli_probe.py、ds6_lens_assets.py、ds6_app_runner.py、fixture/*、APP-WORKFLOW.md。
- tests/：test_no_device_negatives.py + negative-results.json（checks/ 中有副本）。
- licenses-scope/LICENSE-SCOPE.md：许可范围只写已复核部分（290≠217≠link set）。

## 复核命令（无需设备）

powershell 示例（在工作区根）：
- 校验 patch：git -c core.autocrlf=false apply --check patches/product-r1-vs-c3r4.patch（在 C3-R4 干净解压目录）；产物 hash 对 product/POST-IMAGES.json。
- 负例：python -X utf8 tests/test_no_device_negatives.py（期望 exit 0；checks/negative-results.json 应一致）。
- 许可：python 复核 checks/license-artifacts-r1.json 中 10 条 sha 与 DS2/SHA256.json 一致。

## 明确禁止

- 不得把本目录脚本的设备输出当已执行证据（DS2 未跑设备）。
- 不得声称「许可全部闭包完成」或把 290 条 crate 输入当 link set。
- 不得把 Windows 逐文件 wrapper 与 Linux 两个 heavy 文件结果合成「Windows 63/63」。
