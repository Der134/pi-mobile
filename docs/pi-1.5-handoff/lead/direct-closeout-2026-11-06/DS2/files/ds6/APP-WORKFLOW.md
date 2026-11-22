# DS6-R2 设备工作流（App EngineService 通道）

> 本文只给 DS6/DS5 在**真机**上执行。DS2 未操作任何手机/平板；本目录脚本均未在设备上运行。
> 独立 Node CLI 探针（ds6_cli_probe.py）**不是** App/页面证据，单独列为 channel=standalone_cli_not_app，
> 永远不能填 App/页面通过行。App 页只由 ds6_app_runner.py 的 verify/verify-fresh 判定。

**FACT｜leader 直接修订 2026-11-06**：公开路径允许 `/sdcard` 到真实存储根的系统别名；在任何创建前核 canonical 前缀，后续 owner/根/子路径复读仍须相符。已有 series 的 fresh prepare 也先核 owner 与扩展，matrix prepare 不重复覆盖。清理的 dump 路径只允许本轮 run 根的 `dump-N.xml`，本机证据文件不得越出当前证据目录。

**FACT｜页面判据**：卡片必须出现实际 App 的 `工具 <工具名>，执行成功` 语义，普通文本中列出 13 个工具名不算卡。fresh 与 matrix 使用相同的进程身份、截图文件和实际目视确认侧车检查；A/B/C 的前一轮完成目视确认后才能准备下一轮。当前语义未暴露 toolCallId，运行归属还需同一专用会话/最终候选身份，不能靠工具名推定跨会话对应。

## 0. 核心契约（R2 修复）

- **一个 series 贯穿一个测试系列**：prepare 创建 app-series.json（seriesId/run_id/nonce/设备/包/APK/fixture），
  capture/verify/cleanup 必须用**同一个 --out**；每个 stage 只新增自己的 captureId，不再随机换 run id。
  prepare 与 capture 的 run id 必然一致；不一致即 REJECTED_INPUT。
- **公开 workspace 有归属证据**：脚本在 /sdcard/Download/ds6-app-r1/<run-id>/workspace 创建（首次必须不存在），
  写 .ds6-owner.json 并回读；每阶段重新 readlink -f、真实路径包含关系、owner 全字段复读后才写/删。
  固定扩展名 ds6-r1-faux.ts 已存在时 **拒绝覆盖**（BLOCKED），cleanup 只删本轮创建的扩展/工作区。
- **capture 读下载后的 XML 文件**：uiautomator dump + adb pull 到本机文件，核 dump/pull exit、新文件、
  可解析 XML 与文件哈希；pull 的 stdout 摘要永远不当 XML。截图存为 PNG 文件并读回尺寸/哈希。
- **人工目视门**：capture 拿到 fixture_final 后返回 AWAITING_VISUAL_CONFIRM（exit 4），DS6 打开保存的
  shot-*.png 目视后执行 --stage confirm-visual --visual-note '...' --seen-sha <每个截图的 sha>；再次
  capture 才可能 PASS。未确认的 capture 永远不 PASS。
- **verify 是纯离线**：不启动设备、不调用 adb；错误父进程、纯文本假卡、缺失/旧/尺寸不符 PNG、旧事件均 FAILED/REJECTED，
  没有恒真分支。UI 卡判据 = 13 个**互不相同**、有非零 bounds 的节点各命中一个工具名（单节点列出全部名字=假卡）。
- **fresh A/B/C**：同一 series 下每个 label 有独立 run_id+nonce+boundary；workspace 内
  run-id.txt/run-nonce.txt/fresh-stage.txt 由 prepare 写，fixture 读文件（App 不能设置引擎 env）。
  三进程必须不同 pid/runId，C 起始字节 = B 结束字节，C 抑制仍生效。
- 每个 stage 入口仍强制本轮 preflight（拉取设备已装 base.apk 哈希比对 EXPECTED、前台包、截图尺寸）。
- 任何 BLOCKED/UNKNOWN 都不得写成 PASS；App 通道与 CLI 通道分别列证据。

## 1. 准备（DS5 填 EXPECTED.json）

