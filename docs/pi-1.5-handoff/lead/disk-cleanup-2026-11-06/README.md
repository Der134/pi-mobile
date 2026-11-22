# Pi Android C 盘清理 — 2026-11-06

## 结果

**FACT**：按用户“按照你的建议做”的明确授权，四批清理了 **28 个**已核验项目临时根，全部返回 `REMOVED`、`ExistsAfter=false`，最终逐路径复查全部不存在。完整路径见 [DELETED-TARGETS.md](DELETED-TARGETS.md)。

**FACT**：首批实际删除前 C 盘可用 **10.70 GiB**；最终可用 **63.03 GiB**，期间净增加 **52.33 GiB**。最终采样时间：**2026-11-06T04:24:16.805014+08:00**。精确字节数及 C/D/F 快照见 [FINAL-REPORT.json](FINAL-REPORT.json)。

**UNKNOWN**：后台任务与系统活动的精确空间贡献未分别计量，因此这是磁盘可用空间净变化，不是逐文件独占物理释放量。最早约 5.21 GiB 的诊断值不作为清理基线；开始删除前自行增加的空间不计入本次净增。DS2 原任务并行清理单独记录，未计入本轮 28 根。

| 批次 | 根数 | 删除前可用 GiB | 删除后可用 GiB | 窗口净增 GiB | 记录 |
|---|---:|---:|---:|---:|---|
| C1、C3、C3-R4 及 11 个设备副本 | 14 | 10.70 | 43.23 | 32.53 | [DELETE-14-SUMMARY.json](DELETE-14-SUMMARY.json) |
| direct-closeout / runtime 等收尾副本 | 4 | 43.93 | 50.96 | 7.03 | [DELETE-SECOND-SUMMARY.json](DELETE-SECOND-SUMMARY.json) |
| DS1、DS3、C1 后续及 leader 复核副本 | 7 | 50.99 | 56.79 | 5.80 | [DELETE-THIRD-SUMMARY.json](DELETE-THIRD-SUMMARY.json) |
| C4 provider / model / hint 副本 | 3 | 56.81 | 63.06 | 6.25 | [DELETE-FOURTH-SUMMARY.json](DELETE-FOURTH-SUMMARY.json) |

**FACT**：四个删除窗口的变化合计 51.61 GiB，与总体净变化不同，因为批次间及最后复测间也有空间变化。均从原始字节计算后四舍五入；1 GiB = 1,073,741,824 字节。

## 依据、保全与例外

**FACT**：删除前核对了精确 TEMP 父目录、重解析点、归属、源码及交付归档，并检查当时可读取的进程命令行与工作目录。受保护系统进程有部分字段不可读，相关工作进程未出现同类盲点。该检查不等于穷尽所有系统文件句柄。证据见各 `*PREDELETE-GATE.json` 和 review 目录的进程检查记录。

**FACT**：C1/C3/C3-R4 历史拒绝记录保持原样；本轮依据新的明确授权，原生 PowerShell 按有限精确路径删除，四批均成功。没有改用替代删除器规避当前拒绝。授权及完整命令见 [AUTHORIZATION.json](AUTHORIZATION.json)、[EXECUTION-RECORD.json](EXECUTION-RECORD.json)。

**FACT**：关键源码 ZIP、APK 和补丁已核验；额外源码、脚本、配置和证据另存 F 盘 ZIP，并逐项 CRC/SHA 回读。恢复时在 D 盘创建新的唯一工作目录，按各 `SOURCE-PRESERVATION.json` 的原路径及 ZIP 成员映射取用。

| 范围 | 保全与核验索引 |
|---|---|
| C1 / C3 / C3-R4 | [ARCHIVE-VERIFY.json](ARCHIVE-VERIFY.json)、[SOURCE-PRESERVATION.json](SOURCE-PRESERVATION.json)、[APK-COPY-VERIFY.json](APK-COPY-VERIFY.json) |
| C1 后续及 leader 复核 | [older-review/FINAL-REVIEW.json](older-review/FINAL-REVIEW.json)、[older-review/RESULTS.json](older-review/RESULTS.json) |
| direct-closeout / runtime | [stage2-review/TARGET-DECISIONS.json](stage2-review/TARGET-DECISIONS.json) |
| DS1 / DS3 | [stage2-review/ds1-ds3/DECISIONS.json](stage2-review/ds1-ds3/DECISIONS.json) |
| C4 三个修复副本 | [stage2-review/c4-review/DECISIONS.json](stage2-review/c4-review/DECISIONS.json)、[HANDOFF-DEPENDENCY.json](stage2-review/c4-review/HANDOFF-DEPENDENCY.json) |

