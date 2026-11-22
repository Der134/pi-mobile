# DS6-R1 设备工作流（App EngineService 通道）

> 本文只给 DS6/DS5 在**真机**上执行。DS2 未操作任何手机/平板；本目录脚本均未在设备上运行。
> 独立 Node CLI 探针（ds6_cli_probe.py）**不是** App/页面证据，单独列为 channel=standalone_cli_not_app。

## 0. 前置（DS5 填 EXPECTED.json）

- ds6/EXPECTED.template.json 复制为 EXPECTED.json，填 candidateApkPath/candidateApkSha256/candidateApkKind/candidateVersionName/candidateVersionCode/packageName/serial/engineCliSha256/libnodeSha256。
- 深度 App 通道只接受 **debug** 候选（packageName 以 .debug 结尾；release/recovery 只能做安装身份/启动 smoke，并单列）。
- 每次 stage 入口脚本都会**强制本轮 preflight**：拉取设备上已安装 base.apk 并哈希、比对 EXPECTED；对不上即 BLOCKED，不接受另跑的旧 preflight。

## 1. App 通道 13 工具矩阵（准备 → 执行 → 捕获 → 校验 → 清理）

1. 设备：安装 debug 候选、**停止引擎**、前台打开 PiPocket。
2. 准备（DS6 执行）：
   python ds6/ds6_app_runner.py --expect EXPECTED.json --out C:\ds6\run1 --report C:\ds6\run1\prepare.json --stage prepare
   - 在 /sdcard/Download/ds6-app-r1/<run-id>/workspace 创建受控项目（脚本创建、规范化、run-id/nonce 绑定、sample.initial.ts 提供初始字节）；
   - 把 fixture 扩展放到 App 私有 pihome/extensions/ds6-r1-faux.ts（**记录 pre-state 与 settings 哈希**，cleanup 必恢复）。
3. 在 App 里：设置 → 工作区 → 选 /sdcard/Download/ds6-app-r1/<run-id>；新建会话。fixture 自驱（约 2–4 分钟），**不点返回键、不切前台**。
4. 捕获（引擎保持运行，DS6 执行）：
   ... --stage capture —— 每 6 s 检查前台包名 + 截图尺寸 + uiautomator dump，并从 run-as 读本轮 device-events.jsonl；见到本轮 fixture_final 才停。
   - 本步拒绝 standalone CLI 引擎：它要求找到 **App 进程的子进程**（--mode rpc、uid=App、父 cmdline 含 app_process/包名），否则 BLOCKED。
5. 校验（纯离线，DS6 执行 ... --stage verify）：app-verify.json 必须 PASS。
   - 事件必须 run-id+nonce 命中、第一个事件是本轮 fixture_start+真实 pid、session_start/model_selected(ok)/13 工具语义/per-tool isError=false/replace 实际改字节/defer 不改字节/suppress 写入内联注释/restored 字节=初始/fixture_final 仅辅助；
   - UI dump 必须包含 13 个工具卡文本、无「执行失败」；
   - 另存 app-capture.json、shot-*.png、dump-*.xml 作为页面证据。
6. 清理（DS6 执行 ... --stage cleanup）：删受控工作区（规范化校验后 rm -rf）、删 fixture 扩展、复读 extensions 列表=pre-state、settings 哈希不变。

> App 内 13 工具若失败：先看 app-verify.json 的 matrix.checks；**不得**把 fixture 自报当证据，页面证据与事件证据都齐才 PASS。

## 2. 真实恢复路线验收（P1 核心：两份旧备份+无 dest 也能经 App 重置重装）

前提：先跑完 §1 建立健康基线；记下 ds6_lens_assets.py --mode snapshot-canaries 输出（用户 canary：settings/sessions/pi-lens state/extensions）。

1. 停止引擎；python ds6/ds6_lens_assets.py --expect EXPECTED.json --manifest lens-assets-manifest.json --mode corrupt（损坏 1 个 manifest 文件 + 删 LSP 入口；引擎运行中会被拒绝）。
2. App 点「启动引擎」→ 预期失败：资产校验失败，页面给出错误文案并进入 **crashed** 状态。
3. 点「重置引擎资产」——**这是 R1 修复的公开恢复路线**（crashed 状态下按钮可见可点）。
4. 点「启动引擎」→ 应成功（lens 重新安装 + 冻结引擎解包）。
5. python ds6/ds6_lens_assets.py ... --mode verify-repair：损坏/缺失文件恢复为 manifest 字节、1678 文件、native 链接指向 nativeLibraryDir。
6. ... --mode reset-check --canaries <§2 前快照>：assets 重装 PASS、marker=2、旧备份 0 残留、quarantine≥1、**用户 canary 全不变**。
7. 复跑 §1 矩阵，确认重置后 13 工具仍真实可用。

「两份 .pipocket-lens-assets-old-* 且无 dest」的原始 P1 现场，在 root 设备上可复现：停引擎 → run-as 手动造两个 old 目录并删 dest → 启动应失败且错误文案指向「重置引擎资产」→ 点重置 → 重新安装成功。**不要**用删除 git/工作区状态的方式伪造 fresh（见 §3）。

## 3. fresh-session（3 个真实新进程，同一受控项目/状态）

1. 同一 workspace 连续 3 次「新建会话 + 启动引擎」跑 fresh-faux.ts（stage=defer/observe/verify；CLI 通道用 ds6_cli_probe.py --stage cli-fresh，App 通道可复用 App 工作流但需分 3 轮捕获）。
2. 判据（verify_fresh）：pid/run-id 三个互不相同；A defer 不改字节；B 新进程仍能真实观测到 6133（defer 不跨会话）；B suppress 写入内联 pi-lens-ignore（字节改变）；C 新进程起始字节=B 结束字节（**状态没被删**）+ 抑制仍生效 + restored=初始。
3. 记录每轮 stateBefore/stateAfter（piHome 文件数/树哈希），证明没有靠删状态伪造 fresh。

## 4. 无设备负例（DS2 已跑，DS6 可复跑）

cd tests && python -X utf8 test_no_device_negatives.py —— 21 个用例：危险工作区（/、support root、pihome、别的包/run、..、空）零 rm/kill；空/占位哈希、debug≠formal、装错的 APK、旧 run/旧 fixture_final、全 isError、重复 callId、缺 session/restored、fresh 同 pid/无新会话/删状态、1679 含 marker 计数等全部被拒或 FAILED；正向控制通过。negative-results.json 为原文结果。
