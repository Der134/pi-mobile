# DS2-after-lead16：lens 公开重置、13 工具与许可闭包（续做报告）

**FACT｜总体结论**：本 worker 在**不触碰实体平板/手机**、**无产品改动**的前提下，完成了：(1) 固定 lens 资产与 native CLI 的逐字节身份/构建/许可来源核验；(2) 公开 reset 在**Linux 宿主**与**独占 Android 模拟器真实 App 进程**内的执行与状态保留断言；(3) 按 REPLAY 重建 DS2-R2+direct 8 文件脚本并复跑负例/门；(4) 15 个无许可证文件 crate 与 214/217 编译闭包的许可复核；(5) 专用模拟器上 App 托管 lens 路径的冷装/缺文件修复/重置/再装实测。**未完成**：13 工具矩阵、真实 LSP/TS2322/defer/suppress 的 Android 实测、实际引擎 RPC 会话与包选择范围，均为 UNKNOWN 并给出精确补证条件。**不自行批准交付，不提交，不发布，不改共享 App/产品。**

## 0. 能力与输入记录（FACT）
- 模型：`deepseek-v4.1-flash`（运行时声明，未独立验证）；思考开关：开启；档位：UNKNOWN（入口无档位可见，不虚构 high）。
- 工具能力：pwsh、read/write/edit、glob/grep、run_code(Node 24 / Python 3.14.7)、git 2.55、Flutter 3.47.5 / Dart 3.13.4（Windows 与 WSL Linux 同版本）、adb + Android SDK（API 36 x86_64 模拟器）、WSL Ubuntu-26.04、官方网络（npm registry / raw.githubusercontent / GitHub API / storage.googleapis.com）。
- 交付目录：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/`（新建，无旧交付覆盖）。
- 自有系统 TEMP：`C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672`（本 worker 创建；未复用/覆盖旧 TEMP）。
- 双仓 HEAD/status：root `69ec483749f2139a548b6e2de4df968ca04e81b9`（master），App `7182ed947b97aba909dd39858d0ac0455b53262f`（main）；本 worker 未修改两仓跟踪文件、未提交（见 `checks/REPO-STATUS.json`）。

## 1. 固定 lens tgz / native libast_grep.so（FACT）
- `candidate-source.zip` = `7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659`，427,334,154 B，622 成员；SHA256 双读一致；ZIP 全成员 CRC 通过；无绝对/越界/链接成员；解出 622/622 CRC 往返一致（`checks/ZIP-VALIDATION.json`）。
- 源码内 `pi.tgz`=`0b38ddf1…`、`npm.tgz`=`cb7359b4…`、`engine_manifest.json`=`31dfc95e…` 全部匹配给定值（`checks/ASSET-HASHES.json`）。
- `app/assets/engine/lens-assets.tgz` = `de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563`（13,596,385 B）；`lens-assets-manifest.json` = `7ce8cf6a…`（240,481 B，version 2 / piLensVersion 4.4.8）；**1678/1678 成员哈希逐一匹配 manifest，无缺失/无多余**；内含 pi-lens 4.4.8（dist/index.js=`49a69d87…`）、15 个 npm 包 + typescript 5.9.3 + typescript-language-server 5.3.0、18 个 wasm、2 个 notices。
- `libast_grep.so` = `ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def`（51,954,736 B），ELF64 AArch64 `ET_DYN`。
- **构建来源逐字节追到**：源码归档 `ast-grep-0.51.0-source.tar`=`62cde520…` 与官方 GitHub tag 0.51.0（commit `48b54b31…`，经 `api.github.com` 校验）内容**归一 CRLF 后 325/325 完全相同**（285 个文件在原归档中为 CRLF；Cargo.lock 归一后也一致）；记录了 Rust 1.90.0 + NDK 28.2.13676358 + `aarch64-linux-android` 两次独立构建均为 54,480,872 B / `0343c679…`；本 worker 用 NDK `llvm-strip --strip-unneeded` 对**两个**构建产物 strip，均得到 51,954,736 B / `ea4964fab…` **精确等于 APK 内文件**；模拟器安装后文件哈希同 `ea4964…` 且实际执行输出 `ast-grep 0.51.0`、对 TS 样本返回预期 AST 节点（`checks/NATIVE-STRIP-CHAIN.json`、`checks/EMULATOR-NATIVE.json`）。
- **固定 APK 资产身份**：`pipocket-engine16-lead-debug.apk`=`59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a`（192,885,617 B），内部 `assets/flutter_assets/assets/engine/{lens-assets.tgz, lens-assets-manifest.json, pi.tgz, npm.tgz, engine_manifest.json}` 与 `lib/arm64-v8a/libast_grep.so` 均与源码固定资产逐字节一致（`checks/APK-ASSETS.json`）。
- npm 逐字节来源：17/17 官方 tarball 下载后 bytes+sha256 与 DS2 记录一致；15 个包全部文件与 lens 包逐字节相同；pi-lens 仅 `dist/index.js` 不同，用 DS2 `pi-lens-android.patch`（`git apply -p2` exit 0）作用于官方文件后**精确复现** `49a69d87…`；web-tree-sitter 仅多 2 个已在 NOTICE 记录的 wasm（`checks/NPM-PROVENANCE.json`）。
- **UNKNOWN**：18 个 wasm 中 12 个 pi-lens 语法 wasm 与 2 个 override 本轮未重新下载（按 DS2 grammars.json 记录）；cue wasm 在官方 pi-lens tarball 内（除 index.js 外一致），其上游 commit 声明未独立复核。补证者：DS4/DS2 后续轮。

## 2. 公开 reset：Windows 红例 → Linux 绿 + Android 真实 App 执行（FACT）
- **Windows 红例（保留）**：`FINAL16/reset-RESULT.json`（`ff5069e820c3aa2dfb765dd815ada33e54a105b753e6afd91505b184dae6858c`）：0 成功/1 错误，`Link.createSync` Windows errno 1314；**归因是 OS 符号链接权限，不是保留/恢复逻辑**。本轮未提权、未改 Windows 全局策略、未把 Link 换成假成功。
- **Linux 宿主绿（本 worker 亲跑）**：WSL Ubuntu-26.04（kernel 6.18.33.2-microsoft-standard-WSL2，ext4），Flutter 3.47.5 / Dart 3.13.4；把 candidate-source 的 `app/` 复制到 WSL ext4，`flutter pub get` 后执行**未修改的** `test/runtime/lens_public_reset_test.dart`（文件 sha256 `c4c5e1ab…`，与 candidate 源一致；engine_setup/lens_assets/asset_quarantine/engine_asset_transaction/settings_override 共 6 个输入文件哈希 Windows↔Linux 逐一相同）。结果 **exit 0，All tests passed**，输出两条断言：`R2-QUARANTINE-SCOPE kept=…lens… trimmed=engine-pi-npm` 与 `R2-PUBLIC-RESET green: reset->ensure, quarantine scope recorded, canaries intact`。原始 stdout/stderr 与 env 存于 `logs/linux-reset/`；命令与退出码见 `OPERATIONS.jsonl`。
- **Android 真实 App 执行（独占模拟器）**：在 API36 x86_64、arm64 转译的专用模拟器上安装固定 APK（身份见 `docs/ANDROID-EVIDENCE.md`），通过 Flutter VM Service（`flutter attach` 提供表达式编译）在**真实 App isolate** 内调用公开入口 `EngineSetup.resetEngineAssets()`：
  - 冷装轮：marker 升为 `assetVersion 16 / piVersion 1.5.0 / npmVersion 11.19.0`；pi/npm 重装后 cli/npm-cli/package.json 哈希与固定 `pi.tgz`/`npm.tgz` 成员逐字节相同。
  - 残留+canary 轮：先经 App isolate 布置 `pipocket-lens-assets/broken.js`、2 个 `.pipocket-lens-assets-old-*`、1 个 `-staging-*`、`pipocket-lens-bin/ast-grep` 普通文件与 4 个 pihome canary；调用公开 reset 后**只保留 1 个最新 quarantine（lens 那份）**，其中包含上述全部 lens 残留（含隐藏 old/staging 目录）；引擎 pi/npm 的 quarantine 被裁剪；**4 个 canary SHA256 全部不变**；pi/npm 以相同哈希重装。
  - 随后调用公开 `EngineSetup.ensureLens('<nativeLibraryDir>')`：1678 文件安装完成（`.installed files=1678`），关键成员哈希与固定 manifest 一致，`pipocket-lens-bin/ast-grep|sg` 指向 native lib；删除 `dist/index.js` 后再 ensure → 文件恢复且哈希正确、installedAt 更新（**缺文件修复**）。reset→ensure 即**重置/再装**闭环。
  - 机制分离判定：**Windows 1314 ≠ 保留逻辑失败**；保留/隔离/重装/修复在 Linux 与 Android 均按文档语义成立。未改产品代码。

## 3. DS2-R2 + direct 窄补丁重放（FACT）
- 封存 DS2-R2 63 成员按 `SHA256.json` 双读逐项匹配（manifest 自身 `c7fcc502…`）；复制到自有 TEMP 后 `git -c core.autocrlf=false apply --check`/**apply 均 exit 0**（补丁 sha256 `b3aff3eda4c4ae23d4a2556357958e9845266e969573f93bd0d1604051943ec2`）；8 个后像 bytes+sha256 与 `PATCH-VERIFICATION.json` 全部一致。
- 测试：`python -B -X utf8 run-ds2r2-cases.py` → `test_no_device_negatives` 21/21、`test_app_runner_no_device` 9/9，exit 0；`python -B tests/test_safety_closeout.py --out <自有TEMP>` exit 0，green JSON 覆盖：canonical 存储接受、fresh owner 漂移 REJECTED_INPUT 且 identity 不变、外部 remote 清理 REJECTED_INPUT 且 0 删除调用、前台/父进程跨包 BLOCKED、13 普通文本节点拒绝而真实语义形状接受。范围：SIMULATED transport + 实际脚本公开函数，**无真实 ADB**（本轮没有用该套件碰设备）。
- 结论：`files/` 只是后像不是可运行全树；按 REPLAY 从封存 R2 复制+打补丁后测试全绿，原 nonce/owner/前台/尺寸/真实卡语义门仍成立。

## 4. App 托管 lens 路径（专用模拟器，FACT/UNKNOWN 分列）
- FACT：App 私有 support 根 `/data/user/0/com.pipocket.pipoc.lead.debug/files`；lens 托管根 `pipocket-lens-assets`、工具目录 `pipocket-lens-bin`（symlink→nativeLibraryDir/libast_grep.so）；安装/校验来自 APK 内固定 `lens-assets.tgz`；冷安装（空 support → 首次 reset 装入 pi/npm/112+ 文件与 node_libs）、重置、再装、缺文件修复均实测通过；canary 用户状态不丢；**不是 PATH 碰巧找到别的版本**——实际安装树哈希与固定资产逐字节一致、symlink 指向本包 native 目录。
- UNKNOWN：**实际 pi 主入口/引擎 RPC 会话**未达成（App 曾出现 `libnode.so` 子进程 19:28:51 后消失，未捕获引擎日志；界面显示“引擎未运行”）；**包选择范围**（`PIPOCKET_BUNDLED_PACKAGES_ROOT`/精确选择分支）未实测。
- 方法边界（FACT）：本轮通过 debug VM service 在真实 App isolate 内调用公开入口，**不是** UI 按钮路径；App 界面截图已实际目视（1080×2400，见 `docs/ANDROID-EVIDENCE.md`），但未做任何 UI 点击（避免规则冲突与不可靠坐标）。

## 5. 13 工具矩阵（UNKNOWN）
- **未执行**：本轮没有真实引擎会话、没有 faux provider、没有工具调用/工具卡/LSP 诊断/写后恢复。不得以旧 C2-R4 模拟器、宿主机或假传输证据替代最终同包 13 工具验收。
- 已有可复用基础：固定 lens 资产内 13 工具所需 pi-lens 4.4.8、ast-grep（native，Android 上已验证 `--version` 与 AST 查询）、typescript-language-server 5.3.0 + TypeScript 5.9.3、18 语法 wasm 均已随包安装；13 工具定义/负例门来自 DS2-R2 脚本（已重放）。
- 精确补证条件：见 `docs/DS6-HANDOFF.md` B 节（真实引擎启动 + faux provider + 逐工具 schema/请求响应/前后哈希/LSP confirmed/终态；no_server/未确认不得填 0）。补证者：DS6 同一冻结包；本 worker 不碰平板。

## 6. 15 缺许可证文件 crate 与分发票闭包（FACT，详见 `docs/LICENSE-CLOSURE.json` 与 `docs/NOTICE-ADDENDUM-15-CRATES.md`）
- 15 个 crate 全部从固定离线 registry 的原始 `.crate` 复核：归档哈希与记录一致；**归档内确实没有常见 LICENSE/COPYING/NOTICE**；`.cargo_vcs_info.json` 提交 = 固定提交；`Cargo.toml` license 表达式一致；**15/15 官方上游许可文本重新获取（HTTP 200）并与既有候选逐字节一致**。15 个全部在 217 crate 编译集合内。
- 254 条第三方许可文本已从原始 `.crate` 再逐字节核对（0 缺失/0 不匹配）；7 个编译工作区包映射到固定源码根 LICENSE。编译集合 217 = 195 归档文本 + 15 上游文本 + 7 工作区根 License，**全部有映射**。
- 分发观测：shipped `.so` 已 strip，用二进制内源码路径观察到 67 个 crate（66 有归档文本 + `inquire` 属 15），全部有许可映射；`r-efi`/`winapi-*-gnu` 未编译，`ast-grep-py/wasm/napi/xtask/difflib/valuable` 未编译。
- lens 侧：1678 文件全部匹配 manifest；17 个官方 npm tarball 全部哈希匹配，15 包逐字节一致，pi-lens 仅补丁差异且补丁可精确复现，2 个额外 wasm 已记录。
- **纠正**：DS2 NOTICE 的 ast-grep LICENSE `9929990d…`（1098 B）是固定源码归档的 CRLF 渲染；官方固定提交文件是 `81471889…`（1077 B，LF），内容按行尾归一完全一致。两者都应记录，未伪造文本。
- **UNKNOWN**：APK 内非 lens 成员（Flutter engine、libnode、bash/ICU/字体、Dart 包、AndroidX）不在本次闭包，不得宣称整包许可审完；12 个语法 wasm 与 2 个 override 未重新下载；许可结论不是法律意见。补证者：DS4/leader。

## 7. 交接（FACT）
- `docs/DS6-HANDOFF.md`：公开 reset 设备步骤（含残留/canary/retention/repair 断言）与 13 工具矩阵前置条件、模拟器实测坑（run-as 写被 SELinux 拒、重置约 3 分钟、SystemUI ANR）。
- `docs/DS5-NOTE.md`：**无引擎模块改动、无产品/测试补丁、无真实 bundle 重建需求**；独立 lens 资产未变（tgz/manifest/native 三哈希）；schema9 未触碰。附一条观察：`engine_asset_transaction.dart:12-18` 的 `_hash()` 可能输出负号十六进制（Android 实测 marker 值 `-1924e28b8bc57417`），供 leader 决定是否登记，本 worker 未改。

## 8. 失败与异常保留（FACT）
- Windows 1314 红例保留原样，未改 expected、未删失败项。
- 专用模拟器重装 17k 文件时 SystemUI 出现 “isn't responding” 对话框；未点击，属模拟器资源现象，不据此推断 App 缺陷。
- `run-as` 对 App 创建的 `app_data_file` 目录**写被 SELinux 拒绝**（读正常）；夹具改为经 App isolate 写入，未绕过。
- flutter attach 会话因 App 状态变化退出 1 次，重连成功；未据此修改任何门。
- 自建 TEMP 中 `lens/` 展开目录在本轮中途消失（`lens-members` 验证成功后被删），归因 UNKNOWN（无进程/删除事件证据）；随后改为**直接从 tgz 内存复核**，结论不依赖该目录存续。
- 两次明文解析失败（`run-as sh -c` 引号嵌套/表达式闭包编译）均定位为调用形态问题并改用简单表达式/单命令，未改产品。

## 9. 收尾与清理（FACT）
- 专用模拟器：已卸载自有 debug 包（`Success`；`pm list packages | grep pipocket` 空）、删除自有 forward（4 条 attach 创建 + 3 条主转发）、删除远端截图文件、关闭模拟器；`adb devices` 现仅剩实体平板 `02888C1205441540`（本轮未对其发出任何命令）。自有 AVD 目录已删除（`Test-Path=False`，删除前已核绝对路径严格位于自有 TEMP）。证据：`checks/DEVICE-CLEANUP.json`。
- 未改 IME/无障碍设置；未安装/卸载正式包；未使用手机。
- 共享 App/仓库：未提交、未改跟踪文件；交付只写入指定目录（及自有 TEMP/WSL）。
- HOST TEMP 清理：见 `CLEANUP.json`（本轮结束时执行的结果与拒绝原因原样记录）。

## 10. 建议给 leader（INFERENCE）
1. 把 `docs/LICENSE-CLOSURE.json` 的 15 crate 补充与 CRLF 纠正并入最终 NOTICE；APK 非 lens 成员仍需 DS4 范围声明。
2. 公开 reset 的 Windows 1314 可标为“平台权限限制”，以 Linux 绿 + Android 真实 App 绿作为逻辑通过依据；发布仍按 leader 流程。
3. 13 工具矩阵按 `docs/DS6-HANDOFF.md` 在同一冻结包执行；引擎自动启动/退出原因与 marker 负号 hash 值得单独登记复核。
4. 本轮未新增永久规则；现有“回源、身份门、无证据不通过”规则已覆盖本轮问题。

## 11. 交付清单与自校（FACT）
- 交付文件集合见 `SHA256.json`（共 74 个文件纳入封存清单，另加 `SHA256.json` 自身与封存后 `checks/POST-SEAL-VERIFY.json`）。必交文件：`REPORT.md`、`INPUTS.json`、`CHANGED_FILES.json`、`OPERATIONS.jsonl`（44 条含 argv/cwd/时间/退出码/原始日志路径）、`checks/`（证据 JSON，含封存后校验文件）、`OPEN-ITEMS.json`、`CLEANUP.json`、`TEMP.json`、`SHA256.json`、`docs/`（许可证闭包/Android 证据/DS6 交接/DS5 说明）、`logs/`（Linux 原始日志、设备截图、readelf）、`scripts/`（复核脚本）。
- **无产品补丁、无测试补丁**（CHANGED_FILES.json 的 patchesProduced 为空数组）；未改共享源码/封存交付/固定资产。
- `SHA256.json` 覆盖除自身与 `checks/POST-SEAL-VERIFY.json` 外的全部交付文件（后者在封存后生成，只记录 `SHA256.json` 自身哈希与二次全量复核结果，因此不入 manifest）；所有哈希 64 位十六进制、每文件双读计算，封存后再做一轮全量回读比对。
- 所有设备/宿主证据均已在 `docs/ANDROID-EVIDENCE.md`、`check日志` 与本文件给出；TEMP 已删除且证据耐久（`CLEANUP.json`）。
