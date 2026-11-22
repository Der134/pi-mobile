# C2-R4 继续：补证目录

**FACT**：本目录为增量交接；C2 仍未通过、未关闭，Android 设备验证受当前执行环境阻塞。

- `REPORT.md`：本轮观察、证据范围和待办。
- `host-lens-raw.json` / `host-mark-lens-raw.json`：完整 Windows 实际 RPC 事件；标记调用的动态身份与文件恢复见 `host-mark-mark-events.jsonl`。
- `verify_host_evidence.py` / `host-evidence-verification.json`：9 项宿主证据检查；运行 `python verify_host_evidence.py` 可再次验证，会重写结果 JSON。
- `compiled-license-evidence.json` / `nested-notice-evidence.json`：编译记录与许可文本候选对账，不是最终分发闭包。
- `emulator-run.json` / `emulator.stdout` / `emulator.stderr`：本执行环境模拟器启动失败的原始证据。
- `input-hashes.json` / `repository-commands.json` / `cleanup.json`：输入、仓库和临时目录状态。
- `SHA256.json`：本目录文件哈希；运行 `python verify_sha256.py` 验证。重新运行会写结果的脚本后需要重新生成清单。

**FACT**：`host-mark-input.json` 仅记录外层通用脚本，不是自定义动态标记扩展实际调用顺序；以 RPC 和 `host-mark-mark-events.jsonl` 为准。`run_host_probe.py` 后来扩展为支持 `--mark`；该脚本不声称字节等同于首次宿主运行时的版本，已保存两次实际执行的 JS/TS 夹具。
