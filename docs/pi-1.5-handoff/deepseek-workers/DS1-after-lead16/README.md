# DS1-after-lead16 交付索引

本轮任务：原 host 的 17/18/46/47 四个红例复现、归因、关闭或交预算决策；共同锁与首保存回源；
安装 guard 生命周期；最终字节复跑 settings/auth/MCP/CLI。

| 文件 | 用途 |
|---|---|
| REPORT.md | 主报告（每条结论标 FACT/INFERENCE/UNKNOWN） |
| INPUTS.json | 输入哈希、前置报告、工具链、双仓 HEAD、自有 TEMP 所有权 |
| CHANGED_FILES.json | 产品/测试改动（**均为 0**）、RFC 补丁清单、交付文件表 |
| OPERATIONS.jsonl | 每条实验的完整 argv / cwd / 开始时间 / 退出码 / 原始日志路径 |
| OPEN-ITEMS.json | 5 条未关闭项及关闭条件与 owner |
| SHA256.json | 不自包含的逐文件哈希 + 聚合哈希；双读校验见 checks/SHA256-VERIFY.json |
| checks/HOST-34-CASES.json | leader 原 34 项逐项复原（含每例自己声明的门） |
| checks/FINAL-CASE-VERDICTS.json | 四次运行的逐项归并（leader / 整套 / 一文件一进程 / 单用例独跑） |
| checks/BUDGET-ANALYSIS.json | 首次保存的真实耗时、阶段时间线、成本归因、guard 生命周期 |
| checks/source-extraction.json | 共同源码哈希 + ZIP 完整性 + 成员安全 + 解包结果 |
| checks/ANALYZE.json | 最终候选字节的 dart analyze（No issues found） |
| checks/ABORTED-RUN-attempt2.json | 第二次整套中止的诚实披露 |
| checks/EXTERNAL-DELETION.json | 我的 TEMP 内目录被外部删除后按冻结资产重建的记录 |
| patches/ | 2 个 RFC（产品 flush 取舍 / 仅两条解包用例的预算）+ 后像，**均未应用** |
| interleave/ | 复用并适配的 CLI / MCP 交错探针与其结果 |
| *.py, *.ps1, *.dart | 全部实验脚本，可据此复跑 |

## 一句话结论

17/46 是真实成本超预算（真实解包 21,951 文件 / 356 MB，热缓存 81.8–118.2 秒、冷 >120 秒）；
18/47 是同 isolate 里上一次未完安装的受害者（单独跑均通过）。没有第四类锁缺陷。
预算是否放宽、以及是否接受 staged-fsync 的产品改动，由 leader 决定，本 worker 未自批、未改候选字节。
