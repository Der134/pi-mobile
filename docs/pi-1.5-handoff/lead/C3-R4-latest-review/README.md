# C3 回交复核与诊断修复

**FACT**：已直接修复诊断候选的叶子字符串失真及首稿正则回溯问题；当前补丁为 [diagnostic-leaf-fix.patch](structured/diagnostic-leaf-fix.patch)，源码在 [variant-files](structured/variant-files/)，两文件源覆盖包为 [diagnostic-leaf-source-overlay.zip](structured/diagnostic-leaf-source-overlay.zip)。完整结论与范围见 [REVIEW.md](REVIEW.md)。

**FACT**：修复基于 C3 已发布的 trace-structured 源，不是直接针对正常 v2：EngineLog 前置 SHA `91889caa139b5d28935cb0c4a073bc00a4b82118ae916ff8d3f5ed2fcf3bf80d`，EngineService 前置 SHA `8fec6601b7084a963e8c66726eaf7ec82d7dbe38a2cf81a5845811ac32411b1e`。最终补丁 SHA `7c1d0e4be49e12812bf9e4ce98f41ac4b21052215ed57af1c88cc6ddae1cc4ab`；应用和逐字节核对见 [leader-patch-verification.json](leader-patch-verification.json)。

集成时：

1. 固定 C3 v2 源归档 `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`；先按 C3 的 trace-structured 来源与行尾步骤构建其诊断基线，核对上述两个前置 SHA。
2. 在该诊断源码仓执行 `git -c core.autocrlf=false apply --check <本目录/structured/diagnostic-leaf-fix.patch>`，再实际应用；核对 [variant-delivery.json](structured/variant-delivery.json) 的两个 after SHA。也可用源覆盖包核对字节，不能仅凭 apply 退出0。
3. 保留正常日志入口；本补丁新增保留文本的脱敏入口并接到诊断叶子。旧首稿已封存在 history-before-boundary-fix，不再派发。
4. 如构建新诊断APK，须新建包哈希/镜像/拉回绑定，并只在独立假服务/假凭证环境测量；未证明任意跨帧凭证流的安全重放。不得继承旧81b593或db5ff包的设备结果。

| FACT：证据 | 入口 |
|---|---|
| 原反例修前8失败→修后27/27 | [leader-red](structured/leader-red-result.json)、[leader-green](structured/leader-green-result.json) |
| 11项旧日志输出不变，8项片段子进程及时退出 | [功能与边界](structured/variant-delivery.json)、[leader边界复跑](structured/leader-boundary-results.json) |
| 真实EngineService私有诊断入口红绿 | [实际落盘验证](entry/README.md) |
| 实际Node→EngineService→SessionManager→ChatReducer | [large链路验证](pipeline/README.md) |
| 原服务、真实provider与CLI stdout | [分层排查](large/REPORT.md) |
| 包/镜像/拉回文件与安全追踪边界 | [归档复核](artifacts/REVIEW.md) |
| 参数布局的有限宿主实验 | [布局复核](render/REVIEW.md) |
| 最终诊断源的完整App检查：analyze0、逻辑63/63、runtime70/70 | [完整结果](final-fix-checks/RESULT.json) |

**UNKNOWN**：手机 large 的185秒未完成仍未复现/定位，C3保持开放；本地链路约8秒完成不能替代Android结论。本修订未编APK、未上机，共享App未改。C3现有包仍是资产13；leader的schema修复资产14另在 [schema-nine-fix](../schema-nine-fix/README.md)，尚未混入这些设备证据。

**FACT**：本轮8个新审查根已删除并复读不存在；原12个清理拒绝根未写入/清理，其中旧镜像仅精确路径只读回源。记录见 [CLEANUP.json](CLEANUP.json)，最终交付核验见 [FINAL-VERIFY.json](FINAL-VERIFY.json)。
