# 进程启动诊断 v2

**FACT**：保留 v1 `preload.cjs` 原始 SHA256 `1e5877dcb7d6f302ddeb95b260bf54ffdfa80a4fc56460404a9168479fb3723b`；新版 `trace-core.cjs` SHA256 `6fd5b7d19ee9e37be0982d63575c1c3c93c461e37e2064a1a210705cfc78e3db`。仅在目标 Android debug 包主引擎且父进程名符合时启用；测试脚本不属于产品补丁。

**FACT**：原字段 `frames` 保持原有脱敏格式；新增 `frameOwners` 并列给出 `managed` / `bundled` / `other` / `engine`。识别依据为调用栈文本中固定路径后缀，不输出路径；这是分类而非文件身份或哈希证明，运行环境可能返回未分类结果。

**FACT**：扩充有限固定可执行名；其他可执行文件只标 `<other>`，并输出进程内随机密钥的 HMAC-SHA256 basename 指纹。密钥不输出、不持久化；同一进程中可比较，进程之间不可直接比较。命令完整路径、原始参数、环境变量和工作目录不输出；安全标志依照固定集合记录。

**FACT**：`HOST-TEST.json` 记录 Windows 隔离宿主两项真实进程测试均 exit 0：v1 保持同步/异步/Promisify 的行为与异常；v2 检出三类固定路径、指纹相等及不等、且不泄露模拟敏感路径/文件名/参数。**UNKNOWN**：Android 真实跟踪输出、文件身份和设备行为仍须独立诊断验证。

**FACT**：现有模拟器记录 `spawn-1793976253304295300-1ae8dfc0170f43b59ae227b7df0a9128.jsonl` SHA256 `388cfe24547e37c2abbeb813a6c8d0cedcacc75c2763fdac36bf1b51fb89c038`，最后一行 PID 10872 的 `spawn`（4 参数，原分类 `<other>`）只有 before，无 return/throw；日志本身不显示被执行文件名，也不证明 OS 调用永久卡住。原栈截取后无法区分 managed 和 bundled。

**FACT**：固定 managed index SHA256 `c0978a19bba10d279895bc1d3915c8a503a4505bc6fec0225874c45d22a93a9a`，asset16 npm 中 bundled index SHA256 `59e40189c1b4c00b5bd928ee93f474762b9df8530debca90eb363d5ab2c1749c`；后者不含 `piPocketVerifiedManagedTool`。现有跟踪栈行列与两份原文件对应行长度不匹配，不能强行用行列映射到原始函数。原始源码证据见父目录 `SPAWN-FRAMES.json`。

**INFERENCE**：两份源码均将 session-start build identity 中 `entryMtime` 取自 `statSync(fileURLToPath(import.meta.url))`。如果 import.meta.url 未被运行时重写，且采样之间文件未变，则 session-start mtime 对上 managed 文件而不同于 bundled 文件支持 managed 实例至少参与启动；不能由此确定最后未返回 spawn 的实例。

**FACT**：两个本轮自有宿主 D 根已核验没有 reparse point 后清理并复读不存在，见 `CLEANUP.json`。本轮未操作设备、未修改共享源码或已封存 v1。
