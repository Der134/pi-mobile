# 交 DS6：公开 reset 与 13 工具矩阵设备步骤（来自 DS2-after-lead16）

**前置（必须同包）**：APK `pipocket-engine16-lead-debug.apk` sha256 `59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a`；包名 `com.pipocket.pipoc.lead.debug`；新建身份核对：安装前 `pm list packages | grep pipocket` 为空，前台包名断言 + 截图尺寸断言。禁止使用旧 debug 包或正式包数据。

## A. 公开 reset（引擎页“重置引擎资产”或等价真实公开入口）
1. force-stop 本包 → 复核无 node/引擎子进程、无业务请求 → 布置夹具（建议经 App 自身能力/调试入口，不要用 run-as 写；run-as 对 app_data_file 写会被 SELinux 拒绝）。
   夹具（相对 `/data/user/0/com.pipocket.pipoc.lead.debug/files`）：
   - `pipocket-lens-assets/broken.js`（内容 `corrupt`）
   - `.pipocket-lens-assets-old-111-1/left.txt`、`-old-222-1`、`-staging-333-1`（各 `residue:*`）
   - `pipocket-lens-bin/ast-grep` 普通文件（内容 `occupied`）
   - canary：`pihome/settings.json`=`{"userSetting":"canary-value"}`、`pihome/sessions/s1.jsonl`=`session-canary-line\n`、`pihome/extensions/local.ts`=`// user extension canary\n`、`pihome/pi-lens-state/state.bin`=`[1,2,3,4,5]`（记录四文件 SHA256）
2. 明确启动 App，再触发**公开 reset**（UI 的“重置引擎资产”按钮；不要直接找 LensAssets.reset）。
3. 断言（本轮在 Android 专用模拟器已实测通过，tablet 需重做）：
   - 最终仅保留 **1 个** `asset-quarantine-*`，且是最新的 lens 隔离：包含 `pipocket-lens-assets`（broken.js 在其中）、`pipocket-lens-bin`（含被占用的 ast-grep 普通文件）、以及 3 个隐藏的 old/staging 残留；引擎 pi/npm 的 quarantine 被裁掉。
   - canary 4 文件 SHA256 不变。
   - `.engine-assets-active.json` = assetVersion 16 / piVersion 1.5.0 / npmVersion 11.19.0；`pi-apk/dist/bundle/cli.js`=`e79626f2…`、`npm/bin/npm-cli.js`=`3ce7cba6…`。
   - `pipocket-lens-assets` 不存在（reset 只隔离、不重装 lens）。
4. 触发引擎启动（或 App 下次启动的 ensureLens）：`.installed` 应为 files=1678；bin 下 ast-grep/sg symlink → `<nativeLibraryDir>/libast_grep.so`；pi-lens dist/index.js=`49a69d87…`、tsserver.js=`e3ccfeec…`；canary 仍不变。
   - 本轮模拟器实测耗时：reset 约 3 分钟（arm64 转译、17k 文件重装）；lens ensure 约 40 秒；tablet 值 UNKNOWN，按实际资产量给足预算，不得缩减。
5. 缺文件修复：删除任一 lens 文件 → 再次确保（重启引擎/ensureLens）→ 文件恢复且哈希正确、`.installed.installedAt` 更新。

## B. 13 工具矩阵（必须真实引擎会话 + faux provider）
未完成项，DS6 需补：
1. 引擎真实启动成功（当前 App 显示“引擎未运行”；本轮一次 libnode.so 子进程出现后退出，原因 UNKNOWN）。
2. 用固定 faux provider（DS2-R2 `ds6/fixture/matrix-faux.ts` 等）触发 13 个真实工具：`pi_lens_activate_tools`, `ast_grep_search`, `ast_grep_replace`, `ast_grep_outline`, `lsp_navigation`, `lens_diagnostics`, `lens_diagnostic_mark`, `symbol_search`, `module_report`, `project_report`, `read_symbol`, `read_enclosing`, `effective_config`。
3. 每项必须记录：工具 schema（实际参数）、请求/响应帧、文件前后 SHA256、定义/诊断来源、LSP 确认（confirmed 文件数/块）、终态（成功/失败原文）；写操作仅限自产样本并恢复。
4. 必须真实复现：TS2322（真实 tsserver 确认）、defer、suppress、AST/WASM（web-tree-sitter 加载 + 语法 wasm）；`no_server`/未确认文件不得填 0 诊断或假通过。
5. 事件/卡语义用 DS2-R2 修复后的 `ds6_app_runner`（8 文件后像）验证，不要用普通 Text 冒充卡；nonce/owner/前台包/尺寸门必须保留。

## C. 运行形态与坑（本轮实测）
- 模拟器 API36 x86_64 跑 arm64 包需转译，pi/npm 重装 ~3 分钟；重装时 SystemUI 出现 “isn't responding” 对话框（不要点，属模拟器负载）。
- run-as 可读 App 数据，写 App 创建的目录被 SELinux 拒绝（`runas_app` → `app_data_file`）。需要写夹具时用 App 自身逻辑/调试通道（如 debug VM service evaluate），不要用 run-as 写。
- App 在安装引擎资产后曾出现引擎自动启动一次（libnode.so 子进程），退出原因未捕获；DS6 需先 force-stop 再布置夹具、明确启动，避免冷启动歧义（原规则仍适用）。
