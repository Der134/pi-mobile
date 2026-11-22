# DS2-after-lead16-R2 报告：审查更正、CLI 发现根因与语法/许可闭包

Worker: DS2。输出目录：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R2/`。
环境：经 `D:\PiAndroidDispatch\pi-1.5-r1-review-20261106\Run-DS2.cmd` 进入；TEMP=D:/PiAndroidTemp/temp；自有工作树 `D:/PiAndroidTemp/workspaces/DS2-20261106-104828-r2nl4re`；自有独占模拟器 ds2r2（emulator-5602，API36 x86_64，4GB guest）。
模型：deepseek-v4.1-flash（运行时声明，未独立验证）；思考开启；档位 UNKNOWN（无选择器，不虚构 high）。
未触碰实体平板/手机；未用真实供应商；未读用户凭证；未提交、未发布、未改共享 App 或产品代码。

## 0. 本轮先做的更正（审核项 1）

**FACT**：`DS2-SUMMARY-CORRECTION.json`（sha `3ccd861f…`）的三处更正已应用到派生汇总 `checks/MATRIX-SUMMARY-R2-CORRECTED.json`，**原始 raw 未改**：
- callId 6/16/18：`blockingCount 1→2`、`advisoryCount 1→0`、`blockingRules=["typescript:2322","typescript:6133"]`、`advisoryRules=[]`（依据原始 details：`totalBlocking=2 totalErrors=2 totalWarnings=0 totalAdvisories=0`）。
- 结果口径：**13 次调用中 8 个工具至少成功一次**（effective_config, lens_diagnostic_mark, lens_diagnostics, lsp_navigation, module_report, pi_lens_activate_tools, read_enclosing, read_symbol），**5 个只有错误**（ast_grep_outline, ast_grep_replace, ast_grep_search, project_report, symbol_search）。调用≠成功。
- `lsp_navigation`（callId 5）原始 details 为 `failureKind=fallback_success`，正文注明 `served from documentSymbol fallback due to empty primary result` ⇒ **不得报告为原 definition 请求成功**，只能作为受限 fallback 记录。

**FACT**：R1 的 `CHANGED_FILES.json` 只写了排除清单自身，实际还排除 `checks/POST-SEAL-VERIFY.json`；本轮按实际 scope 更正（见 `CHANGED_FILES.json` 的 `manifestExclusions`）。

## 1. AST/CLI 发现层：根因（审核项 2）

**FACT（可复现红例）**：在自有模拟器、固定 APK、真实引擎环境下，以**裸名**执行安装后的 ast-grep：
```
$ export PATH=<support>/pipocket-lens-bin:$PATH; ast-grep --version
Error running /data/user/0/com.pipocket.pipoc.lead.debug/files/pipocket-lens-bin/ast-grep:
  Unable to get realpath of ast-grep      (exit=255)
