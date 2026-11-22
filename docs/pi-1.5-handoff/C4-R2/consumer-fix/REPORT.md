# C4-R2 供应商表单保存修复

FACT：本次修复的是已有供应商表单保存后出现 Flutter 红屏；没有新增编辑器、供应商或 schema 字段控件。最终源码来自 C3-R4/final-v2 固定归档，产品仅改 `app/lib/ui/providers_page.dart`，另增针对该入口的回归测试。`FINAL-SOURCE-DIFF.json` 逐字节核对原归档 600 文件、最终 601 文件：只改上述产品文件、只增该测试、零删除；SettingsManager、依赖、版本和引擎资产均未改。

FACT：修前平板两次保存均有 `framework.dart:6281 _dependents.isEmpty` 红屏（`../tablet/29-saved.png`、`47-saved-exact.png`）。第二次已在 UI 核对完整 URL，实际 models 也正确写回；输入法导致的早期 URL 乱序不能作为 SettingsManager 丢字段证据。主机直接跑实际 ProviderCatalogPage 与实际 SettingsManager、隔离假文件，得到首个错误 `A TextEditingController was used after being disposed`，随后同一 6281 断言（`before.stdout`，`before-command.json` exit 1）。

FACT：原 `_openForm` 在 `showModalBottomSheet` 返回后立即 dispose 三类控制器。SDK `routes.dart:115–121` 明确 `completed` 在退场动画与 overlay 移除之后结束，区别于 pop 返回的 future。最终代码在 `providers_page.dart:271,281` 保存实际路由，`423` 等待 `sheetRoute.completed`，之后按原顺序 dispose；保存仍由 `288` 调 `SettingsManager.saveProviderCredential`。SDK 原行与完整文件 SHA 在 `SDK-LIFECYCLE-EVIDENCE.json`。

INFERENCE：首个 controller 错误、SDK 生命周期和仅等待 completed 的红绿差异共同支持“表单已 pop 但仍退场重建时过早释放控制器”的归因；若同一最终字节和相同入口仍出现 controller-disposed 错误，该归因须重新排查。平板截图单独只证明红屏现象，不单独证明该归因。

| FACT 检查 | 实际结果 | 原始记录 |
|---|---|---|
| 同一两例保存/清除 widget 回归 | 修前 exit 1；修后 2/2、exit 0，6.782 秒 | `before*`、`after*` |
| dart analyze | No issues found，exit 0 | `analyze*` |
| 原完整 run-logic-tests.ps1 | 63/63，exit 0，579.787 秒 | `logic*` |
| 独有 TEMP 镜像前台 debug 构建 | exit 0，52.935 秒，Built build | `build-commands.json`、`flutter-build*` |
| 独立应用产品补丁 | apply --check / apply exit 0，结果等于最终文件 SHA | `patch-verification.json` |
| 全源码与 APK 绑定 | 源码 ZIP 601 文件；APK 25 引擎资产逐字节同源；manifest13/pi1.5.0 | `SOURCE-MANIFEST.json`、`APK-BINDING.json` |

FACT：完整逻辑进程自然结束，未超时、未杀进程、未拆分续跑。构建首次成功后，发布脚本因等待完整 logic 记录而暂缓打包；这是发布排序，不是 Flutter 构建失败。`harness-first/second/third-*` 保留早期异步准备和无 test-assets 的 ink_sparkle 错误；最终修前红例已排除这些脚本条件。回归测试中的 NoSplash 仅供无 test-assets 的主机运行，产品未改 splash。

FACT：最终设备证据单列于 `../tablet/`。`INSTALLED-FINAL-APK.json` 记录实装 base.apk 与交付 APK 四次 SHA 读取一致、ZIP 完整。`145-saved-final-green.png` 与 `151-cleared-final-green.png` 均目视为完整供应商列表、无红屏；前者显示 Base URL 已覆盖，后者不显示。`models-final-saved-exact.actual.json` 与 `models-final-cleared.actual.json` 均与对应实际 `run-as com.pipocket.pipoc.debug cat files/pihome/models.json` stdout 字节一致；整份 JSON 语义比较正确，保留 root sentinel、$schema、provider/model/modelOverrides/compat。独立核对记录 `../review/FINAL-PROVIDER-VERIFY.json`，不以准备的 expected 文件代替实际设备产物。

