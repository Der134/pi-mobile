# DS1-after-lead16-R3 计划（ds-plan-loop）

目标：把 R2 隔离入口的**所有权判定与生命周期控制**做成可证明的正确行为：父代必须是当前同代、观测失败不得当空表、短命中间父的后代确实受控（Job Object + 握手），并保留旧八场景证据。

## 步骤与验收

| # | 动作 | 验收 |
|---|---|---|
| 1 | 经新入口核环境、建唯一任务根 | checks/ENV-VERIFY.json PASS |
| 2 | 复现本包 check-ownership.ps1 / check-root-exit.ps1（改路径到本轮副本） | 两个 JSON 与包内结论一致 |
| 3 | 把 DS1-root-exit.patch apply 到 R2 副本（check→apply→Parser0） | apply --check 0；后像哈希记录 |
| 4 | 真实根进程非零验证（stub runner exit 99）+ 缺值门（受控状态） | 99→6、0→0、null→6 |
| 5 | 修 Add-OwnedDescendants：核当前父代 CreationDate 同代 + 子代时序；伪父复用反例 | 复现旧缺陷；修后不纳入、不 kill |
| 6 | 观测失败/根身份缺失不得当空表、不得 cleanupVerified=true；异常路径也收尾 | 失败→非零 8 + 证据；无遗留活根 |
| 7 | Job Object + 握手：短命中间父退出、叶子存活场景 | 叶子仍在 job 内并可终止；exit 124；job ActiveProcesses=0 |
| 8 | 清理失败出口 7（受控：禁用 job + 逃逸子进程） | exit 7 + 明确原因 |
| 9 | 回归旧场景代表（0/1/2/4/124）+ 真资产单例 + 后续新进程受害者 | 与原结果一致，分列报告 |
| 10 | +8 秒写入观察归档被观察文件本体与前后哈希/采样时刻 | checks/WRITE-OBSERVATION/ |
| 11 | 窄补丁 R2→R3 + 后像 + 原断言 + DS5 使用范围 | git apply --check 0；原测试文件哈希不变 |
| 12 | 重封绑定最终清单 + 清理自有根（原始 stderr 入档） | 核验记录 manifestSha256 = 最终清单哈希；目录消失 |

## 硬边界
不改产品/共享/设备/旧封存；不自批；不跑 9 文件整套；120 秒门不动。

---

## 执行结果（收尾补记）

| # | 动作 | 状态 | 证据 |
|---|---|---|---|
| 1 | 环境与任务根 | 完成 | checks/ENV-VERIFY.json PASS |
| 2 | 本包两个检查脚本原样复现 | 完成 | checks/REPRODUCTION-PACKAGE-R3.json（缺陷与 leader 记录逐项一致） |
| 3 | DS1-root-exit.patch 语义并入 R3 入口 | 完成 | checks/ROOT-EXIT-R3.json（99→6、null→6、0→0，parser 0） |
| 4 | 真实根进程非零 | 完成 | r3-root-exit-99 exit 6（合法 machine 事件 + 真实根 exit 99） |
| 5 | 父代同代校验 + 反例 | 完成 | checks/OWNERSHIP-R3.json（A 不纳入/不 kill，B 纳入，C unproven，D 拒绝） |
| 6 | 观测失败/身份缺失硬拒绝 | 完成 | r3-process-query-fault exit 8；代码路径 + 受控状态 |
| 7 | Job Object + 握手 + 短命父 | 完成 | r3-shortparent-job exit 124，job activeAfterTerminate=0，叶子死亡，+8 s 零写入 |
| 8 | 树杀模式拒绝 | 完成 | r3-shortparent-treeonly exit 9（不宣称超时已处理） |
| 9 | 清理失败出口 7 | 完成 | r3-cleanup-fault exit 7（注入故障，明确标注） |
| 10 | 残留清理 | 完成 | r3-leftover-leak exit 0，activeAfterRun=1 → leftoverTerminated=true → 0 |
| 11 | 真资产正常/受害者 | 完成 | 92,642 ms / 218 ms，各自进程，job 作用域 |
| 12 | 写入观察归档 | 完成 | checks/write-observation/（文件本体 + 前后哈希 + 采样时刻） |
| 13 | 窄补丁 + 后像 + 断言 | 完成 | apply --check 0；后像逐字节一致；候选文件哈希不变 |
| 14 | 重封 + 清理 | 完成 | 清单绑定 5baa0042…；首次清理失败有原始 stderr |

**边界**：未跑 9 文件整套；未改产品/共享/设备/旧封存；未自批。
