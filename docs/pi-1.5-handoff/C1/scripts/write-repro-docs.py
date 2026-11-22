from run import *
(OUT/'C3-INTERFACE.md').write_text('''# C1-v1 给C3的接口与验收要求

**FACT**：C1补丁只改chat_reducer.dart及原始帧重放测试，未改EngineService。基线、补丁完整hash和文件hash见REPORT.md、VERSIONS.json、CHANGED-FILES.json。

1. 在C3隔离最终基线上先check再apply本补丁。若chat_reducer.dart已变化，先对照CHANGED-FILES的beforeHash与当前文件；比较后合并，不全量覆盖files/。startup候选由C3单独维护。
2. 实际启动最终App，断言目标包名与截图尺寸；每次点按前重读界面。运行本地假凭证/SSE探针，覆盖500KiB参数、参数流abort、工具部分文字/图后abort、断流与后续新请求。观察工具卡唯一、在飞/中止/耗时及部分文字和图片可见。
3. 从真实EngineService记录每个id的完成次数、settled前后pending数量、旧代退出/stop/restart后pending清理；旧进程末帧不得改变新代。C1的客户端pending=0不能代替这些App内部证据。
4. 核对App SettingsManager实际改全局一项MCP暴露后，url/env/headers/未知键保持；项目配置只读且hash不变。C1的引擎读取不变hash仅关闭只读启动边界。
5. 截图及原始帧绑定实际APK hash、引擎assetVersion13/pi1.5.0与pi.tgz完整hash。正式覆盖安装由W6-A完成恢复验证后进行。

**UNKNOWN**：C1专用x86_64 AVD的ARM64 native bridge未能解析libz.so.1，所以没有最终App设备通过证据。C1没有将此归因于EngineService或上游引擎。无须重复其已关闭的纯逻辑/发送层矩阵；需补的是上面实际App接口与画面证据。
''',encoding='utf-8')
(OUT/'HISTORY-NOTES.md').write_text('''# C1-v1 原始失败和证据限制

- **FACT**：W4 patch以core.autocrlf=false检查失败；根据原文件CRLF改用true后先check再apply成功。C1补丁保留真实行尾，最初两份不可应用补丁在history/patches保留；唯一验收版本见patches/C1-v1-stable-partial-tool-results.patch。
- **FACT**：q/q-v2使用的预投影与自动overflow恢复投影不符，原单摘要预期实际落入split；保存原失败，最终使用真实_omitRecoveryAttempt+prepareCompaction，未重写分类器。q-final-*冻结精确响应序列，其他历史版本不作为最终序列冻结证据。
- **FACT**：f首次离线-e得到空命令表，不能判包已加载。实际temporary npm缓存路径初始化后f-v2才取得54条命令。explicit-install使用npm_config_offline而非错误的install --offline。
- **FACT**：MCP初稿tools:[]排除了所有工具；后续noTools:true保留扩展。初稿漏发session_shutdown导致进程不退出，按本轮PID和完整命令行核对后清理；最终c-v3正常退出。timeout首稿把嵌套MCP结束算作外层codemode结束，5误认3；按toolName过滤后复验3个外层超时及后续恢复。
- **FACT**：独立SDK导入初稿alias漏子路径/agent-core，补全直接SDK映射后六包导入成功。e-independent-v3仍写e-independent/result.json，覆盖了最初结构化结果；初次stdout保留3成功/3失败，原JSON未恢复。不得把当前JSON当作初次失败原文。今后同名输出目录已存在即应拒绝，或每次分配唯一目录。
- **FACT**：f-v2/sdk-view.json的declarationSource只是脚本写入的路径字符串，固定APK实际无该d.ts。Static/TSchema类型未编译，见SDK-BOUNDARY.json；typeof Static不是类型兼容证据。
- **FACT**：codemode工具返回的是转换后的图片块，不能把它当原始工具result.content使用；最初探针因此失败。按固定codemode文档修正后，c-classifier-v4真实read→classify→image成功。未改引擎。
- **FACT**：原80次流式探针记录同一进程累计峰值；a-fresh新增完整60个独立进程矩阵。原服务端回压等待留下监听器警告，a-v2/a-fresh已清理drain/close中未触发的监听器。它是探针实现问题，不归因于引擎。
- **FACT**：chat_reducer首次修复只接受runningTool=true，停止标记提前置false时仍丢部分结果；失败日志保留。最终按尚在飞的执行id接收更新，真实帧断言与完整逻辑套件通过。

**INFERENCE**：现有AGENTS关于真实调用、回源、没有证据不得PASS和最小改动已覆盖这些失败；本轮未产生必须修改根AGENTS的新规则。复盘仅写本交接目录。
''',encoding='utf-8')
(OUT/'REPRO.md').write_text('''# C1-v1 重跑

**FACT**：原命令、cwd、退出码与stdout/stderr见commands.jsonl、logs/*.command.json。脚本和历史失败均保留；不要自动全量运行历史脚本。所有新运行都必须在新系统临时目录，禁止覆盖共享pipocket或本交接。

1. 在PowerShell执行 `& "F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\C1\\reproduce.ps1"`。脚本仅创建新的系统临时目录并初始化；返回路径下是隔离root。bootstrap验证共享跟踪内容及固定补丁/资产hash，按W3→W4v2→lead stable→C1逐步check/apply，任何漂移停止。临时目录已存在则拒绝覆盖。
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
''',encoding='utf-8')
# Repro launcher must propagate timeouts instead of turning None into success.
shutil.copyfile(ROOT/'launch.py',OUT/'history/launch-original.py');p=ROOT/'launch.py';s=p.read_text(encoding='utf-8').replace("sys.exit(r['exitCode'] or 0)","sys.exit(r['exitCode'] if r['exitCode'] is not None else 124)");p.write_text(s,encoding='utf-8')
for p in ROOT.iterdir():
 if p.is_file() and p.suffix in ['.py','.mjs','.ts']:shutil.copyfile(p,OUT/'scripts'/p.name)
print('documents and scripts ready')
