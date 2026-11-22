# C1-R2重跑

**FACT**：无原临时目录依赖。输入/版本/展开依赖见INPUTS、VERSIONS、COMPLETE清单；npm包和integrity在upstream。原304次gzip与固定W1 npm archive保留在相邻C1，当前1894项已核验。每次新建系统临时目录，复制scripts/bootstrap-r2.py到新目录后执行：

```powershell
python -X utf8 '<新目录>/bootstrap-r2.py' 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1' 'F:/workspace/pi-mobile' 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R2'
```

**FACT**：bootstrap拒绝已有baseline，核对HEAD/跟踪内容hash，漂移即停；每步check/apply，独立home/agent/cwd/tmp，解包双版引擎，固定W1依赖和agent/extensions/probe-faux；不读auth.json。launch.py设置W4_ROOT/W4_CLI/W4_NODE，只使用假凭证。类型依赖从归档离线恢复并把声明路径改为新目录。

**FACT**：Node入口格式为 `python -X utf8 <新目录>/launch.py <全新日志名> <脚本.mjs>`。每脚本仅在新目录运行，不自动运行整批历史脚本。initialize、旧settings-smoke、旧final-checks等仅保留审计，禁止作为最终批量入口。

|入口|实际用途|
|---|---|
|multi-v2.mjs|CLI三同名工具success/error/abort真实帧；重新捕获不替代归档红绿帧|
|proxy-r2-v2.mjs|实际streamProxy/pi-messages大参数及12非法索引|
|protocol-r2-v2.mjs、numeric-r2.mjs|新增适配器请求与数字误分类对照|
|compaction-r2-v2.mjs|仅新阈值/扩展替代/取消，不重跑原四案|
|codemode-classifier-r2.mjs|read→codemode classify三服务族图片链|
|schema-runtime.mjs、schema-paired-r2-v2.mjs、custom-format-r2-v2.mjs、schema-options-r2.mjs|真实validator与compile选项；不运行已停止旧paired全组合|
|identity-r2.mjs、header-hook-r2.mjs、telemetry-r2.mjs、exec-r2.mjs|真实头部/扩展/Models遥测/pi.exec|
|check-types.py（直接python）|正例编译0、SDK负例3条TS2305/1|
|final-checks-r2-v2.py（直接python）|冻结最终源；新6案/旧304=150+30+120+4/空目录非零/host2/analyze零问题/logic63；源前后一致|

**FACT**：history-r2.py需要本次新multi-v2会话，再启动真实CLI副本回读。C3独立夹具见C3-INTERFACE。

**UNKNOWN**：跨机器还需同版Flutter/Dart/Windows native TS环境；package_config/package_graph须同hash，否则先比较依赖，不静默替换。Android与外部真实OAuth不在宿主重跑入口内。
