# 首次安装与逐文件同步调查

**FACT｜修订**：下文最初的 `entry-fix.patch` 存在重复 tar 成员漏检，不能作为最终候选。archive 4.3.0 会先合并同名成员；`entry-fix-r2.patch` 检查解码器原始成员。真实资产派生的双条目归档在原候选被接受、R2 明确拒绝；缺入口也明确拒绝，均保留旧状态（`NEGATIVE-TEST.json`、`negative-test.stdout.log`）。R2 的真实资产旧标记回滚、正常安装、损坏拒绝和重装恢复通过（`POSITIVE-R2.json`）；R2 未合入调试包或正式包。

**FACT｜实测成本**：在 D 盘隔离目录调用 FINAL16 `EngineAssetTransaction.installBundle`，真实 pi/npm 资产、原有逐文件 `flush: true`，首装耗时 76,586 ms；`isBundleInstalled` 返回 true，真实 npm 11.19.0 `--version` 退出 0（`OBSERVATION.json`、`probe.dart`）。随后在相同宿主、相同资产下，对 DS1 的 RFC 原补丁先 check 再 apply，使用 RFC 后像重新安装，耗时 20,203 ms，初始安装判据与 npm 退出码同样成功（`RFC-INPUTS.json`、`RFC-RUN.json`、`rfc.stdout.log`）。

**INFERENCE｜性能边界**：两次为按顺序进行的各一次实测，缓存冷热、系统负载和文件系统未严格控制，显示本机存在值得追查的成本差异，不能外推 Android 首装耗时、稳定加速比例或 120 秒门的最坏情况。

**FACT｜已提交树的损坏检测反例**：真实安装成功后，将该任务隔离树的 `npm/lib/cli.js` 从 419 字节截断为 0；这是 `EngineSetup` 所列必需文件，但 `isBundleInstalled` 只确认其存在。调用实际安装状态检查仍返回 true，实际 npm 退出 1 并报 `TypeError: require(...) is not a function`。原实现与 RFC 后像均复现；未触碰用户目录。该操作是主动制造提交后损坏，不是实际断电测试。

**FACT｜事务边界**：`installBundle` 将 staging 下的 pi/npm 两个目录移到正式位置，再移动 active 标记并删除 journal；安装检查仅对 pi 和 npm 的两个 CLI 文件核算哈希，其他文件仅检查少量路径存在。DS1 RFC 只取消 staging 期间每个文件的 flush，保留标记/journal flush（`product-rfc-staged-extract-flush.patch`）。

**FACT｜全归档回读成本**：宿主 Python 直接将固定 pi/npm 两个压缩包中的 21,951 个文件逐个与安装树做 SHA256 对比，305,333,288 字节全部匹配；随后截断入口，第二遍检测到唯一不匹配 `npm/lib/cli.js`。首遍 228,076 ms，紧接第二遍 6,175 ms（`FULLCHECK.json`）。该实验不检查安装树额外文件，也不代表 Dart 或 Android 的耗时。

**INFERENCE｜决策**：不能据“staging 在提交前不可见”推导取消逐文件同步不会损害提交后的数据：目录提交后仍未持久化的其他文件可能在异常断电时损坏，而当前安装检查无法可靠发现。主动截断反例证明检测缺口，但不证明任何特定 Android 文件系统实际发生掉盘。原实现也尚未证明目录元数据、journal 及物理存储在突然断电后的完整持久性。因此不建议在没有更强证据时合入该 RFC。

**UNKNOWN｜待满足的条件**：若改为批量持久化，需逐平台证明数据与目录元数据在提交前确实持久化、失败/中断时原版本可恢复，并用真实掉电或可控故障存储的完整恢复测试验证；仅对当前两个 CLI 哈希或终止进程不够。也可研究仅准备严格必要的共同锁依赖，避免首存时安装整个 npm/pi，但需保持真实 pi 与 powerline 间的共同锁、首装与旧资产状态分类以及失败保留原字节；目前尚未证明这种改法可行。120 秒原判据未修改，九文件整套和 Android 首存实测尚未完成。

**FACT｜npm 入口窄修订候选**：`entry-fix.patch` 保留逐文件 flush；安装时从实际 npm 归档计算 `lib/cli.js` 的期望哈希，回读 staged 文件确认后写入 active marker，后续 `isBundleInstalled` 读取该文件并与 marker 对比。该哈希沿用现有 FNV 实现，不声称抗恶意碰撞；单个入口的验证不代表整个资产树完整。补丁 check/apply 和后像一致（`ENTRY-PATCH.json`），隔离 `dart analyze lib` 零问题（`ANALYZE.json`）。

**FACT｜真实资产失败与恢复**：`entry-fix-test.dart` 使用真实归档、实际事务实现和隔离文件：旧 marker 被旧判据接受、新判据拒绝；注入第二次交换失败后，旧 marker、pi CLI 和 npm 入口字节不变；重新安装生成新 marker，截断入口后检查拒绝，单独执行无 journal 的 `recoverBundle` 不会掩盖损坏，随后实际重新安装后检查通过且入口字节恢复。三次实测分别为 96,282 / 89,213 / 88,465 ms，命令与输出见 `ENTRY-TEST.json` 和 `entry-test.stdout.log`。旧 marker 被拒意味着已经安装的旧版本需一次重装；`EngineSetup.piCli` 在此之前按已有不可用资产分类拒绝，而非无锁写入。

**FACT｜宿主微基准**：修订后的真实安装树中交替运行原与候选安装检查各 20 次，暖缓存中位数分别 821.5 微秒和 876 微秒；逐次测量见 `entry-benchmark.stdout.log`。未测 Android、冷启动、完整逻辑套件、实际断电或升级覆盖安装。该候选尚未合入已交付调试包。

**FACT｜范围**：本轮 RFC 仅在隔离副本应用以实测，未改产品、共享仓、设备或封存交付。先前留下供设备调试使用的 D 盘任务根仍保留；该根中仅新增本轮的两个隔离实验目录。
