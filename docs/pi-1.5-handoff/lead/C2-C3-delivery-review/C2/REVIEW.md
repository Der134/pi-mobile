# C2-R5 交付独立接收复核

## 结论

**INFERENCE**：接收为 W6 的固定候选输入与故障定位证据；C2 保持开放。依据是以下逐文件、补丁、归档和工具结果回算；Android 最终部署、13 工具和设备反例可推翻对应功能判断。原 REPORT.md、README.md 和 TOOL_MATRIX.md 的“未关闭”口径与现有材料相符。

**FACT**：本轮只读 C2 原交付与列明的历史归档；未操作 ADB、手机、平板或模拟器，未调用模型、构建 APK、运行完整 App 测试或改共享 App。只在新系统临时根执行补丁检查、应用与 JS 语法检查，输出留在本审核目录。来源：audit_c2.py、patch-chain-check.json、draft-check.json、temporary-root.json。

## 独立核验

| FACT：对象 | 结果 | 来源 |
|---|---|---|
| C2-R5 总交付清单 | 956/956，缺失0、多余0、内容/大小变化0 | manifest-check.json；原 SHA256.json |
| lens-assets-candidate.tgz | 13,596,608 B，SHA256 `6563b91213bb4135591b174bc9df322b8f6bd6487da1c7adbbf57247bf97f0ed`；1,674成员大小及SHA全部匹配 | archive-check.json |
| App草稿清单 | 去掉归档package/前缀后1,674路径及SHA与归档完全一致 | archive-check.json；handoff-20261105/lens-assets-manifest.json |
| 固定npm→三产品补丁 | 每步check/apply均退出0；最终index.js与候选归档逐字节一致，Node语法检查0 | patch-chain-check.json |
| 资产安装草稿 | 对C3 v2最小原基线check/apply均0；只证明补丁适用，未新跑安装或启动 | draft-check.json |
| C3/W3绑定 | C3源码ZIP `9cba3213…5da2c` 完整；包内资产13/pi1.5.0及W3 pi.tgz `65fb4a06…b8b8c` 匹配 | draft-check.json |
| 历史外部输入 | input-check.json列明10项逐项大小/SHA匹配；历史APK及native ELF条目匹配 | external-input-check.json |
| LSP结果回算 | 11/11 true，与worker保存值一致；device-lsp-events及lsp-recovery-events逐字节相同 | lsp-checks-recomputed.json、integration-details.json |

**FACT**：完整候选的补丁顺序是 R4 `lens-android-lsp2.patch` → R5 `lens-android-realpath.patch` → R5 `lens-android-lsp-cold-cache.patch`；对应SHA分别为 `f1593442…4c9aa`、`28607365…1d6b5`、`583451fe…7a25a`。本轮从固定原 npm 的 lens index.js 实际按此顺序应用，最终字节与候选相同；不是仅复述已保存的check结果。来源：patch-chain-check.json。

**FACT**：本次草稿源绑定C3 v2/资产13，尚未合入leader的schema修复资产14；现有证据不能写成资产14组合已通过。草稿把已有crypto3.0.7从transitive提升为direct main，锁内版本和包哈希不变；没有新版本解析证明以外的推断。来源：draft-check.json、草稿patch及replay-pub-get.stdout。

## 已取得的功能证据边界

**FACT**：回算的原始隔离工具结果中，冷诊断0确认/1未确认，热诊断有已确认文件与TS2322；defer/suppress输入按真实诊断身份生成、返回非error，defer未改文件，suppress插入预期注释，样本恢复原字节。刷新仍显示阻塞TS2322且pending，辅助扫描未完整。来源：lsp-checks-recomputed.json；原device-lsp-events.jsonl。它们不是本轮新的设备调用。

**UNKNOWN**：defer的进程内集合、重启后刷新、完整原始RPC帧及最终两设备仍缺对应状态/帧/设备记录。工具返回非error不等于上述条件已验证；suppress持久结果不能反证defer内存状态。

**FACT**：原安装草稿的复跑记录保存5条命令退出0和首次安装、重复调用、缺失/损坏grammar恢复、旧marker不匹配时重装、坏归档拒绝及合成用户数据保持。它没有构造两份不同版本资产。来源：原handoff-20261105/replay-result.json、replay-test.stdout、asset-tests.stdout；本轮仅回源，没有再次运行。

**UNKNOWN**：生产启动连接、崩溃中断恢复、Android权限/执行路径、完整13项工具、可信边界、生命周期及资源尚缺最终候选运行证据。原TOOL_MATRIX.md各行已列具体缺项，不宜汇总为“13工具通过”。

## 接线与分发的具体缺口

**FACT**：候选归档没有ELF成员，也没有tools/node_modules/.bin入口；语言包的实际bin字段分别指向typescript-language-server/lib/cli.mjs和typescript/bin/tsc、bin/tsserver，两个package.json没有声明runtime dependencies。来源：integration-details.json。原lsp2补丁处理的是托管`.bin/typescript-language-server`与`.bin/tsc`路径。

**INFERENCE**：W6须生成/映射托管入口，或明确配置原脚本路径；并实际验证TOOLS_DIR、Node调用、native CLI路径及权限。否则，仅通过LensAssets.ensure的解包校验不足以证明LSP/AST已接通。明确自定义命令或后续安装器创建入口的证据可推翻“仍缺接线”的判断。

**FACT**：17个包的已定位许可文本均对应候选内的真实路径/SHA；其中`node_modules/@ast-grep/cli`没有定位到常用名称文本。12个grammar与指定0.1.13发布包对比10同2异（bash、yaml）。这些都是文件/字节观察，不能据此作许可适用性或合法分发结论。来源：integration-details.json、原license-candidate-mapping.json、grammar-upstream-evidence.json。

**UNKNOWN**：native CLI链接闭包、Node二进制来源/notice、grammar精确源码及两份不同文件的来源、最终APK实际分发闭包仍需完整绑定材料。原映射明确保留这些UNKNOWN；本轮没有把候选文本升级为法律结论。

## 轻度派发口径建议

**FACT**：README提“两个C2产品补丁”指R5新增两个；完整候选实际还依赖R4 lsp2基础补丁。建议leader在统一清单直接写三步完整顺序，避免后续模型只应用两个。C2原说明未改，因此原956项清单保持有效。来源：README.md、lens-assets-candidate.json、patch-chain-check.json。

**INFERENCE**：可以直接收下的最小W6输入是固定资产/清单、三补丁完整链、单独native ELF及其来源材料、安装草稿和原始功能证据；正式包、启动部署与完整工具/设备验收继续作为门槛。详见 W6-INPUTS.md。

**FACT**：本轮仅新增临时根 `C:/Users/12648/AppData/Local/Temp/pipocket-c2-accept-review-1k97lcxn`；未尝试删除，留给parent统一收尾。没有进入既有临时根或改变C2历史清理记录。来源：temporary-root.json。

**INFERENCE**：本轮没有发现需改C2产品源的已证实新缺陷；未新增永久规则。原规则关于回源、设备边界和逐字节归档足以覆盖本次复核。
