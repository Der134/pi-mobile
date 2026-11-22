# 统一候选当前交接

**FACT 事实**：按用户最新分工，本副本已停止实施；没有继续合入、测试或构建。当前副本保留为只读输入，外部 DeepSeek 应复制到自己的新隔离目录续做，不直接修改本副本。临时目录未删除。

| FACT：项目 | 准确值 |
|---|---|
| 系统临时根 | `C:/Users/12648/AppData/Local/Temp/pipocket-unified-direct-aa1at3k7` |
| 统一源码副本 | `C:/Users/12648/AppData/Local/Temp/pipocket-unified-direct-aa1at3k7/repo` |
| 冻结起点 | `docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip` |
| 起点完整 SHA256 | `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c` |
| 起点源清单 | `docs/pi-1.5-handoff/C3-R4/final-v2-checks/source-before.json` |
| 源清单完整 SHA256 | `d02b37e07976f0574b93eca1364778823a5a708aa00993c0503fe3587fd8c5e5` |
| 当前引擎清单 | `assetVersion=14 / piVersion=1.5.0` |
| 当前真实 pi.tgz SHA256 | `b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801` |
| 当前真实 manifest SHA256 | `c5a2f0dc343cdbc5b7dd5b1e089ddcd25b071c83f3c9d6001d3a294fd79d4200` |

**FACT 事实**：已完成的操作只有以下两步，证据分别保存在同目录 JSON 中。

1. 核对固定 ZIP 的 SHA256、ZIP 完整性、全部 600 个归档成员及源清单，然后解压并重新核对 600/600 文件。见 `BASELINE-VERIFICATION.json`、`source-00-baseline.json`。
2. 核对 schema-nine-fix 真实资产对及 pi.tgz 全部 6,421 个成员，成对复制 pi.tgz 和 engine_manifest.json，复读哈希与 14/1.5.0。只有 `app/assets/engine/pi.tgz` 与 `app/assets/engine/engine_manifest.json` 两个路径变化。见 `ASSET14-VERIFICATION.json`、`asset14-member-verification.json`、`source-01-schema14.json`。

**FACT 事实**：没有应用 C4 三个小产品补丁、其测试补丁、lens 集成补丁、共同设置锁补丁或 diagnostic 叶子补丁；没有运行 pub get、analyze、逻辑/runtime 检查或 APK 构建；没有操作设备、共享 pipocket 或共享构建镜像。原 C3 固定主包内已有的代码保持原始字节，本轮不把它重新解释为已做全部诊断审计。

**FACT 事实**：当前已执行的两个步骤均无冲突。尚未对待合并补丁执行 check/apply，不能把历史其他副本的成功写成此副本成功。`prepare-unified.py` 是本轮已执行准备过程的记录，不能将重跑它视为后续合并入口。

**UNKNOWN 未知**：schema14 与最终宿主/lens/C4 组合、路由变更、真实 asset15、正式或调试 APK、最终设备验收均未在此副本完成。后续需要先审核固定来源和补丁顺序，再在新的隔离副本逐项 check/apply 并验证；最终引擎路由发生变化时，必须真正重打资产及更新为 15，不能只改 manifest 标号。

**FACT 事实**：C2 实际工具夹具的独立交接位于 `../C2-matrix/README.md` 和 `REPORT.md`，其最终 20 项检查及 fresh-session 7 项检查仅绑定 Windows 隔离真实工具实验，不能填为统一候选或 Android 通过。完整清单 `../C2-matrix/SHA256.json` 的 SHA256 为 `9b7cd29491fe6af3ebffc908cb3d911ef114be0d3ecfe637f50c2d10fa4997c1`。