- ds6/EXPECTED.template.json 复制为 EXPECTED.json：candidateApkPath/Sha256/Kind/VersionName/VersionCode、
  packageName、serial、engineCliSha256、libnodeSha256、assetTgzSha256、assetManifestSha256、nativeLibSha256、
  lensBundleFiles、lensManifestVersion、piLensVersion=4.4.8、lensToolCount=13。
- 深度 App 通道只接受 **debug** 候选（package 以 .debug 结尾）；release/recovery 只能做安装身份/启动 smoke 并单列。
- 设备：安装 debug 候选、停止引擎、前台打开 PiPocket。

## 2. App 通道 13 工具矩阵（同一 series：prepare -> capture -> 目视 -> verify -> cleanup）

设 OUT=某个新的本机目录（如 C:/ds6/app-run1），EXPECT=EXPECTED.json。

1. prepare（创建 workspace/扩展，写 series 身份）：
   python ds6/ds6_app_runner.py --expect EXPECT --out OUT --report OUT/prepare.json --stage prepare
   - 输出 PASS，OUT/app-series.json 与 OUT/app-bundle.json 生成；按输出 steps 在 App 里选
     bundle 中记录的 **workspace 子目录本身**（不是 run 根；fixture 从 cwd 读 run-id.txt/sample.ts），
     新建会话启动引擎；fixture 自驱约 2-4 分钟，不切前台。
2. capture（第一个入口）：
   ... --stage capture --out OUT --report OUT/capture.json
   - fixture_final 出现后返回 AWAITING_VISUAL_CONFIRM（exit 4），并写 visual-confirm-request.json。
3. 目视（DS6 必须真看图）：打开 OUT/shot-*.png，确认 13 个工具卡与页面终态；然后：
   ... --stage confirm-visual --out OUT --report OUT/visual.json --visual-note "<你实际看到的>" --seen-sha <sha1> --seen-sha <sha2> ...
   sha 必须与 request 中的截图文件一致（脚本会重算文件字节，不符即 REJECTED_INPUT）。
4. capture 复跑（消费确认）：... --stage capture ... -> PASS 才进入 verify。
5. verify（纯离线，可不在设备旁）：
   ... --stage verify --out OUT --report OUT/app-verify.json
   - app-verify.json 必须 PASS；engineProcess（pid/starttime/cmdline/uid/parent）、事件 run/nonce/series、
     matrix 语义（blocking/advisory 计数真实存在、defer 字节不变、suppress 插注释且抑制后不再报 6133、
     restore=initial、fixture_final 仅辅助）、13 卡节点、截图文件与尺寸、目视确认共同成立。
6. cleanup：... --stage cleanup --out OUT --report OUT/cleanup.json
   - 只删本轮 owner 化 workspace/扩展/自己写的 dump；复读 extensions 回到 pre-state、settings 哈希不变、
     workspace/run 根消失、前缀保留。任何安全检查失败 -> BLOCKED 且零删除命令。

> App 内 13 工具若失败：看 app-verify.json 的 checks/matrix.failedChecks；不得把 fixture 自报当页面证据。
> 怀疑旧 run/旧 bundle：直接换新 OUT 重来；脚本拒绝复用已存在的 run 根。

## 3. fresh-session（3 个真实新进程，同一 series/受控项目）

OUT=某个新的本机目录（如 C:/ds6/fresh-run1），A/B/C 必须按顺序；每步先在 App 内停止引擎，再 prepare，随后新建会话并启动引擎，确保三个真实独立进程。只新建会话而不重启引擎不算新进程。

1. A：--stage prepare --series-fresh --fresh-label A --fresh-stage defer --out OUT ...
   -> App 选 A prepare 输出的 workspace 子目录本身 -> 新会话 -> 等待 -> capture/confirm/capture（加 --fresh-label A）。
2. B：--stage prepare --series-fresh --fresh-label B --fresh-stage observe --out OUT ...（要求 A 已 capture）
   -> App 新会话 -> capture/confirm/capture（--fresh-label B）。
3. C：--stage prepare --series-fresh --fresh-label C --fresh-stage verify --out OUT ...
   -> App 新会话 -> capture/confirm/capture（--fresh-label C）。
4. --stage verify-fresh --out OUT：三 run 的 pid/run_id 互不相同、series 相同；A defer 不改字节；
   B 重新观测到真实 6133 后 suppress 写注释；C 起始字节 = B 结束字节、6133 不再报、restore=initial。