```
**FACT（同判据绿例）**：同一文件、同一 UID，用**带路径分隔符**的形式执行：`../pipocket-lens-bin/ast-grep --version` → `ast-grep 0.51.0`（exit 0，0.26 s）。

**FACT（回源发现链）**：pi-lens `dist/index.js` 的 `SgRunner` 只按以下顺序解析 ast-grep：① 项目可信时 `ast-grep`/`sg`（PATH 裸名）→ ② `npx --no --package @ast-grep/cli -- ast-grep` → ③ `findGlobalBinary()`（只扫 npm/pnpm/yarn/bun 全局 bin，Android 上不存在）→ ④ `probePlatformPackageBinary()`（只支持 linux/darwin/win32，android 直接返回 undefined）。执行期 `cmd = sgPath || "ast-grep"`，一旦 ①③④ 全失败即报 `ast-grep CLI not found. Install: npm i -D @ast-grep/cli`。

**INFERENCE｜根因**：ast-grep 0.51.0 在 Android 上以裸 argv[0] 启动时无法自解析 realpath，因此 pi-lens 唯一可用候选（PATH 裸名）必然失败；不是“没装/没执行权限/ABI 不符”，也不是 workspace 权限问题——绝对路径执行同一二进制完全正常。

**FACT（能力本身是绿的，红的是调用层）**（`checks/AST-CLI-RED-GREEN.json`）：
- `run --pattern "alpha($$$ARGS)" --lang ts sample.ts --json` → 真实 AST 节点（line 5, col 20-29，metaVariables.ARGS=`41`）；
- `--rewrite alphaRenamed($$$ARGS)`（预览）→ 输出 diff，文件 sha 不变 `6217d4fc…`；
- `-U`（真实写入）→ `Applied 1 changes`，sha `6217d4fc…→464fdd6c…`，`grep -c alphaRenamed = 1`；
- 恢复 → `cp sample.initial.ts sample.ts` 后 sha 回到 `6217d4fc…`，与 initial 逐字节一致。
（`ast_grep_outline` 的函数型 pattern 在样本上返回 `[]`，按原样记录，未据以宣称 outline 通过。）

**INFERENCE｜最小修复方向（本轮不擅自改产品/资产）**：必须让 pi-lens 用**绝对路径**调用该二进制。可行路径只有两条：(a) 把 ast-grep 放进 pi-lens 受管工具目录（`PIPOCKET_LENS_TOOLS_DIR=<support>/tools`）使解析链返回绝对路径 —— 会改变 `lens-assets.tgz` 字节并需重冻结与 `assetVersion>16`（DS5 分配）；(b) 上游 pi-lens 增加显式二进制路径环境变量 —— 属第三方改动。DS2 只交根因、红绿证据与需求清单。

## 2. 工作区链路（审核项 3）

**FACT**：工作区控件在**引擎页**（`ui/engine_page.dart:1142/1188`，`更换工作区…` → `dir_picker`）；`/cd` 本地命令走同一条 `SessionManager.enterWorkspace → saveWorkspace(setCurrentPath + cwdOverride) → 重启引擎` 链（`session_manager.dart:823/250/470-471`；AGENTS §5.1 禁止漂移）。
**FACT（本轮实测）**：Run A 通过聊天输入框发送 `/cd /storage/emulated/0/Android/data/<pkg>/files/ds2r2-project` 后，引擎仍以 `cwd=/data/user/0/<pkg>/files` 启动（引擎日志首行原文），即该次 /cd 未生效；随后单独的链路验证结果见 `checks/CD-VERIFY.json`，以该文件为准。
**UNKNOWN**：`symbol_search`（home 目录被安全门拒绝）与 `project_report`（无 review graph）仍无项目工作区下的终态证据；补证条件见 OPEN-ITEMS。

## 3. 动态激活与最终恢复（审核项 4）

**FACT（R1 原始证据，未改）**：未预激活时 `pi_lens_activate_tools` 的 tool_result 之后没有后续 turn：`checks/DEVICE-EVENTS-RUN5-STALL.jsonl` 只有 fixture_start/session_start/model_selected/1×tool_result，无 `phase_end`；`checks/PI-SESSION-RUN5-STALL.jsonl` 以该 toolResult 结束。
**FACT**：R1 的 `session_start` 预激活（`pi.setActiveTools`）只是**规避**，不能证明运行中惰性激活可用；本轮不据此宣称通过。
**UNKNOWN**：mid-run 激活后 loop 未恢复的根因、以及 `settled/restored/fixture_final` 缺失，本轮**未完成定位**。所需证据：开启 `diagCompactFrames` 后复跑未预激活夹具，抓 `[diag ←]` 失败帧 / message_end error 原文，并对中止/异常路径验证 finally 恢复。OPEN-ITEMS `MIDRUN-ACTIVATION`。

## 4. 堆与资源（审核项 5）

**FACT（保留红例）**：默认堆下加载 pi-lens 4.4.8 真实崩溃：`FATAL ERROR: Ineffective mark-compacts near heap limit Allocation failed - JavaScript heap out of memory`（606 MB 老生代；R1 `checks/ANDROID-MATRIX-RUN1-OOM.json`）。
**FACT**：本轮以 `NODE_OPTIONS=--max-old-space-size=1536` + 4GB guest 作为**定位条件**复跑；引擎进程环境实测包含该值（`checks/DEVICE-STATE-AFTER-RUN-A.json`）。
**INFERENCE｜不宣称**：1536 MB + 4 GB 模拟器不证明手机/平板默认稳定，也不应把大堆无条件套给所有设备。
**INFERENCE｜最小 App 局部策略（建议，未实施）**：仅在**启动引擎子进程**时注入 `NODE_OPTIONS=--max-old-space-size=<derived>`，取值按 `ActivityManager.getMemoryClass()`/设备总内存分档（≥6GB→1536，4GB→1024，低内存维持默认并显式降级提示）；不做全局设置、不影响其他进程；需 DS5/DS6 在冷启动、六包加载与资源回归下验证。

## 5. 最终夹具归档（审核项 6）

**FACT**：R1 上机夹具 11,755 B / `8ea6f4c5…`。旧任务根仍在（删除被拒），已**只读**取回：磁盘副本 11,971 B（216 个 CRLF），CRLF→LF 归一后 11,755 B / `8ea6f4c5…`，与上机 sha 精确一致。归档 `patches/matrix-faux-r1-adapted.ts`，diff `patches/matrix-faux-r1.diff`：仅新增 11 行 `session_start` 预激活，**未删除/放宽任何阶段、断言或工具名**。详见 `docs/FIXTURE-DIFF-R2.md`、`checks/FIXTURE-RETRIEVAL.json`。

## 6. 语法与许可（审核项 7）

**FACT**：固定 lens 资产分发 18 个 wasm，全部与 `pi-lens/scripts/grammars.lock.json` 一致（`lockAllMatch=true`）：pi-lens 核心 12（10 个 tree-sitter-wasms 构建 + bash/yaml 两个 override）、web-tree-sitter 语法 c/cpp 2、运行时 3、vendored cue 1。
**FACT**：`tree-sitter-wasms@0.1.13` 的 npm 发布提交为 `3e88dc9e…`（registry gitHead），该提交仓库含 `pnpm-lock.yaml`（sha `8c99adcd…`）⇒ **逐语法精确上游版本已解出（17/18）**：bash 0.20.5、css 0.20.0、go 0.20.0、html 0.20.4、java 0.20.2、javascript 0.20.4、json 0.20.2、python 0.21.0、rust 0.20.4、tsx/typescript 0.20.5、yaml 0.5.0（构建）+ 运行时 override 0.7.1、c 0.20.8、cpp 0.20.5；cue 以 commit `dd7b90e0…` 固定。
**FACT**：13 个分发路径缺 per-grammar notice（10 个 tree-sitter-wasms 核心 + c/cpp + cue；bash/yaml 与运行时已有，共 5 个有）。13 份上游许可证文本已按精确版本/提交从官方源取回并归档 `docs/notices/`，sha256 见 `checks/LICENSE-TEXTS-R2.json`。
**INFERENCE**：这是**打包/NOTICE 缺口**，不是“许可未知”：代码为 MIT/Unlicense，文本已可取到并可比对。是否把 notice 加入冻结资产（并因此重冻结 assetVersion）由 leader/DS5 决定。
**UNKNOWN**：整包非 lens 成员（Flutter engine、libnode、bash/ICU/字体、Dart/AndroidX）不在本轮范围，归 DS5。

## 7. 未关闭项（不掩盖）

- `MIDRUN-ACTIVATION`：运行中惰性激活后 loop 未恢复 + 缺 settled/restored/fixture_final（本轮未定位）。
- `SYMBOL-HOME-GATE` / `PROJECT-REPORT-GRAPH`：项目工作区下的索引与 review graph 终态未取得。
- `ASTGREP-DISCOVERY-FIX`：根因已定，但让 pi-lens 用绝对路径需资产重冻结或上游改动。
- `DEFAULT-HEAP`：默认堆 OOM 红例保留；App 局部策略仅为建议，未实施、未在手机/平板验证。
- `ANDROID-RESET-READBACK`：本轮未重做公开 reset 的隐藏项/installedAt 原始回读。
- 实体平板/手机：按合同不碰，归 DS6。

## 8. 交付与清理

`REPORT.md`、`INPUTS.json`、`CHANGED_FILES.json`、`OPERATIONS.jsonl`、`checks/`、`docs/`（含 notices）、`patches/`、`logs/`、`SHA256.json`（自身排除，另排除 `checks/POST-SEAL-VERIFY.json`）。无产品补丁、无测试补丁；共享仓未改未提交。自有 debug 包与模拟器在本轮结束后清理（`checks/CLEANUP.json`）；D 工作树删除如再被拒，按合同记录并停止。

## 9. Run A 新增实测（本轮设备侧，FACT）

**FACT**：原始（未预激活）夹具放入 `pihome/extensions` 后，引擎启动并在 session_start 时加载扩展，但夹具按自身绑定门拒绝写事件并 `process.exit(3)`：引擎日志原文 `DS6 run id/nonce missing (env or /data/data/<pkg>/files/run-id.txt); refusing to write unbound events` → `════ 引擎退出：异常退出 code=3 ════`，App 随后自动重启引擎（03:01/03:03/03:04 三轮）。这说明扩展装载链正常，而夹具要求 `run-id.txt` 必须位于引擎 cwd。
**FACT**：`/cd /storage/emulated/0/Android/data/<pkg>/files/ds2r2-project` 已进入 `SessionManager.enterWorkspace`，UI 回显 `正在进入工作区：…` 后返回 `✘ 没能进入该工作区：目录不存在`（`checks/CD-VERIFY.json`）；`shared_prefs` 无 workspace 记录，引擎 cwd 未变。即**链路可达但该路径校验未通过**，不是“按钮不存在”。
**INFERENCE**：项目工作区实验应先通过引擎页 `更换工作区…`（`dir_picker` 只在 App 专属工作区根内选择）建立合法工作区，再把 `run-id.txt`/样本放进该 cwd；本轮未完成，`SYMBOL-HOME-GATE`/`PROJECT-REPORT-GRAPH` 保持 OPEN。
