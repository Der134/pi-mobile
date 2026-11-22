# C2-R4 继续：宿主补证与 Android 环境阻塞

**FACT｜C2 未通过、未关闭。** 本轮保留原始交接，独立补充 Windows 宿主实验及许可证对账；不把宿主结果等同于 Android 设备验收。

## 环境与输入

**FACT**：本轮直接使用 Windows 本地工作区；运行 `resume-20261105/verify_resume.py --verify`，1633 个文件全部匹配。当前执行环境的 ADB `devices -l` 未列出设备；这只说明该执行环境当时未列出设备，并不证明手机和平板物理断开。

**FACT**：独立 API 36 x86_64 模拟器启动进程退出 1，日志称 x86_64 需要硬件加速；设备未启动。原始参数及日志见 `emulator-run.json`、`emulator.stdout`、`emulator.stderr`。这是当前执行环境的观测，不推定物理电脑未启用 Hyper-V；未改系统虚拟化设置。

**FACT**：C3-R3 的 `REPORT.md` 和 `DEPENDENCIES.md` 仍将 C3 和 C2 Android 接口列为未完成。本轮未安装、操作手机或平板，也未改变共享 App 或真实 `.pi`、真实认证信息。

## 真正的 Windows lens 补证

**FACT**：隔离环境使用固定 pi 1.5.0 资产、lens 4.4.8 和已归档的 TypeScript 5.9.3 / typescript-language-server 5.3.0，以 faux provider 确认成功选择后发起离线测试。完整流与输入、退出码分别见 `host-lens-raw.json`、`host-input.json`、`host-command.json`。

**FACT**：定义跳转返回 1 处；默认参数和随后带 `waitMs=8000` 的 `lens_diagnostics` 均确认一份文件，识别 TS2322。辅助扫描 typos 没有响应，覆盖仍为部分，故不表示全扫描干净。默认调用 9605 ms，第二次 2406 ms；第二次是同一会话、服务已热，不能据此证明延长等待解决 Android 超时。

**FACT**：`read_symbol` 找到 alpha，`module_report` 返回 fresh 和一个导出符号；`read_enclosing` 使用第 2 行（函数外）而返回未找到，该调用不能作为功能成功验收。固定包中 `pi-lens/grammars/tree-sitter-typescript.wasm` 存在；仅查看 `web-tree-sitter/grammars` 不足以判断语法缺失。Android tree-sitter 初始化失败的根因仍 **UNKNOWN**。

**FACT**：第二次隔离宿主会话通过真实 lens 诊断输出动态取得 TS2322 的路径、行号、消息和 rule；仅当 `lspFilesConfirmed > 0` 才执行 `defer`、`suppress`。两次调用成功，前者没有修改文件，后者插入 `// pi-lens-ignore: 2322`，随后样本恢复，见 `host-mark-mark-events.jsonl` 与 `host-mark-lens-raw.json`。9 项证据断言通过，见 `host-evidence-verification.json`。这些不是 Android 或真机结果。

**FACT**：标记实验使用 `host-mark-executed-faux.ts` 内的动态脚本；复用的 `host-mark-input.json` 来自外层探针，列出的静态 W1_FAUX_SCRIPT 被标记实验的自定义扩展忽略，不能当作标记实验的实际调用序列。原始事件以 `host-mark-mark-events.jsonl` 和 RPC 原文为准。

## 编译依赖与许可证

**FACT**：两个构建日志的 Cargo `Compiling` 行提取出相同的 217 个包；每个均能匹配此前 metadata 清单，每个均声明 license。22 个包在此前顶层文件清单里没有对应许可文件：7 个 ast-grep 工作区包、15 个第三方 crate。15 个 crate 在已归档的原始 `.crate` 中递归查找常见 LICENSE/COPYING/NOTICE/COPYRIGHT 文件名，也未找到；参见 `compiled-license-evidence.json`、`nested-notice-evidence.json`。

**UNKNOWN**：构建列表包括宿主/build 依赖，不能直接作为最终运行时链接闭包；文件名检索不能证明许可文本不存在于其他形式，也不能确定最终分发义务。需要逐个追踪准确源码版本、许可证与 notices，不能宣布已满足分发要求。

## 后续

1. 在确实支持硬件加速、且 ADB 可访问的授权执行环境重建专用模拟器，先复用精确诊断身份提取与 `defer/suppress` 夹具，采集树解析初始化错误及 WASM 加载细节；如重试 `waitMs`，冷/热条件应分开。
2. 完成 Android 自动资产安装、更新及损坏恢复，独立验证 13 工具、故障注入、安全边界、资源消耗和 C3 组合；经 C3→C2→C4 交接后再进行实体设备验收。
3. 缩小实际链接/分发依赖闭包，补核 15 个第三方源码及相关 notice，并由项目审核。

**FACT**：本次使用的显式系统临时隔离目录在证据归档后按 `cleanup.json` 结果处理；前次模拟器使用了会话专属虚拟临时路径，其后续会话不可见，无法证明物理位置删除。历史清单未覆盖。


**FACT（leader复核补证，2026-11-05）**：55项本轮和1633项上一轮清单均匹配；9项宿主断言独立回读通过。leader当前原生入口与 Desktop Commander 均列出一台手机、WHPX检查可用，本次未列出平板；未启动模拟器或操作设备。这不替换本轮受限环境的失败原始记录。

**FACT**：15个第三方crate已按各自 .cargo_vcs_info.json 的确切提交取回上游许可证文本候选；另将7个工作区包映射到已归档根LICENSE。来源、哈希、适用范围及剩余闭包要求见相邻 ../../lead/C2-R4-review/REVIEW.md、upstream-notices.json、workspace-license-mapping.json。实际分发依赖范围、第三方notice及最终适用性仍待核对，不宣称许可闭包完成。
