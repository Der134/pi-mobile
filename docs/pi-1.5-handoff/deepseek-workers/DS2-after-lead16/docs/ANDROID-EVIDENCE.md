# 专用模拟器：实际公开 reset 入口与 App 托管 lens 路径（DS2-after-lead16）

## 环境（独占）
- AVD：`ds2_after16`，位于自有系统 TEMP 的 `android-avd`；系统镜像 `system-images;android-36;google_apis;x86_64`；启动参数 `-avd ds2_after16 -port 5582 -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -no-audio -wipe-data`。
- 设备序列号 `emulator-5822`→实际 `emulator-5582`；**未触碰**已连接实体平板 `02888C1205441540`（provider violin / 25053RP5CC），未发出任何指向该设备的命令。
- 设备侧：`ro.build.version.sdk=36`，`ro.product.cpu.abilist=x86_64,arm64-v8a`，包 `com.pipocket.pipoc.lead.debug` `primaryCpuAbi=arm64-v8a`（arm64 转译执行），`versionName=1.4.4-debug`，`versionCode=253`。
- 安装 APK：FINAL16 `pipocket-engine16-lead-debug.apk`，sha256 `59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a`，192,885,617 B。安装前 `pm list packages | grep pipocket` 为空；安装输出 `Success`；安装后无其它 pipocket 包。

## 方法（FACT，可复现）
1. `adb -s emulator-5582 install -r -g <APK>`；`am start -n com.pipocket.pipoc.lead.debug/com.pipocket.pipocket.MainActivity`（真实 App 启动）。
2. 从 logcat 取 Dart VM Service URI（`The Dart VM service is listening on http://127.0.0.1:<port>/<token>/`），`adb forward tcp:<port> tcp:<port>`。
3. 在 Windows Flutter 3.47.5 中 `flutter attach --debug-uri=http://127.0.0.1:<port>/<token>/ -d emulator-5582`，由 Flutter 工具提供表达式编译服务（DDS）。
4. 通过 DDS WebSocket 调 `evaluate`，目标库 `package:pipocket/engine_setup.dart`，直接调用**真实公开入口**：`EngineSetup.resetEngineAssets()` 与 `EngineSetup.ensureLens('<nativeLibraryDir>')`。调用发生在 App 自己的进程/isolate 内（uid=u0_a216），不是宿主重实现。
5. 产物用 `run-as com.pipocket.pipoc.lead.debug ...` 只读复核（run-as 写被 SELinux 拒绝，见“失败保留”）。

## 证据

### A. 真实 reset 入口（无残留首轮，冷装）
- 19:02 调用后创建 2 个 `asset-quarantine-*`；19:03 起 `.engine-assets-staging-*` 写入；19:06 完成。
- `files/.engine-assets-active.json` = `{"assetVersion":16,"piVersion":"1.5.0","npmVersion":"11.19.0","piArchiveHash":"-1924e28b8bc57417","npmArchiveHash":"-6dc47f6917bf8d4b","piCliHash":"-6096ecafbe369ca5","npmCliHash":"-52030a746739c260"}`。
- 装入 `pi-apk`（cli.js `e79626f2…`）、`npm`（npm-cli.js `3ce7cba6…`）、`node_libs`、`bin`、`pihome`（settings.json 39 B / models-store.json 2 B 出厂种子）。两个哈希与固定 `pi.tgz`/`npm.tgz` 成员逐字节相同（`checks/ANDROID-ASSET-MATCH.json`）。
- 首轮完成后保留 1 个 quarantine（当时的 policy 结果；残留内容为空，因当轮 files/ 无 lens 资产）。

### B. 带残留 + canary 的 reset（第二轮）
调用前通过 App isolate 写入（App 上下文写入，run-as 写被 SELinux 拒绝）：
`pipocket-lens-assets/broken.js`、`.pipocket-lens-assets-old-111-1/left.txt`、`.pipocket-lens-assets-old-222-1/left.txt`、`.pipocket-lens-assets-staging-333-1/left.txt`、`pipocket-lens-bin/ast-grep`（普通文件 "occupied"）、`pihome/settings.json`（canary）、`pihome/sessions/s1.jsonl`、`pihome/extensions/local.ts`、`pihome/pi-lens-state/state.bin`。
调用 `EngineSetup.resetEngineAssets()`（19:39 前后），约 3 分钟后 19:43 完成：
- 新增 2 个 quarantine（引擎 pi/npm 一份、lens 一份）；最终**只保留最新 1 个**（lens）：`asset-quarantine-1793907516397834-6772`，内容 `pipocket-lens-assets`（含 `broken.js`、`notices`、`npm`、`tools`）、`pipocket-lens-bin`（含被占用的普通文件 `ast-grep` 与 `sg` 链接）、隐藏项 `.pipocket-lens-assets-old-111-1`、`.pipocket-lens-assets-old-222-1`、`.pipocket-lens-assets-staging-333-1`。引擎 pi/npm 的 quarantine 已被裁掉（与宿主机测试记录一致）。
- `pihome` 4 个 canary 文件 SHA256 逐项不变（settings.json `8cce5c03…`、state.bin `74f81fe1…`、s1.jsonl `99cf7171…`、local.ts `1822946a…`）。
- 重新装入的 pi/npm 哈希与 A 相同（可复现）；marker 仍 v16 / 1.5.0 / 11.19.0；`pipocket-lens-assets` 被隔离（reset 不重装 lens，交由 ensure）。
- 机制上区分：**Windows 失败是 `Link.createSync` 的 OS 权限（errno 1314）**；本轮的隔离/保留/重装逻辑在 Android 真实 App 进程内跑通，没有把 Link 改成假成功，也没有提权或改全局策略。