FACT：设备初次 upgrade helper 在已成功安装、pull、hash、zip 检查后因缺 `piTgzSha256` 顶层别名中断元数据写出；root 通过只读 completion 补齐绑定，无再次安装。现 `APK-BINDING.json` 从原已验证 engineAssets 行补该别名，不改 APK。140 次保存的 exact-field gate 拒绝输入法中文字段，144 校正后才实际点击保存；这也是脚本条件，不能算产品保存失败。

FACT：主机实际假 models 写入结果与设备结果分开保存于 `host-models-evidence/`；20 个自产假 auth/models 文件存入 `host-fixtures.zip`。checks-evidence/support/tmp 与 build-tmp 在归档时为空，完整命令 stdout/stderr 已保存在本目录。没有读取真实用户 auth、models、mcp 或项目配置。未触碰共享 pipocket、共享构建镜像、旧拒绝 TEMP，未停止共享 Java/Gradle。

FACT：本轮独有 `C:\Users\12648\AppData\Local\Temp\pipocket-C4-R2-provider-fix-mln4dstn` 的 native PowerShell 删除被自动 approval review 拒绝，原因为 `blocked by policy`，随后只读确认目录仍在；没有换工具重试，亦不请求其他 agent 代删。`CLEANUP-RESIDUAL.json` 是当前残留事实。第一次仅只读 preflight 的 Split-Path 参数组合报错、没有删除；修正后的有界删除命令在进程启动前被拒绝。旧 R1 拒绝目录完全未访问。

UNKNOWN：本 child 不操作设备；设备假配置清除、IME 还原、debug 卸载及 formal APK 基线复核属于 root 收尾，须以 root 最终 cleanup/closeout 原始输出判定。本报告不把 provider BaseURL 入口通过扩展成手机通过、全部 44 字段都有独立 GUI 或外部编辑器 GUI 通过。

FACT：源码 ZIP SHA256 为 `676459fa773b416da2452e637322be8d1c0ff03cf5f6164e0c3c10e9fc6c74e9`；debug APK SHA256 为 `673e72061ef92d4b983bf95227bb5f25a1fa0f54e336ea0ad668d6afca638008`。产品前 SHA `c56ae7562b11758dd6d6b6d85d623801f074ffbb8bbacc298bb96a1ae36115c1`，后 SHA `76be957033228a6ca417ca85a7671a6f7226a6775848dc4e02cfa99b803f6478`，可应用补丁 SHA `f6fbcc0a9997baa7fe57cc54fb633d30981a7a6ab37dcc8ec55eec9c07e55330`。本目录完整最终清单见 `SHA256.json`。

重跑：解压固定最终源码到新的系统 TEMP，按 `OWNERSHIP.json` 同等隔离方式设置自产 fixture；`run_widget.py after`、`run_check.py analyze`、`run_check.py logic` 使用记录中的实际命令。设备需排队、独立 debug 包、先 dump/package/尺寸与 exact-field guard，再走现有 OpenAI 更新→高级 Base URL→保存、重新打开→输入假 key/空 URL→保存，pull 本轮假 models 并用 `consumer-prep/verify_models.py` 复读；最终按 root 设备收尾纪律还原。不要直接运行会依赖已归档 TEMP 的旧脚本路径。

INFERENCE：可复用教训是表单控制器的所有者必须等实际退场完成再释放；SDK lifecycle 源、实际组件红绿和同入口设备截图共同给出验证依据。未把单次脚本 codec、IME、发布元数据问题提升为产品规则，未修改共享 AGENTS 或长期记忆。
