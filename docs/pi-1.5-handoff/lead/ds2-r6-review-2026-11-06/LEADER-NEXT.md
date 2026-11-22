# 可直接交给 DeepSeek Leader 的续做正文

继续担任当前 Leader。先读同包 REVIEW.md、VERIFICATION.json 和 corrections/；不把本复审当成产品/发布批准。原完整交接仍在 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-leader-handoff-2026-11-06/HANDOFF.md`；本补充将 DS2 最新来源更新为 R6，原 R4/R5 接收未知及过时摘要只保留历史。所有动作继续遵守项目 AGENTS；不要重复安排 DS5/DS6 返工。

1. **收件**：核R6清单 `ef202e20dc78d6654f387db4e888a9f7e9ab7d8ce3b2b23ecdeab1617e8dd43a` 839项和父R5；复用本包双读结果前再次确认清单未变。接受文件、接受产品输入、关闭功能、同意清理分别记录，不合并成一个 PASS。
2. **产品输入审查与隔离组合**：回源六个Dart改动、lens JS、解包/链接/信任门、NOTICE、双通道堆与源码/APK对应；核已有 analyze/logic/runtime原始日志的实际输入和外部夹具。在必要静态/宿主门满足后，可以接为“允许隔离组合，设备门仍开放”的候选，结合已接收DS1/DS3/DS4生成专用测试组合。不要等所有设备行先绿才产测试包，也不得以候选冻结替代功能通过。版本分配、实际哈希和可恢复身份由你统一管理，不能复用已占用的asset17换字节。
3. **优先诊断生命周期阻断**：只用新任务独占模拟器和本地faux，不操作实体平板/未知包，不重启共享ADB。不改LSP/堆/样本/超时来掩盖卡死。固定源码、APK、配置、样本、主机负载和启动顺序；从原日志定位 `_bounded`、`_observeStartEffect`、`platform.startForeground/stopForeground`、marker/effect串行队列、generation/stopIntent、真实PID/子进程与native FGS回执。记录原始时间线，做一个能区分“全新冷启”和“停止/重启后”的对照。异常发生前后保留截图、帧、日志、进程和队列状态；若仍无法归因，报告UNKNOWN而非环境免责。按假设做最小修复并同判据复测，不单纯扩大超时或强行清barrier。
4. **恢复实际输入和会话门**：新nonce、独立空会话、本地faux/model/cwd/leaf、预期资产与脚本身份必须核对；composer聚焦后输入短ASCII，发送前重新dump逐字符确认。内容不等则零发送。`/probe-state` 真实页面往返和受控请求终态通过后才跑完整矩阵；不能直接由VM业务调用绕过页面。
5. **重建D1原始证据**：每次尝试唯一目录、事件文件、run_id/nonce/session；成功或失败结束即复制到新交付，校验哈希与必要事件后再下一轮。不再覆盖 `mark-late2-events.jsonl`。丢失流可以由新完整样本替代，但必须明确新身份；旧派生摘要不升格。保留工具请求、真实响应/isError、诊断重试、实际写入/恢复与最终哈希，不能只匹配事件数量。
6. **D2/D3/D5/D6逐门补证**：保持13行expected，真实诊断identity后实跑defer/suppress/refresh/restore；原未预激活夹具 `ff9b68785e6dcc1f3543f9702d824a1dca6b0047b916c861c82cd450b47de725` 必须原路径运行、不以适配版顶替；LSP冷/热启动和首次响应时序、RSS序列、六包加载、真实资源不足终态按原判据取证。原noUnusedLocals/样本修正只证明输入前提修正，不保证identity必然返回。不要把isError=false且LSP未确认当作诊断成功。
7. **清理**：检查 `raw/tooling-r6/`、原夹具、构建入口、原始失败及所有唯一材料能否从耐久交付复现；确认无其他活跃消费者后才按精确归属路径清 `D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9`。单纯接收R6清单并不等于目录已无唯一材料。不得批删其他DS根或重试过去被拒删项。设备包、端口、AVD与数据按各自所有权单列，复读并记录实测；主机根保留或清理都写真实状态。
8. **最终交接**：新目录报告逐项给原id/owner/状态/缺失证据和执行入口；产品补丁与测试/夹具适配分开，按固定字节重跑并提供独立复审。最终设备、正式高版本同签名恢复与134行状态仍按完整交接门；未经实证不关闭。

**INFERENCE 推断｜执行模型**：DeepSeek Leader建议思考开启；档位若真实可选用最高可用档，不可见记UNKNOWN。生命周期修改涉及跨代、队列和native异步回执，可让具备强推理与本地工具的ChatGPT模型做独立代码审查；具体模型由当前入口实际能力决定，不虚构运行档位或审查完成。此文件为给现任Leader的续做说明，不重新派回DS5/DS6。
