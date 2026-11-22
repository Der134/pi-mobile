# 033 / 038：交真实平台执行者

**FACT**：原 owner 保留：033 为 C1，038 为 C1 / macOS执行者。当前本机是 Windows x64；WSL 也是 Linux x64，不具备本两行所需的真实 ARM32 / macOS。未在不匹配平台运行守卫，状态均保持 UNKNOWN。来源：`machine.json`、`linux-machine.json`（如安装成功生成）、原 `OPEN-ITEMS.json`。

**FACT**：固定输入为 W3 `candidate/app/assets/engine/pi.tgz`，SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`，pi 1.5.0 / assetVersion 13。`fixed-pi-members.json` 固定实际 `shell.js`、`tools-manager.js` 及包声明。外层执行前逐字节校验这三项，不能使用系统另装的 pi 代替。来源：`INPUTS.json`、`fixed-pi-members.json`。

**FACT**：复用 R4 两份原始守卫，文件内容保持原样；原 ARM32 入口只调 `fd`，本包补 `rerun-arm32-rg.mjs`，仅把工具名换成 `rg`（最终换行另有规范化），不改产品。`run-external.py` 每个入口限 60 秒，采集真实 PID/PPID/PGID/状态；超时清理仅针对观测到的本轮进程组，超时不能判通过。该包装只做语法检查，未声称目标平台执行通过。来源：本包脚本及 `platform-syntax.txt`。

## 执行准备

1. 将本目录、固定 W3 pi.tgz 复制到真实 ARM32 Linux 或真实 macOS。创建全新系统临时根；所有输出放在该根内。记录操作系统、硬件架构、Python 的实际版本及本包清单核验结果。
2. 使用固定 Node **v22.19.0**。真实 ARM32 Linux 使用 `node-v22.19.0-linux-armv7l.tar.xz`；macOS 按真实架构选 `node-v22.19.0-darwin-arm64.tar.xz` 或 `node-v22.19.0-darwin-x64.tar.xz`。Node 官方精确来源为 `https://nodejs.org/dist/v22.19.0/<文件名>`，校验见本包 `node-v22.19.0-SHASUMS256.txt`（本轮直接取回官方文件，未把某个平台包存在等同本机具备该环境）。Linux ARMv7 包不能运行于 Android Bionic；如只有 Android ARM32，另缺能在该真实系统运行的固定 Node v22.19.0 及构建/哈希证据，不能拿此 Linux 包凑验收。
3. 解包 Node 与 pi.tgz，确认 `<task>/pi-apk/package.json` 为 1.5.0、工具/进程模块哈希匹配。只用本轮新私有目录；不触碰真实账户、模型调用或用户配置。

**FACT**：官方 Node 压缩包的 SHA256：Linux ARMv7 `91ea7b35edf17d351177da671ea8b40ee8e42d83f6397ab1b66767e50c7d87a9`；macOS ARM64 `1c3a9e78da501bbc1f0c99fbbb69bb7c722bc7a9bf30128b21ea502f3905892a`；macOS x64 `41796082f45db51738d1902cae84fa4f699ff6d2550321361424e8bfe6ea1939`。来源：[Node 官方校验文件](https://nodejs.org/dist/v22.19.0/SHASUMS256.txt)及本包同名快照。Node 下载属于准备阶段，不算被测 fd/rg 的下载。

## 可复制命令

```sh
# packet、node、engine 指向执行者已校验的本地绝对路径。
# task 必须是本轮独立系统临时根；下列输出子目录必须尚不存在。
python3 "$packet/run-external.py" arm32 "$node/bin/node" "$engine/pi-apk" "$task/fd-result"
python3 "$packet/run-external.py" arm32-rg "$node/bin/node" "$engine/pi-apk" "$task/rg-result"

# 在真实 macOS 执行这一行，不在 Linux 代跑。
python3 "$packet/run-external.py" macos "$node/bin/node" "$engine/pi-apk" "$task/macos-result"
```

**FACT**：脚本先断言真实 Python 操作系统/架构，再用真实 Node 输出断言 `process.platform/arch/version`；不接受参数注入的身份。ARM32 Linux 要 `armv7*` / `armv6*` 且 Node `arch=arm`；macOS 要 `darwin`。Linux ARM64 的 32 位兼容运行不能冒充实际 ARM32 系统。来源：`run-external.py:1` 起的前置断言。

## 输出与判断

| 编号/入口 | 必交输出 | 通过条件 | 保持 UNKNOWN 或失败 |
|---|---|---|---|
| 033 fd 与 rg 各一次 | 各自 `run.json`、stdout/stderr、`guard/arm32.json`；真实 OS/arch/Node/Python；PID/PPID/PGID 样本 | 返回 undefined；实际 warning 包含包管理器建议；fetch 尝试数组为空；退出 0、无超时、观测后代为空 | 缺真实 ARM32/固定 Node → UNKNOWN；试图下载 x64/无 warning/超时/残留 → 失败 |
| 038 macOS 一次 | `run.json`、stdout/stderr、`guard/macos.json`；真实系统版本/Node；终止前后 ps；sentinel 状态 | 真实 `/bin/sh` detached 进程组含 `sleep 600; next_step`；调用固定 `killProcessTree`；退出 0；before 含实际成员；after 为空；无 next-step sentinel；外层观测后代为空 | 缺 macOS → UNKNOWN；sentinel 出现、进程残留、超时或 before 无有效成员 → 不通过 |

**INFERENCE**：一次真实 macOS 样本可核验本次停止组与后继命令判据，不能证明所有调度竞争下绝无竞态；依据是固定实现 `shell.ts:240-254` 明确 best-effort。若后续同平台重复样本出现 sentinel，将推翻该次范围内的可靠性判断，须保留红例交原 owner。

**UNKNOWN**：目前没有实际目标平台的上述输出。所缺是可用 ARM32 Linux/macOS 执行环境及执行者回交的完整原始输出、哈希和清理记录；完成后交 C1 合并原两行，不能仅凭本任务包提升状态。归档复核后执行者只清理自己的新临时根；旧审批拒绝目录不触碰。
