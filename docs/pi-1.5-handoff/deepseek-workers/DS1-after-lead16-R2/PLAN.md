# DS1-after-lead16-R2 计划（ds-plan-loop）

目标：把 R1 的隔离入口做成**真实出口门**并用真进程证明；重封使核验记录绑定最终清单；不重复整套调查、不改产品、不自批。

## 步骤与验收

| # | 动作 | 验收检查 |
|---|---|---|
| 1 | 经新入口核验 D 盘 TEMP/任务根 | `checks/ENV-VERIFY.json` PASS |
| 2 | 解包固定输入、pub get、重建真实夹具 | 622 文件/546,271,380 B；pi/npm 哈希 assert 通过；fixtures 6,422 文件 |
| 3 | 写入口 v2：空值/未命中/多匹配拒绝、精确锚定、自身进程身份+后代、taskkill 结果必检、缺 done/失败/超时/清理失败非零 | 脚本 parse 0 错误；空名启动前 exit 2 |
| 4 | 五种真实出口实测：成功、失败、缺 done、错名称、多匹配 | 各自退出码 0/1/6/3/4 且 summary 与退出码一致 |
| 5 | 硬超时真跑 + 哨兵进程：根进程与自身名称后代全灭、之后无写入、哨兵存活 | `checks/HARD-TIMEOUT.json`；exit 124；owned 进程 0；哨兵 PID+启动时间不变 |
| 6 | 真实资产：安装触发用例正常运行（原 120 s 门）与受害者新进程 | 两进程分别报告；不称整套全绿 |
| 7 | 交窄测试工具补丁 + 后像 + 原断言 | R1→R2 入口 diff 仅限退出/身份/清理；测试断言未改 |
| 8 | 重封：核验记录绑定最终清单哈希 | `checks/SEAL-VERIFY-FINAL.json` 的 manifestSha256 = 最终 `SHA256.json` 哈希；双读 0 差异 |
| 9 | 清理自有根：原始 stderr/退出码入档，失败即 UNKNOWN 不重试 | `checks/CLEANUP.json` 含原始 stderr 路径；目录消失复读 |

## 硬边界
- 不跑 9 文件整套、不改产品/共享/封存、不操作设备、不读凭证、不派 worker。
- 240 s 不当作性能通过；120 s 原失败保留。

---

## 执行结果（收尾补记）

| # | 动作 | 状态 | 证据 |
|---|---|---|---|
| 1 | 经新入口核验 D 盘 TEMP/任务根 | 完成 | `checks/ENV-VERIFY.json` PASS |
| 2 | 解包/pub get/重建真实夹具 | 完成 | 622 文件 / 546,271,380 B；6,422 pristine；`checks/EXTRACT-R2.json`、`fixtures-prep-r2.json` |
| 3 | 入口 v2（出口门/身份/后代/自身保护/launcher/宽限） | 完成 | `entry/Run-IsolatedHostCase.ps1`；parserErrors=0 |
| 4 | 五种真实出口实测 | 完成 | 2/3/4/1/6 全中；`checks/ENTRY-GATE-MATRIX.json` |
| 5 | 硬超时真跑 + 哨兵 | 完成 | exit 124；owned 全灭；+8 s 零写入；哨兵存活同启动时间 |
| 6 | 真资产正常/受害者分列 | 完成 | 81,573 ms success / 173 ms success（各自进程） |
| 7 | 窄补丁 + 后像 + 原断言 | 完成 | apply --check 0；后像逐字节一致；候选文件哈希一致 |
| 8 | 重封绑定最终清单 | 完成 | `checks/SEAL-VERIFY-FINAL.json` 的 manifestSha256 = sha256(最终 SHA256.json) |
| 9 | 清理（含原始 stderr） | 完成 | attempt1 原始异常已存档；attempt2 删除成功；`checks/CLEANUP.json` |

**边界**：未跑 9 文件整套；未改产品/共享/封存；未操作设备；未自批。
