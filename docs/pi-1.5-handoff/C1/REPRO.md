# C1-v1 重跑

**FACT**：原命令、cwd、退出码与stdout/stderr见commands.jsonl、logs/*.command.json。脚本和历史失败均保留；不要自动全量运行历史脚本。所有新运行都必须在新系统临时目录，禁止覆盖共享pipocket或本交接。

1. 在PowerShell执行 `& "F:\workspace\pi-mobile\docs\pi-1.5-handoff\C1\reproduce.ps1"`。脚本仅创建新的系统临时目录并初始化；返回路径下是隔离root。bootstrap验证共享跟踪内容及固定补丁/资产hash，按W3→W4v2→lead stable→C1逐步check/apply，任何漂移停止。临时目录已存在则拒绝覆盖。
2. 固定W1 npm来自fixtures/w1-fixed-npm.tar.gz，13579文件逐一核验；不需要W1旧临时路径。不读/复制用户auth.json。引擎来自已归档W3候选与共享固定1.3.0资产，完整hash见VERSIONS.json；源若变化先比较，不能静默替换。
3. 以下命令在新root运行；`launch.py`为每次运行设置独立HOME/agent/cwd/tmp、W4_ROOT/W4_CLI/W4_NODE和PI_OFFLINE=1，并移除API_KEY/TOKEN/SECRET/CREDENTIAL环境变量。provider扩展放在隔离agent/extensions，独立后台进程也能发现它。只创建假凭证；网络替身只响应明确协议。

| 范围 | 运行命令（新root） | 判据 |
|---|---|---|
| 压缩最终冻结/计数 | python -X utf8 launch.py q-final-litellm q-final-litellm.mjs；随后q-final-copilot同名脚本 | 精确响应序列匹配，真实入口栈和发送层2/1/0、2/1/1一致 |
| 完整独立峰值矩阵 | python -X utf8 launch.py a-fresh a-fresh.mjs | 60新进程成功，全部参数相等、1个settled、pending0 |
| 断流/工具abort原矩阵 | python -X utf8 launch.py a a.mjs | 原80次；该历史脚本有监听器警告，回压修正版可参照a-v2 |
| 参数流abort | python -X utf8 launch.py a-v2 a-v2.mjs | 两版各5次abort-stream，工具执行未开始 |
| 部分文字/图片 | python -X utf8 launch.py a-image a-image.mjs | 两版真实partialResult；用C1重放测试核对保留 |
| 请求边界 | launch.py分别运行q-more、strict、q-errors、q-vertex、q-prefix、q-tools-v3 | 实际调用次数/响应见各脚本断言 |
| MCP | launch.py分别运行c-v3 c.mjs、c-http c-http.mjs、c-timeout-v2 c-timeout-v2.mjs、oauth oauth.mjs | 明确本地传输；真实OAuth仍未授权 |
| 图片/分类器 | launch.py运行i i.mjs、q-image q-image.mjs、c-classifier-v4 c-classifier-v4.mjs | 实际resize/read/classify/image输出；不证明真实识图 |
| 信任/离线/SDK | launch.py先运行f f.mjs，再f-v2 f-v2.mjs、f-config f-config.mjs、e-independent-v3 e-independent-v3.mjs | f首次空命令表不能作通过；f-v2初始化真实temporary npm缓存后54条命令 |
| 实际帧重放 | F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe run baseline/app/test/logic/c1_stream_replay.dart <新root>/delivery/<a或a-v2或a-image或a-fresh> | 真实帧/倒序末帧、部分文字图、中止、耗时、单卡 |
| 检查 | 在baseline/app运行dart analyze；在baseline运行powershell -File tools/run-logic-tests.ps1 | 静态0问题；完整套件有退出0与62/62结束记录 |

**FACT**：源码与最终补丁版本为C1-v1；引擎1.3.0/1.5.0；W1版本见f-v2/result.json；精确来源、hash见INPUTS.json、VERSIONS.json与SHA256.json。工具链沿用原工作站已有Node/Python/Dart，不新增第三方库。

**UNKNOWN**：迁移到其他工作站时，Flutter依赖目录和Android运行环境需另行初始化。bootstrap会核对本机package_config.json原hash，不能拿缺失声明/编译器的结果宣称Static类型兼容。

4. 运行完将新root/delivery原始证据复制到另一个获准交接子目录、逐文件hash复核，再仅删除这次由reproduce.ps1创建的目录。此重跑入口保留新临时目录供复核；不会自动删除失败现场。正式App设备测试按C3-INTERFACE.md及W6-A恢复验证流程。

## 重放入口补正（leader，2026-11-05）

**FACT**：原重放脚本遇到空目录会输出 `replay cases=0` 并退出0。已提供 [replay-input-guard.patch](../lead/C1-review/replay-input-guard.patch)，仅增加空用例拒绝断言；须在C1原补丁之后、在新隔离baseline内先 `git apply --check` 再 `git apply`，不要重复应用，不修改原交付产品补丁。

**FACT**：leader实际验证空目录修补前退出0、修补后退出255；四组304次真实帧重放仍全部退出0，定向静态检查退出0。证据见 [patch-and-test-check.json](../lead/C1-review/patch-and-test-check.json)。这不替代最终App完整套件和Android验证。C1旧临时目录的自动审批拒绝仍有效，不得借本重跑入口绕过删除拒绝。
