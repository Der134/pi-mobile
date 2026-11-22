# DS6 交接：lens Android 实测脚本与夹具（DS2 → DS6）

**FACT**：本目录只交脚本、夹具与参数模板，**未在手机/平板上执行任何操作**（DS2 无设备权限；本轮 adb 设备表仅被动列出平板，未输入/未安装/未切前台）。

## 0. 前置与硬约束（来自 AGENTS §5.3、COMMON 第 10–13 条、DS6 提示词）

1. **一次只操作一台设备**：先手机（`3B1647011PA00000`）后平板（`02888C1205441540`），每台用 `--serial` 显式绑定；同接时所有 adb 命令必须带 `-s`。
2. **每阶段先过前台安全门**（`ds6_preflight.py`）：断言 `mCurrentFocus` 含目标包名、截图实际像素尺寸与 `wm size` 一致、目标包已装且 APK 哈希 == `EXPECTED.json.candidateApkSha256`；不满足即 **FAIL 退出，零输入**。
3. **禁用系统 BACK**（`input keyevent 4` 及同义调用）；页间切换走应用内导航；需要干净状态用 `am force-stop <pkg>` 再拉起。
4. **输入框**：composer 是 `android.widget.EditText`，无 text/content-desc，只有 hint；按 class/hint 定位，或使用标定坐标（横 `(1735,1970)` / 竖 `(1163,3017)`）。`input text` 空格写 `%s`。
5. **测试写入用户可见配置/扩展/转发/测试包必须同轮清除并复读空态**；本脚本使用 **独立工作区 + 独立 `C2_MATRIX_ROOT`**，不写用户 `.pi`、不改用户 settings（脚本会前后比对 settings 字节，必须在夹具工作区里）。
6. **不把 no_server / 未确认 diagnostics / 工具注册数当通过**：每个工具必须有真实返回与可检验结构；失败如实记 UNKNOWN/FAIL。
7. **包身份分开**：debug 包（可 `run-as` 取文件）与正式/恢复包（不可 run-as）分别记录；正式包只能用 App 内「引擎日志/诊断导出」通道，且不得把 debug 证据挪到正式包。
8. **本轮只有固定 lens 4.4.8 + Android arm64**；模拟器 x86_64（ARM 转译）与真机结果分开写，不可互代。

## 1. 输入绑定

`EXPECTED.template.json` 是 DS5 构建冻结候选后要填的期望哈希模板。**任一 `null` 字段会让脚本拒绝执行**（fail-closed，避免拿旧 APK 证据冒充新候选）。

必填：

| 字段 | 含义 | 来源 |
|---|---|---|
| `candidateApkSha256` | 被测 APK 文件 sha256 | DS5 构建产物 |
| `candidateApkKind` | `debug` / `release` / `recovery` | DS5 |
| `assetTgzSha256` | `app/assets/engine/lens-assets.tgz` | 应为 `de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563`（DS2 审计值） |
| `assetManifestSha256` | `lens-assets-manifest.json` | `7ce8cf6a28937bf234072e6aa60285c737a1416c9f650311189100afd11d485c` |
| `nativeLibSha256` | `libast_grep.so`（APK 内） | `ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def` |
| `lensBundleFiles` | 托管树文件数 | `1678`（不含 `.installed`） |
| `lensVersion` / `piLensVersion` | manifest | `2` / `4.4.8` |
| `engineCliSha256` | 最终 pi.tgz 内 `dist/bundle/cli.js` | DS5 重打 asset 后填 |
| `libnodeSha256` | APK 内 `libnode.so` | 构建产物 |
| `fixtureWorkspace` | 设备上独立工作区绝对路径 | 脚本创建（`/sdcard/...` 或 app 私有目录） |

## 2. 脚本

### `ds6_preflight.py`（每台设备、每阶段先跑）

```
python ds6_preflight.py --serial <serial> --package <pkg> --apk pipocket-candidate.apk --expect EXPECTED.json --phase matrix
```

断言并输出 JSON：设备身份（`ro.serialno`、AVD 名若模拟器）、`pm path`、APK 哈希、前台包名、`wm size` vs 截图 PNG 实际尺寸、屏幕方向、`settings get global animator` 不动。任一不符 exit 3。