### C. ensureLens（真实内置资产，1678 文件）
- 调用 `EngineSetup.ensureLens('/data/app/~~F_aDzMQ…==/lib/arm64')`，19:43:45 完成：`.installed` = `{"assetVersion":2,"files":1678,"installedAt":"2026-11-05T19:43:45.658400Z"}`。
- `pipocket-lens-bin/ast-grep`、`sg` 均为指向 `<nativeLibraryDir>/libast_grep.so` 的 symlink（读回 target 与安装路径一致）。
- 关键成员哈希与固定 manifest 逐字节相同：`npm/node_modules/pi-lens/dist/index.js`=`49a69d87…`、`pi-lens/package.json`=`acc71f05…`、`tools/node_modules/typescript/lib/tsserver.js`=`e3ccfeec…`、`typescript-language-server/package.json`=`09038430…`。
- 设备内 `find files/pipocket-lens-assets -type f | wc -l` = **1679**（1678 资产文件 + `.installed`），与 marker 的 files=1678 一致。
- canary 4 文件哈希仍不变。

### D. 缺文件修复
- 删除 `.../pi-lens/dist/index.js` → 再调用 `EngineSetup.ensureLens(...)` → 文件恢复且 sha256=`49a69d87…`，`.installed.installedAt` 更新为 `2026-11-05T19:45:13.585860Z`（重装完成）。

### E. 原生 CLI 运行（实际执行）
- 已安装 `lib/arm64/libast_grep.so` sha256=`ea4964fa…`；以 app UID 执行输出 `ast-grep 0.51.0`（`files/ds2-cli/... --version` 与 copy 后 chmod 执行均成功）。
- AST：`bin/ast-grep run --pattern "const b: string = a" --lang ts --json sample.ts` 返回 1 个 TypeScript 节点（range 行 2 列 0-20），证明 Android 上真实 AST 解析成立（原生 tree-sitter 静态链接）。

### F. 界面截图（实际目视）
- 截图 `logs/device/shot1.png`：1080×2400，sha256 `6840b153…`；实际目视：App 前台显示“新会话”、状态条“引擎未运行 · 点击前往引擎页启动”、composer 与底栏（引擎/会话/聊天/设置）。
- 同时可见系统弹窗 “System UI isn't responding”（该模拟器 SystemUI 在重负载下的 ANR，非本 App 自身崩溃）；未对该系统弹窗做任何点击。

## 失败保留与未达成的部分
- **UNKNOWN｜实际 pi 主入口/引擎会话**：App 启动后 libnode.so 曾在 19:28:51 以子进程出现（logcat `W/libnode.so( 6858)`，并生成 `cache/node-compile-cache`），随后进程消失；没有捕获引擎 stderr/引擎日志，无法判定退出原因，也无法宣称实际 RPC 会话成功。App 界面同时显示“引擎未运行”。
- **UNKNOWN｜13 工具矩阵**：本轮没有真实引擎会话、没有 faux provider 调用、没有 13 工具执行/模型帧/工具卡/LSP 诊断；不得以任何宿主或旧模拟器证据替代。见 OPEN-ITEMS 与 DS6 交接。
- **UNKNOWN｜包选择范围**：`PIPOCKET_BUNDLED_PACKAGES_ROOT`/精确包选择分支需引擎成功启动后由其 env 与实际解析观察，本轮未取得。
- **run-as 写限制**：对 App 自己创建的目录，`run-as`（runas_app）→ app_data_file 写被 SELinux 拒绝（读正常）。因此夹具通过 App isolate 写入；这也是后续 DS6 必须用 App 自身流程/VM service 而不是 run-as 写夹具的原因。
- **SystemUI ANR**：重装 pi/npm（17k 文件）时模拟器 SystemUI 弹 “isn't responding”；属模拟器资源现象，未点击；不据此推断 App 缺陷。
- **Attach 不稳定**：flutter attach 会话曾因 App 进程/路由变化退出一次（exit 1），重新 attach 成功；所有 eval 均先经 `getVM/getIsolate` 重取库 ID。
