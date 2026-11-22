# DS6 阶段A：平板采集可达性与旧身份核验（2026-11-06）

**结论（FACT 事实）**：本轮完成环境、唯一源码输入、旧身份 APK、DS3-R3b 51 文件脚本树、Phase B 取证模板与逐项检查表；**阶段A 的核心目标「真实 UI 采集链可达」未取得证据**，原因不是采集工具或 App 语义代码，而是**目标平板本轮不在线**：3 次实时采样（间隔 8 秒）中 `02888C1205441540` 均未出现，宿主也没有任何 ADB USB 接口。按派发要求「采集不可达停对应业务而继续独立离线工作」，未做任何设备输入、安装、点击、发送或系统设置修改。手机条件仍为 **UNKNOWN**。

依据：`checks/DEVICE-STATE.json`、`checks/SOURCE-VERIFY.json`、`checks/APK-OLD-IDENTITY.json`、`checks/LAYOUT-ANALYSIS.json`、`checks/SCRIPTS-AUDIT.json`、`checks/UI-COLLECTION-DIAGNOSIS.json`、`logs/`、`OPERATIONS.jsonl`。

## 1. 环境与任务根（FACT 事实）

| 项 | 值 | 来源 |
|---|---|---|
| 入口 | `D:\PiAndroidDispatch\pi-1.5-ds5-ds6-prep-20261106\Run-DS6.cmd`（调用 AGENTS §5.8 的 `Use-ProjectTemp.cmd`） | `checks/ENV-VERIFY` 见下 |
| TEMP/TMP/TMPDIR | `D:\PiAndroidTemp\temp`（当前进程、Python/Node/pwsh 子进程、`tempfile.gettempdir()` 全部一致） | `Verify-Environment.py` 输出 `status: PASS`；`logs/env-verify.stdout.txt` |
| 任务根 | `D:\PiAndroidTemp\workspaces\DS6-20261106-151803-0lyh5e`（唯一、含 nonce；未触碰 DS2×3、DS5×1 的既有目录） | `INPUTS.json` `taskRoot` |
| 操作记录 | 每条脚本执行含完整 argv/cwd/起止时间/退出码/原始日志路径与 sha256 | `OPERATIONS.jsonl` |