5. cleanup 同矩阵（一次清理共享 workspace/扩展）。

## 4. 公开恢复路线验收（App 页面操作；脚本只做证据）

前提：§2 矩阵 PASS 建立健康基线；记录 snapshot-canaries（见 §5）。

1. 停止引擎；python ds6/ds6_lens_assets.py --mode corrupt ...（损坏 1 个 manifest 文件 + 删 LSP 入口）。
2. App 点「启动引擎」-> 预期失败并进入 crashed；点「重置引擎资产」-> App 内重置（公开路线）。
3. 点「启动引擎」-> 应成功（lens 重装 + 引擎解包）。
4. --mode verify-repair 证明损坏/缺失文件按 manifest 字节恢复、1678 文件、native 链接指向 nativeLibraryDir。
5. --mode reset-check --canaries <快照>：
   - 受控 canary 文件**逐字节摘要**不变（内容级判据）；
   - 用户区仅 stat 元数据对比（contentRead=false；不读取/不声称 auth/settings/models/mcp 内容）；
   - assets 重装 PASS、marker=2、旧备份 0、quarantine>=1。
6. 复跑 §2 确认重置后 13 工具仍可用。

两份 .pipocket-lens-assets-old-* + 无 dest 的原始 P1 现场（root 设备）：停引擎 -> run-as 造两个 old 并删 dest ->
启动失败且文案指向重置 -> App 重置 -> 重装成功。**不要**用删除状态目录伪造 fresh。

## 5. 受控 canary（R2 判据变化）

- python ds6/ds6_lens_assets.py --mode snapshot-canaries ... 现在会：
  1) 在 <app files>/ds6-probe-canaries/<run-id>/ 创建 3 个固定字节样本并回读；
  2) 记录每个文件的 sha256/bytes（快照内容级判据）；
  3) 只记录 pihome/settings、sessions、pi-lens-state、extensions、models-store 的 name/size/mtime
     （每区最多 50 个文件），contentRead=false。
- reset-check 用 1) 的字节摘要证明受控样本未变；用户区若元数据变化会列出 diffs，但**内容保全不是脚本能证的**：
  DS6 在授权边界内另行目视/操作；不得把"路径数/列表摘要相同"写成"用户文件内容不变"。

## 6. 无设备负例（DS2 已跑，DS6 可复跑）

- tests 下 python -X utf8 test_no_device_negatives.py：原 21 个负例（含 preflight/workspace/pid/event 语义），
  正向控制已改为真实 fixture 事件形状（mark 由 disposition+callId 关联，无测试专属字段）。
- tests 下 python -X utf8 test_app_runner_no_device.py：9 组 R2 用例：真实 main() 全生命周期正控、
  leader 5 个拒收见证转绿、安全门（错 APK/前台/尺寸、预存扩展、符号链接、prefix sibling、伪扩展、错 owner/nonce/serial）、
  offline verify 负例、fresh A/B/C 全流程 + 负例、受控 canary。
- 两者都是 fake transport（虚拟设备文件系统）与明确 mock 的 pi runtime/pi-ai；**不是设备能力证据**。
- 新增 `python -B tests/test_safety_closeout.py --out <全新绝对TEMP目录>`：6 个直接修订对照、当前输出目录及 4 个非法 identity/3 个外部证据路径门；输出不得放回交付树。完整旧套件应先复制交付到自己的新 TEMP 再运行，避免改写封存的结果 JSON。

## 7. 已知限制 / 交给 DS5-DS6

- UNKNOWN：真实 App 13 工具、页面终态、截图目视、重置现场、fresh 三进程、Android native 链接 —— DS6 按本文执行。
- UNKNOWN：真实 pi-lens 是否提供 blocking/advisory 字段；fixture 已从真实 tool_result 文本计数作为判据，
  若真实事件连文本规则都没有，verify 返回 UNKNOWN 而不是 PASS。
- UNKNOWN：/sdcard 在 App 目标版本上的真实可写性（Android scoped storage/manage-external-storage 策略）。
- UNKNOWN：Android 启动成本；不得把 WSL/Windows 数值当 Android 结论。
