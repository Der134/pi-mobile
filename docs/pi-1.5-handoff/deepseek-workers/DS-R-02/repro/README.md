# repro/：DS-R-02 的 DS1-R4 独立复核脚本

- 30-verify-ds1r4.py：交付清单两遍核验/排除/字节（路径按本轮根适配）
- 31-extract.py：从 sealed ZIP 取 74 个 app/lib 成员 + leader test（最小骨架）
- 32-ds1-evidence.py：输入哈希、ORIGINAL-ASSERTIONS、清理/ACL、R3 原始矩阵对照
- 34-compare.py：我的独立重跑 vs 交付矩阵的语义比较
- debug-flags-adapted.ps1：交付 debug-flags.ps1 的路径适配副本（只改 entry 路径）
- run-gates-fault-safe.ps1：交付 fault 脚本的 path-only 副本（仅默认 -Root 改为正斜杠）
- run-kill-on-close-safe.ps1：同上
- run-gates-real-partB-only.ps1：交付 real 脚本的副本，Part A 段被显式跳过并标注，Part B 断言不变

所有脚本的断言/expected 未改；任何跨会话复用时只做路径适配。