**FACT — 核验例外**：C3-R4 的 `MATRIX.md`、`REPORT.md` 当前大小与旧清单不符，现存两份文档和原清单已单独保全于 `evidence/C3-R4-current-*`。历史清单未改写，未声称恢复文档旧版本。凭据路径、`auth.json` 和受保护 `.pi` 内容未纳入内容读取与备份，排除项在各核验记录中列出。因此不将所有原清单条目表述为全量通过。

## D 盘后续入口

**FACT**：项目入口 [Use-ProjectTemp.cmd](Use-ProjectTemp.cmd) 对当前命令及新子进程设置：

- `TEMP/TMP/TMPDIR=D:\PiAndroidTemp\temp`。
- `PI_ANDROID_WORKSPACE_ROOT=D:\PiAndroidTemp\workspaces`；每个任务在此创建唯一隔离目录。

**FACT**：Python、Node、PowerShell 新子进程解析路径和实际目录创建、读回、清理已通过实测，见 [ENV-VERIFY.json](ENV-VERIFY.json)。本最终记录脚本也通过同一入口运行，并断言了实际环境。

在 CMD 或工具的 CMD shell 中运行：

```bat
call "F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd" powershell -NoProfile
```

**FACT**：每次新建工具 shell 均须从该入口启动，已有后台进程不会自动继承。入口不改变工作目录，不自动克隆仓库，也未修改注册表或用户/系统全局环境。实际命令仍须选择项目目录或唯一隔离目录。规则已写入根 `AGENTS.md` §5.8，详见 [PROJECT-TEMP.md](PROJECT-TEMP.md)。

## 本轮未删除的范围

**FACT**：DS4 根 `C:\Users\12648\AppData\Local\Temp\pipocket-ds4-lead-review-20261106-w87iz23t` 因两处 `Content.IE5` 重解析目录目标未可靠确定而保留，见 `stage2-review/TARGET-DECISIONS.json`。

**FACT**：以下两处取证／未完全确认归属的根仍保留：

- `C:\Users\12648\AppData\Local\Temp\pipocket-bundle-v2-20261106-8f6i23ik`。
- `C:\Users\12648\AppData\Local\Temp\pipocket-bundle-v2-recovery-20261106-oo8f6e5m`。

**FACT**：DS2 根 `C:\Users\12648\AppData\Local\Temp\pipocket-ds2-after-lead16-f1ca5672` 本轮未操作；原任务已自行清理，最终复查不存在。其 `TEMP.json`、`checks/TEMP-CLEANUP-RESULT.json` 明确记录清理及退出码，快照与源 SHA 保存在 [FINAL-REPORT.json](FINAL-REPORT.json) 和 `evidence/DS2-owner-*`。不把它加入本轮 28 根。原任务的 03:57 是会话/文件时间来源的记录，不作为独立系统审计的精确事件时间。

**FACT**：其他未逐一确认的 TEMP 目录未批删；此次清理没有关闭 C4 pending、产品、正式发布或设备验收条件。

## 项目状态及证据

**FACT**：根仓库 HEAD 保持 `69ec483749f2139a548b6e2de4df968ca04e81b9`，App HEAD 保持 `7182ed947b97aba909dd39858d0ac0455b53262f`，App 已跟踪工作树干净。来源：[GIT-BEFORE.json](GIT-BEFORE.json)、[GIT-AFTER.json](GIT-AFTER.json)。

**FACT**：本轮只增补根 `AGENTS.md`、`CHANGELOG.md`、`TODO.md` 及本审计目录。原有文档内容和既有工作区改动保留。窄范围文档变更前副本、SHA 与可逆文本校核见 [DOCUMENTATION-CHANGES.json](DOCUMENTATION-CHANGES.json) 和 `evidence/`。

**FACT**：验证范围为归档、清理、磁盘、临时入口与仓库状态；没有运行 App 功能测试，也没有作出新的产品通过结论。关键审计文件完整性清单为 [AUDIT-SHA256-FINAL.json](AUDIT-SHA256-FINAL.json)，ZIP 成员校核仍以各保全记录为准。
