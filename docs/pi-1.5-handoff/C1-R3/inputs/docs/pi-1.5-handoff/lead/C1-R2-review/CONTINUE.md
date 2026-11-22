# C1与C3下一步交接

**INFERENCE（模型建议）**：C1采用ChatGPT gpt-6-astra/xhigh；C3采用gpt-6.1-terra/xhigh。无需提高档位来解决执行权限。下面分别复制给对应会话，不新建并行设备操作。

## 给C1：C1-R3

```text
继续PiPocket C1，根F:/workspace/pi-mobile，交付docs/pi-1.5-handoff/C1-R3/。先读AGENTS、PROJECT、MEMORY架构约定、TODO、C1-R2/REPORT、COVERAGE-ROWS、OPEN-ITEMS、REPRO及lead/C1-R2-review/REVIEW。用户最新授权优先。
1. 核对双仓状态、输入完整哈希。报告的旧C3-R2 README已由leader找到并核对前后哈希，不再列此材料缺口；原失败日志保留。只在新的系统临时隔离副本开发，不改共享App、桌面.pi、只读feature-book。
2. 沿C1-R2/REPRO的已验证基线逐步check/apply：W3资产→W4v2→stable→C1v1→空重放保护→R2产品delta及最终tests；startup/C3状态/C2资产独立记录组合，不全量覆盖files。核对七个结果文件与当前交付哈希。
3. 以现有134行30本地满足/55部分/49未知为起点。保留所列本地断言范围，逐条推进剩余断言，优先处理原优先级高且无需真实账户或设备的项。每行写实际输入、执行入口、响应、次数、原始证据、剩余条件与负责人；同一实验覆盖多行须解释各行命中的条件。不能仅改状态标签，也不以重复304次旧重放代替新缺口。
4. 真实适配器、类型声明、配置实现必须实际调用/编译；本地受控传输不称厂商接受，宿主SettingsManager不称Android页面验收。历史partial当前没有持久化，除非本任务有明确需求及上游契约依据，不扩展新持久化功能来掩盖范围限制。新增缺陷先保留真实复现，再最小修复。
5. 真实OAuth缺授权时列出服务URL/metadata、账户同意、回调及受保护工具所缺材料；不索取用户密钥、不自行授权或计费。继续可独立执行项目，不让账户缺口阻塞本地工作。
6. 将C3-INTERFACE和c3可执行夹具绑定最终补丁/资产哈希；C3负责EngineService、设备运行，不竞争改其文件。仅补丁相容检查不能关闭最终组合运行。原C1-R2的63文件检查不含C3状态/startup或C2资产，明确注明。
7. 修改后跑受影响真实帧、空目录拒绝、必要host/type/protocol专项；冻结最终源码再做零问题analyze及完整逻辑套件，记录实际数目。代码未变且已有充分证据的项目不机械重做。交补丁、逐行表、日志、复跑脚本、完整SHA和明确未关闭项。
8. 所有实质结论用FACT/INFERENCE/ASSUMPTION/UNKNOWN并附来源。原C1-R2及C1/C3被拒绝清理的目录不换工具重试、不改名绕过；新任务自己的临时目录归档后按绝对路径范围清理。无需提交git；复盘已有规则足够则不增加永久规则。
```

## 给C3：补入R2后验最终组合

```text
继续C3-R3原目标，不重启任务。先读lead/C1-R2-review/REVIEW.md及C1-R2/C3-INTERFACE.md、PATCHES.json、REPRO.md，核对输入SHA。
1. 在自己的最终候选隔离副本核对已含C1v1与leader空重放保护；已存在不重复叠加。随后check/apply C1-R2/patches/C1-R2-chat-reducer.patch（60da8e418618a90ae08aa9e1fecef46acaf1d6e512b695519c8d199cdd01c6aa）及C1-R2-tests.patch（b9742a5c877875e51ad5f2c192e54e25654556ff2238f920323d83c0a096e7f7）。冲突回源合并，不force覆盖。对齐七文件结果，记录与C3状态/startup的最终组合。
2. 使用C1-R2归档真实多工具六案及旧304次重放验证。冻结实际候选后运行analyze、完整逻辑及受影响runtime；不能拿C1单独63/63或leader此前C3组合62/62、33runtime代替新组合结果。
3. 用c3目录提供的真实CLI自检夹具验证最终App：同名不同ID工具的partial图文保留、成功终稿替换、abort后卡片归属、图片去重、耗时；记录EngineService实际pending/完成次数、停止重启与旧代末帧。像素截图和原始帧绑定实际APK与资产哈希。
4. 先做已授权的独立调试包及既定设备交接，不能与C2/C4同时操作同一设备；用户允许切换应用，切换后仍验包名/截图尺寸、每次点击前dump、禁系统返回键。正式覆盖恢复仍归W6-A。环境检查不通过先定位执行条件，不重复构建失败来冒充推进。
5. 保持原C3生命周期、startup、内存、两设备及精确测试记录清理目标。宿主通过不关闭Android，文字交接不关闭设备。保留原审批拒绝的目录，不绕过。交最终组合清单、原始运行证据和真实未关闭项，无需git提交。
```