**FACT 事实｜环境曾受阻并被用户解除**：开工时本会话沙箱为 workspace-write，`D:\PiAndroidTemp` 与 `F:\workspace\pi-mobile\docs\**` 均被拒写；`docs\pi-1.5-handoff` 目录属主是外部身份 `Deviousness\CodexSandboxOffline` 且当前用户缺 `WRITE_DAC`，官方 ACL 修复脚本返回 `REPAIR_REFUSED`（未做任何修改，报告与撤销材料在 `F:\workspace\pi-mobile\.ds6-acl-20261106\`）。用户把会话切到完全权限后，两处均恢复可写，随后全部证据按 D 盘规则产出。原始失败记录保留在 `OPERATIONS.jsonl`（`ENV-VERIFY-FIRST-ATTEMPT`、`ACL-REPAIR-ATTEMPT`）。

## 2. 设备可见性（FACT 事实）

- `adb devices -l` 三次采样（15:19 起，间隔 8 秒）输出逐字节相同（stdout md5 `3b2765aabc0f412e4822530a195bb556`）：只有 `emulator-5608`（AVD `ds2r4`，DS2 worker 的专用模拟器，`-no-window`）。
- 目标平板 `02888C1205441540` **三次都不在**；`Get-PnpDevice` 中没有 Android/ADB USB 接口 ⇒ 连物理连接都不成立，不是 adb 授权问题。
- `adb mdns services` 只有该模拟器；未重启共享 ADB、未向模拟器发任何设备命令、未改任何系统设置。
- **INFERENCE 推断**：平板本轮处于物理断开/未开机/未接 USB 的任一状态；按派发「不能由一次 ADB 失败判整机离线」，本结论建立在 3 次采样 + USB 接口事实之上，仍不推断「平板损坏」或「永不返回」。
- **UNKNOWN 未知**：平板本轮的 Android 版本、前台包名、方向与截图实际尺寸、以及 §3 未决的显示/无障碍状态，都必须等设备重新可见才能判定（缺证据项与补证人见 `OPEN-ITEMS.json`）。

## 3. 唯一共同源码输入（FACT 事实，PASS）

| 检查 | 结果 |
|---|---|
| `candidate-source.zip` 字节/sha256 | 427,334,154 B / `7deca59b…349659`，**两值均与 FIXED-INPUTS 相同** |
| ZIP 完整性 / 成员安全 | `testzip=OK`；622 个文件成员；**无绝对路径、无 `..`、无符号链接成员** |
| 解包 | 622/622 文件解到任务根 `src/`，磁盘 622（无丢失） |
| `app/assets/engine/pi.tgz` | `0b38ddf1…b3c505` **match** |
| `app/assets/engine/npm.tgz` | `cb7359b4…52866` **match** |
| `app/assets/engine/engine_manifest.json` | `31dfc95e…9752a2` **match**；实际解析 `{"assetVersion":16,"piVersion":"1.5.0"}` |
| 机器本地文件 | 源码内 `local.properties` 数量 = **0**（与「3 个机器本地文件按构建隔离规则省略」一致，构建时须按本机 SDK 重建） |
| 双仓 HEAD/status | 已记录在 `checks/SOURCE-VERIFY.json` 与 `INPUTS.json`（只读，未提交、未改共享仓库） |

**FACT 事实｜口径说明**：`npm/` 与 `npm/pipocket-extensions/` 的 2406/17286 成员存在于 **npm.tgz 归档内**，不是源码 zip 的散文件；本报告不把源码 zip 层面的 0 计数误读为缺失。资产 15 未被安装、未被当作基线；`C3/fixed-npm.tgz` 未当作 npm CLI。

## 4. 旧身份 APK 核验（FACT 事实，PASS）

对象：`FINAL16/pipocket-engine16-lead-debug.apk`（仅作采集探针的**旧身份**，不是最终 SKU）。

| 检查 | 结果 |
|---|---|
| 字节 / sha256 | 192,885,617 B / `59617510…34555a`，与 FIXED-INPUTS 相同 |
| ZIP 完整性 | `testzip=OK` |
| badging | `package='com.pipocket.pipoc.lead.debug'`、`versionCode='253'`、`versionName='1.4.4-debug'`、`native-code='arm64-v8a'`、minSdk 24 / targetSdk 36 |
| 签名 | apksigner v2 通过，1 个 signer，debug 证书 `CN=Android Debug`；cert SHA-256 `b6cde0ba…e7ffc3` |
| APK 内引擎资产 | `pi.tgz`/`npm.tgz`/`engine_manifest.json`/`lens-assets.tgz`/`lens-assets-manifest.json` **与解包源码逐字节相同**；manifest 实为 16/1.5.0 |
| 原生库 | 仅 `arm64-v8a`；`libnode.so`、`libast_grep.so` 存在；`libast_grep.so` = `ea4964fa…62235def` 匹配 |
| 上轮设备回拉件 | `FINAL16/tablet/installed-base.apk` re-hash 与本 APK 相同（三处一致链：构建产物/交付/上轮回读） |

**`versionName` 口径更正（FACT 事实）**：实际 badging 是 `1.4.4-debug`，而 `FINAL16/APK.json` 记录的是 `1.4.4`（pubspec 值，非 badging 值）。身份不受影响（sha256 一致），但后续冻结清单若引用 `versionName`，应以 badging 的 `1.4.4-debug` 为准或显式说明取的是 pubspec 值。
**设备半边（BLOCKED）**：`pm path` 回拉 `base.apk` 与本 APK 同哈希、安装前包不存在等设备侧事实，本轮无法取得（平板不在线），不得以归档回拉件代替。

## 5. 真实 UI 采集链：分层诊断（详见 `checks/UI-COLLECTION-DIAGNOSIS.json`）

**FACT 事实**：6 份归档 dump（含 2 次真实 AndroidCLI 运行）结构一致：PiPocket 窗口全屏 `[0,0][3200,2136]`、`active/focused=true`，但**窗口内只有 4 个装饰层节点**（FrameLayout×3 + LinearLayout，`android:id/content`），加上另一个 50×10 的 `窗口控制器` 窗口共 **5 个节点**；没有 FlutterView、没有 `android.widget.EditText` composer、没有 `发送` 按钮、没有任何导航语义节点。这正是被 `layout.py:108-109`（阈值 8）拒绝的原因（归档 `preparation-latch.json` 原文：`application window has too few nodes (5)`）。

**FACT 事实**：工具侧工作正常——同一次 dump 里系统状态栏有 38 个真实无障碍节点（含中文 content-desc）；App 侧也确实写了语义（`ui/chat.dart:683-685` `工具 …`、`ui/chat.dart:1091` `Semantics(label:'发送')`），且是标准 `FlutterActivity`；VM 读取 `SemanticsBinding._semanticsEnabled` 在 `ensureSemantics` 前后都是 `true`。

**UNKNOWN 未知（关键层）**：归档中**没有任何** `dumpsys accessibility`、`accessibility_enabled`、`wm size`、`dumpsys window displays`/windowingMode、或原生 `uiautomator dump` XML 的原始输出，因此 5 节点缺口**不能归因到单一原因**。派发正文提到「native uiautomator dump 曾无 XML」，但该说法没有对应原始日志，本报告按派发原文引用、不当作已复核事实。

**INFERENCE 推断｜排序假设与判别方法**（每条都写明反证条件）：
1. **工具路径**：AndroidCLI `layout` 在该 Android 16 平板只返回 View 树/部分无障碍节点，而手机导出的是完整虚拟节点树 → 同一 nonce 下用 `uiautomator dump` 原始 XML 与 `layout` JSON 对比。
2. **无障碍桥未挂上**：Flutter 的 Android `AccessibilityBridge` 未创建/未暴露（如 attach 时系统未报告无障碍开启）→ 只读观测 `dumpsys accessibility`、`settings get secure accessibility_enabled`；**不修改系统无障碍设置**。
3. **桌面/窗口化模式**：dump 里那个 50×10「窗口控制器」提示系统可能处于窗口化/桌面式排布，App 虚拟内容未挂到被枚举的显示 → 读 `wm size`、`dumpsys window displays`、`windowingMode`，并与截图真实尺寸对照。
4. **App 自身屏蔽语义**：概率低（代码里有显式 `Semantics` 标签、无 `ExcludeSemantics`、入口是标准 `FlutterActivity`），用 Dart VM 读 `SemanticsOwner` 节点数即可反证。

**最小下一步（同一轮可执行，见 `templates/collect-preflight.py`）**：平板可见后按序只读采集 ①`wm size`/`window displays`/`activity activities`/`dumpsys accessibility`/`accessibility_enabled` ②原生 `uiautomator dump`→`cat` 原始 XML ③AndroidCLI `layout` ④Dart VM 读 `SemanticsOwner` ⑤真实尺寸截图 + sha256 并**实际目视**；只有 dump 同时出现 ≥8 个 App 节点且含锚点（composer EditText / `发送` / ≥2 个导航标签），才允许进入 `/probe-state` 新 nonce 往返。**不得**降节点门、不得用目测坐标、不得用 VM 直接触发业务、禁用系统 BACK。

## 6. DS3-R3b 51 文件脚本树审计（FACT 事实，PASS + 1 项发现）

- `accepted-scripts/` 实际 **51 个文件，逐文件 sha256 与 `SCRIPT-IDENTITIES.json` 的 51 条完全一致（raw bytes，51/51）**；fixtures `faux-server-r2.mjs` = `931d38f6…2652d`（与 `accepted-fixtures/` 副本一致）；已按字节复制到我方任务根 `input/accepted-scripts`（51/51 逐字节相同）。
- **FACT 事实｜发现**：该树内自带的 `SHA256.json`（42 行）与 `SCRIPT-IDENTITIES.json` 在 **6 个路径**上不一致：`tools/ds3r1/{cases,device,expectations,fakeworld,layout,session_probe}.py`；实测这 6 个文件的真实字节**等于 SCRIPT-IDENTITIES**、**不等于**自带的旧清单 ⇒ 内置清单是 R3 补丁前的旧后像，**不可作为权威**；以 `SCRIPT-IDENTITIES.json` 的逐文件哈希为准。未修改任何已接收字节。
- **UNKNOWN 未知**：`scriptTreeSha256=c46e7190…` 与 `authorTestsTreeSha256=f1132e05…` 的树哈希构造方式未能复现（试了 path:sha 行、NUL 拼接、canonical JSON、indent-2 JSON、按序拼接文件字节 5 种候选均不匹配）。逐文件哈希已足够绑定本批脚本；树哈希算法需 leader/DS3 补说明。
- **静态审计（FACT 事实，作为 Phase B 执行前必改项）**：无 `pm uninstall`/`remove-all`/真实凭证/外部网络调用；`keyevent 4` 只出现在「禁止系统返回键」的检查器源码里；唯一 `rmtree` 在 `cleanup-temp.py`，带 `%TEMP%` 下 + `pipocket-ds3r1-` 前缀双重闸门。但有 **14 处硬编码 `F:/workspace/…`** 与 **6 处 `C:\Users\…\Temp`/`%TEMP%`** 引用（`append-ops.py`、`build-evidence.py`、`check-pre-patch-reds.py`、`check-timestamp-binding.py`、`cleanup-temp.py`、`run-ds3r2-checks.ps1`），以及样例里的**手机 serial** `3B1647011PA00000`。Phase B 执行前必须复制到我方 D 树后逐项改路径、单列差异，禁止直接跑（否则会写到别人的已封存目录）。
- `device-config-r2.sample.json` 已核：R2 键齐（`disconnectSettleSeconds/stablePolls/backgroundSettleSeconds/resumeUiSeconds/processPollSeconds/pauseReobserveSeconds`），`largeTimeoutSeconds=240` 保留；平板需填 `02888C1205441540`、`[[3200,2136],[2136,3200]]`、自有包名与冻结 APK sha。

## 7. Phase B 取证模板与检查表（交付件）

- `templates/PHASE-B-EVIDENCE-TEMPLATE.json`：每行固定字段 = 最终 source/APK/assets/证书/ABI + 设备与前台包名 + 真实会话 path/sha256/leaf/toolCallIds + 两条服务端请求行（serial/mode/followup/deliberateDisconnect/responseEndsDone/responseBytes/responseSha256，**不存正文**）+ 截图（真实尺寸、sha256、目视时间、绑定）+ XML dump + 进程身份 + 资源单位与采样 + status.json（或「不适用+原因」）+ 结果 + 失败/UNKNOWN 关闭条件；**手机与平板分列，缺手机保持 UNKNOWN**。
- `templates/PHASE-B-ROWS.md`：DS1/DS2/DS3/DS4/DS6 行的具体取值清单（13 工具、LSP 四态、512000 large 三卡、六包 consumers、schema 边界等），保持原 134 行编号/owner 不变。
- `checks/DS3-R3B-CHECKLIST.json`：R3b 硬门 8 条 + `case-c`（**永不可 PASS**，`OPEN_EARLY_TRUNCATION`）、`case-c-tools`（唯一可 PASS 的断流子场景，含真实两请求合同 4 条）、`case-d`（D5–D11，含 persisted-send 领养边界）、`case-e`（E5–E7，旧 PID 显式查询）逐项命令、判据、必交产物；旧 R1b/R2 C/D/E 明确停用。

## 8. 本轮未做 / 阻断（FACT 事实）

- 未安装任何包、未 force-stop、未点击/输入/发送、未 run-as、未做端口转发、未改 IME 或系统无障碍设置、未读用户 `auth.json`/真实凭证、未真实付费、未 OAuth。
- 未构建新 APK（无平板，构建身份无对象；且最终身份须等 DS5 冻结 + leader 接收）。
- `/probe-state` 新 nonce 往返、空自有会话、工作区 `/cd` 真实 cwd、Phase B 全部设备场景：**BLOCKED（无平板）**。
- 正式包/旧 debug 包一律未触碰（本轮无法读取设备安装状态，因此「未覆盖」是按未执行设备命令的事实，不是实测结论）。

## 9. 清理与自检（FACT 事实）

- 本轮无设备侧产物，无需设备清理；未创建端口/转发/远端目录。
- 本任务 D 根（含解包源码、日志、证据）在交付双读完成后按精确绝对路径清理并复读不存在；耐久副本全部在 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16/`（非 TEMP 链接）。
- 交付哈希：`SHA256.json`（不自包含，逐文件双读一致）。
- 只读依赖（FIXED-INPUTS 的 5 个文件）本轮复核结果见 `checks/INPUT-IDENTITIES.json`（全部 match / 否则逐条列出）。

