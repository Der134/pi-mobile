# DS5 阶段 A 直接修正

**FACT 事实｜接收范围**：原封存交付 191 个受清单文件 + 2 个显式排除文件，共 193 个；191/191 双读一致。实际 APK、内部资产、82 个 bundle 成员已独立核对。证据：independent/RESULT.json。

**FACT 事实｜恢复方案错误已修**：原 REPORT §6、scripts/recovery_skeleton.py 与 checks/RECOVERY-READINESS.json 把低 versionCode 的历史 APK 当恢复配对，并要求卸载候选。修正版 files/scripts/recovery_skeleton.py 改为明确固定的历史 APK 身份参考；实际恢复必须使用同包、同证书、更高 versionCode 和更高 assetVersion 的恢复 APK，覆盖安装，保留数据。历史 APK 不能直接承担该恢复步骤。补丁与实跑见 patches/recovery-plan.patch、checks/SMALL-FIX-VERIFY.json。此发现补充 DS-R-04 的“无 P2”结论；尚未执行任何设备恢复。

**FACT 事实｜身份混用已修**：源码基线是 16/1.5.0，预检资产是临时 17/1.5.0；本地正式 APK ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7 内部实际是 12/1.3.0（independent/LOCAL-RELEASE-MANIFEST.json）。原 installedBaselineEngineAssetVersion=16 没有实装证据，已改 sourceBaselineEngineAssetVersion=16，实装字段置 UNKNOWN。实际目标设备的包、版本和 marker 必须另读。

**FACT 事实｜源树哈希可复算**：原 SOURCE-MANIFEST.tsv 的原始字节哈希为 ba95f09f4ae5747cdc476ed95f6ed9fd5c1ecc9e30cab3b4783ce79e149a289e；把 CRLF 归一成 LF，保留最后一个 LF，再对 UTF-8 字节计算得到 e9d63fc9b508f0d763c89a6e22c1d65c919d999b1c7ffa84bad8cf25acd9a51c。mode 是原 Windows 解包文件 stat 的 0666，622 行均如此，并非 ZIP external_attr。逐文件 size/SHA256 与固定 ZIP 622/622 一致；不得把该 mode 哈希推广为 Linux 文件权限。可直接运行 independent/verify_ds5.py 回源复算。

**FACT 事实｜密钥表述更正**：计算 SHA256 必须读取字节。原文“content not read”改为“仅哈希，未解析、未打印、未拷贝内容”。本轮修正版实跑主动不读取真实 keystore/key.properties，故其 false 库存项仅指本轮未提供，不能否定原交付的存在性记录；见 checks/SMALL-FIX-VERIFY.json。

**FACT 事实｜npm 计数更正**：本轮实测 17,286 entries = 15,529 文件 + 1,757 目录；按 npm/pipocket-extensions/ 前缀分割为 14,878 + 2,408。旧 14,879 + 2,406 相加为 17,285，不能称两者总数相同或单个条目的纯标签差。以后使用逐成员清单及本轮实际分割；不由旧摘要推导少文件/多文件或丢失归因。

**FACT 事实｜既有验证边界**：DS1-R4 入口已经按先前接收记录局部接收；旧 FINAL16 30/34 是历史整套结果，不能写成最新单例仍红。最终组合的完整九文件、logic、runtime 尚需本会话在最终冻结字节实跑，不能以 asset17 预检或历史 64/64、163/163 替代。

**FACT 事实｜APK 检查器已直接修复**：files/scripts/verify_final_apk.py 补齐 5 份资产与 3 份原生库、强制证书/资产版本、aapt 退出码及重复成员检查；改称 sourceApkBinding，明确只有源与 APK 两处。前一版 20/20 实验含旧漏检红→绿，见 independent/checker-fix/。最终累计版再补结束前复读 APK 和 8 份源输入，变化或消失即失败，保留初次与最终哈希；最终版实际为 2 个真实正例 + 6 个明确注入时点的晚改写/删除反例，8/8，见 checks/checker-final/README.md。这两组执行绑定不同的相邻后像，不能把前 20 项写成最终版又重跑了一次。

**UNKNOWN 未知｜共享缓存**：原报告称 F:/Gradle 与 Pub cache 全程只读，但前台 Gradle 使用可写缓存路径；缺前后缓存快照或系统写入轨迹，不能证明未写缓存。可确认的范围仅为未修改共享 App 跟踪文件和未更改 SDK/Gradle 配置。后续本会话探针构建采用独立写缓存或明确记录缓存使用，不沿用只读断言。

**UNKNOWN 未知｜最终组合**：DS2 产品输入尚未得到本会话最终接收；正式候选、同签名高版本恢复配对、最终同包设备矩阵均未完成。具体缺项与执行者均留在本会话，不退回 DS5/DS6。

## 复跑依赖补充

1. 官方重建依赖固定归档，读取 DS5 原 INPUTS.json 的 sourceOfTruth.readOnlyDependencies，并逐项校验完整哈希后复制到自己的 D 任务树；不能在共享树执行删除/重建 bundle。
2. 官方入口三个文件位于 D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/build/；实际使用脚本及 companion 已由 DS5 复制封存在 inputs/official-build/，其完整身份见原 INPUTS.json。
3. asset16 基线复现源：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/schema-nine-fix/candidate/app/assets/engine/pi.tgz，SHA256 b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801；bundle 为 F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/BUNDLE-V2/bundle-runtime-v2.zip，SHA256 01df756020d5954e67077f0005b0a918f56db36f689ca28cada00735041491c2；四个 overlay、provenance、成员与 schema 清单的路径/哈希见原 INPUTS.json 和 scripts/repack_asset17.py。缺任一项即停止复现，不凭相似输出替换。
4. 原 RERUN 中 APK 11a781ea… 是历史产物身份；重新编译须记录新实际哈希，不能保证构建可复现或把旧哈希粘贴成新结果。asset17 只允许复现原有相同运行字节；不同字节必须分配新版本，17 已被临时预检占用。
5. 所有带输出脚本先复制到新 D 任务树，再经 Use-ProjectTemp.cmd 执行；本修复包本身只读。封存原 DS5/DS-R 材料不改写。