### `ds6_lens_assets.py`（资产身份 / 修复 / 链接 / 超时清理）

```
python ds6_lens_assets.py --serial <s> --package <pkg> --expect EXPECTED.json --workdir ./out/assets --mode inspect
python ds6_lens_assets.py ... --mode corrupt-repair     # 破坏 1 个 grammar + 删 LSP 入口，重启引擎后按 manifest 复算
python ds6_lens_assets.py ... --mode link-identity      # run-as 列 pipocket-lens-bin 链接目标、读托管树文件数与 hash 抽样
python ds6_lens_assets.py ... --mode timeout-cleanup    # 制造 LSP 卡死（fixture 环境变量），停止引擎后核对无遗留 node/tsserver 进程
```

判据：托管树 == manifest 1678 条（抽样 64 条 + 总文件数）、两个链接目标 == `nativeLibraryDir/libast_grep.so` 的真实路径、无 `.pipocket-lens-assets-old-*` / `-staging-*` 残留、`ps -A` 无 `tsserver.js` 残留；损坏后重启能恢复且 marker 不变。

### `ds6_lens_matrix.py`（13 工具真实调用矩阵）

13 工具固定清单（来自 C2 历史矩阵，顺序建议：先 activate 再工具）：

`pi_lens_activate_tools, ast_grep_outline, ast_grep_search, ast_grep_replace, lsp_navigation, lens_diagnostics, lens_diagnostic_mark, symbol_search, module_report, project_report, read_symbol, read_enclosing, effective_config`

方法（沿用 C2-R5 已跑通的手工夹具，但要求最终候选重跑）：

1. 在设备私有目录建 `<app>/files/ds2-matrix/` 独立工作区，写入 `sample.ts` / `package.json` / `tsconfig.json`（内容见 `fixture/`）。
2. 把 `fixture/matrix-faux.ts` 放进该工作区 `.pi/extensions/`；引擎以 `--no-session --offline --approve -e <托管 pi-lens dist/index.js>` 启动（**不加 `--no-tools`**）。
3. 用真实 RPC 依次调用 13 工具；每次调用保存 stdin/stdout JSONL、耗时、结构化返回。
4. `lens_diagnostics` 必须出现 **确认** 的 TS2322（冷调用未确认要如实记 UNKNOWN）；`lens_diagnostic_mark` 必须先取真实诊断身份再 defer/suppress，suppress 写入后文件 sha 复读并恢复原字节。
5. `ast_grep_replace` 必须覆盖「预览 → 实际写入 → 字节恢复」三段。
6. `symbol_search` / `project_report` 冷索引需等到 `fixture_final` 或超时如实记，不得把空输出当 0 问题。

### `ds6_lens_fresh.py`（fresh-session 7 项）

同一个 `PI_LENS_HOME` 状态根、新进程重开，检查（每项独立判定）：

1. 新进程再次注册 **13 个** lens 工具（注册数 ≠ 调用成功，第 2 项起必须真实调用）。
2. defer（会话内）**不跨进程**：新会话该诊断重新出现。
3. suppress（规则注释持久化）**跨进程生效**：新会话不再出现该 TS 错误，文件未被改写回退。
4. LSP 诊断身份在重开后稳定（同一 `tool/rule` 身份可复现）。
5. 冷索引错误在新进程如实暴露一次，不因上一轮热缓存被静默吞掉。
6. 替换写入后进程被杀，重启不出现半写文件（sha 与写入前/预期终态之一一致）。
7. 超时清理：卡死 LSP/工具后停止引擎，无孤儿 `node`/`tsserver`。

### 建议执行顺序（DS6 队列）

`DS3 生命周期脚本 → DS2 资产/矩阵/fresh → DS4 六包消费者 → DS5 最终组合复测`；每次换 APK 必须重跑 preflight 与资产 inspect，不得复用上一 APK 证据。

## 3. 交付边界

- 本目录脚本未在真实设备执行，**UNKNOWN**：真机 exec/权限、Android 13 tools、3G RAM 内存、双设备 UI。
- 脚本中的设备路径、`run-as` 前提与 fixture 环境变量均按 C2-R4/C2-R5 已跑通方式编写；最终候选若有包名/路径变化，以 `EXPECTED.json` 与 `--package` 为准。
