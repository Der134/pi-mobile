# C2-R4 复跑说明

**FACT（最新入口）**：先读 resume-20261105/REPORT.md 和 continue-20261105/REPORT.md，分别对应已构建的 Android 候选/部分模拟器证据与最新55项宿主增量；当前派发见相邻 lead/C2-R4-review/C2-CONTINUE.md。下文首次复跑入口作为历史记录保留，不代表 Android 产物仍不存在。

**FACT**：本目录是阶段性成果，C2 未通过。先读 `REPORT.md`；包、锁及 LICENSE 原始归档在 `../lead/C2-R3-review/offline-lsp/`，固定 lens npm 归档在 `../C3/fixed-npm.tgz`，W3 pi.tgz 在 `../W3/candidate/app/assets/engine/pi.tgz`。完整散列见 `input-verification.json` 与 `lsp-package-check.json`。

**FACT**：原生预检用 `../lead/C2-R2-review/preflight.py` 指定尚不存在的新输出目录。仅宿主 LSP 复跑可调用 `../lead/C2-R3-review/replay-lsp.py <new-system-temp-directory>`；工具将校验离线包并使用修订后的 `../C2-R3/lsp_probe.cjs`，其结果不是 Android 验收。

**FACT**：本轮 `prepare_lens.py` 使用固定系统临时路径 `C:/Users/12648/AppData/Local/Temp/pi-c2-r4-lsp-20261105-001`，依赖上一步先在该路径完成离线包解包；输出写入与脚本同目录，已有日志目录时拒绝覆盖。复跑应复制本目录脚本到 `docs/pi-1.5-handoff/` 下全新的任务子目录，先核对和配置唯一临时路径，再顺序运行 `prepare_lens.py` 与 `run_trusted_lens.py`；不得覆盖本轮原始日志。两个测试的 faux 均不替代 lens 和 LSP；trusted 只针对隔离样本。

**UNKNOWN**：Windows .cmd 测试垫片在 Android 不适用，Android 需要经过实测的 Node、CLI 启动方式及 EngineService 环境。