## 10. UNKNOWN 与补证责任

| 项 | 缺什么证据 | 补证者 |
|---|---|---|
| 平板可见性与设备身份 | 平板接入后的 `adb devices` 精确 serial、`mCurrentFocus` 精确包名、截图真实尺寸 | DS6（设备条件具备时） |
| 采集 5 节点根因 | `dumpsys accessibility`/`accessibility_enabled`/`wm size`/`windowingMode`、原生 uiautomator XML、Dart `SemanticsOwner` 节点数 | DS6 |
| `/probe-state` 往返/空会话/cwd | 采集可达后同一轮设备原始响应 | DS6 |
| Phase B 同包验收 | DS5 最终冻结 + leader 接收后的同一身份 | DS5/leader/DS6 |
| 手机矩阵 | 手机当轮可用条件 | DS6（手机条件恢复后） |
| 正式覆盖/恢复配对 | leader 审核的同签名高版本恢复对 | DS5/leader，DS6 执行 |
| 树哈希算法 c46e7190/f1132e05 | 构造说明或生成脚本 | leader/DS3 |
| `FINAL16/APK.json` versionName 口径 | 冻结清单中显式标注 badging vs pubspec | leader |

## 11. 复盘（INFERENCE 推断｜建议，不改长期记忆）

1. **环境权限是这类设备任务的头号误工点**：`docs/**` 被外部 Codex 沙箱改过属主/ACL、D 盘在沙箱外，导致开工 15 分钟内两处写全拒。建议派发前把「交付目录可写 + D 盘可写」纳入 ENTRY 前置校验（本轮已把 `Verify-Environment.py` 之外的两处探针写入 `OPERATIONS.jsonl`）。
2. **归档 dump 必须带可判别的窗口/显示事实**：本轮 6 份 dump 都缺 `wm size`/`windowingMode`/`accessibility_enabled`，导致根因只能停在假设层。下一轮 collector 已把这几项做成固定首段。
3. **自带清单与封存清单会分叉**：R3 工具补丁后未重生成树内 `SHA256.json`，6 个路径失真。建议未来把「清单必须由补丁后像重新生成」写进交付校验。
4. **`versionName` 取 badging 而非 pubspec**：`1.4.4-debug` vs `1.4.4` 的差异应在冻结清单统一口径。
