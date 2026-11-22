# C2-R4 续作交接

**FACT**：本目录是网络恢复后的增量证据，原 C2-R4 和其他 worker 记录保留。**FACT**：C2 仍未通过、未关闭；本目录不包含正式可发布实现。

- `REPORT.md`：结果、证据边界与剩余任务。
- `TOOL_MATRIX.md`：13 个工具的实际观察及未完成项目。
- `C3-INTERFACE.md`：已测试候选接口与未完成的自动部署边界。
- `lens-android-lsp2.patch`：仅供审查与进一步集成的候选补丁。
- `artifacts/`、`build-evidence-1/`、`build-evidence-2/`、源码/registry 归档、许可证目录和原始 stdout/stderr：构建及取证材料。
- `app-c2-cli-probe-debug.apk` 与 `app-baseline-debug.apk`：只用于模拟器对比的测试包，不是发布产物。
- `SHA256.json`：本目录文件完整 SHA-256；在本机运行 `python verify_resume.py --verify` 可复核。清单不包含自身。

**FACT**：专用模拟器已卸载测试应用并退出，专用系统临时目录已清理；重新运行各探针须先按保存的脚本和基线输入重新准备隔离环境。独立网络预检证据在同级 `preflight-002/`。
