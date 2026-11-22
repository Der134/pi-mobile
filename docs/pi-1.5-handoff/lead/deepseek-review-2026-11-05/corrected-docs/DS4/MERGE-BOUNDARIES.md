# DS4 合并边界与 DS5 资源登记方案（步骤 10）

> 结论先写：DS4 **没有新增 App 产品补丁**。本轮 DS4 复核并重建的是"冻结待审核候选"的后像：
> C4-R2 三产品+三测试补丁（602 文件）与 C4-R1 powerline RPC 包补丁（后像 006a9b6d…）。
> DS4 的证据是"这些后像在自有副本上可重放、可复算、可再验证"，不是新功能。

## 1. 与 DS1（settings 共同锁 writer）

**FACT**：DS4 未改任何 settings 写入口；`SettingsManager`/`ConfigStore` 字节未变（P5a 602 文件清单只含 3 产品文件 + 3 测试文件差异）。
**FACT**：powerline 包内 `writePowerlineOptionSetting`（index.ts:650 附近）会写 settings.json，这是 C4/R1 已知的并发写者；
DS1后续交付为 `product-app-settings-lock.patch` 与 `product-powerline-common-writer.patch`；leader已发现启动失败退路绕过共同锁和锁拒绝后helper不退出的反例，当前不批准合并。旧 `config-settings-common-lock.patch` 只作历史草稿，不作为最终实现。
**合并规则（给 DS5）**：
1. 以 DS4 交付的 `powerline-index.after.ts`（SHA 006a9b6d…）为基线；
2. DS1 只允许改**同一后像里的 writer 调用点**（把直接写文件改为提交给 App 的 SettingsManager 通道/共同锁）；不得重排 RPC 队列/stash/editorText/widgets/启用门禁/会话/草稿逻辑；
3. 合并后必须重跑 DS4 的 P4 六场景（queue/stash、state、widgets-off、queue-boundaries、disabled、重启），因为 writer 改动可能影响 `/powerline` 禁用回写与偏好；
4. 冲突面：`index.ts` 的 settings 写点 vs DS4 的 `publishRpcState/publishRpcQueue/showSelectOverlay` 分支互不重叠，但需逐块 check/apply。

## 2. 与 DS3（chat_page.dart）

**FACT**：DS4 重建的 `app/lib/chat_page.dart` 后像 SHA = `21f5729bbc6d929d0a4fb07150bb58ec1f3eb062eaa22c3501ca3f94c70a6b8e`；
基线（C3-R4 v2）SHA = `df3efee254bb090ae51ec8bd9b5a470da52b325761f56b3fd95ef4d6b51ff095`。
**FACT**：该文件差异仅为模型选择器生命周期（等 `ModalRoute.completed` 后 dispose searchCtrl），不涉及流式终态。
**合并规则**：
1. DS3本轮明确无产品补丁；先保留DS4/C4模型选择器修复。仅当后续DS3另有经leader接受的产品增量，才按其前置哈希逐块合并，不虚构当前存在的chat_page补丁；
2. 冲突时以"两者意图都保留"为准：模型 picker 的 completed-wait 与 DS3 的终态/取消路径不得互相删除；
3. 合并后的 chat_page 必须重跑：`test/runtime/model_picker_lifecycle_test.dart`（DS4 已在 602 源上 exit 0）+ DS3 自己的终态测试；
4. 若 DS3 的改动使 `_pickModel` 结构变化，必须由 DS4 返工项确认而不是静默丢弃 completed-wait。

## 3. 与 DS2（EngineService / package-manager / lens）

**FACT**：DS4 未改 `engine_service.dart`（602 文件清单中它未变化）；lens 的原生/ABI 缺口归 DS2。
**合并规则**：
1. DS2 的引擎 package-manager 改动与 powerline 包补丁在合并时需要确认：包安装路径/资产解包不覆盖 `pi-powerline-footer/index.ts` 的后像；
2. powerline属于独立npm扩展资源，不在W3 pi.tgz内。DS5从DS4后像加经leader接受的DS1 writer增量生成实际扩展消费资源，交该资源摘要与运行入口；引擎pi.tgz另以真实schema14为基础合route等增量，两类资产不能混同；
3. lens 工具矩阵证据由 DS2/DS6 补；DS4 只保留注册/加载事实。

## 4. 与 DS5（唯一集成、真实 asset15）

**FACT（可登记值）**：固定六包在 `C3/fixed-npm.tgz`（SHA 44fdbe62…dc5）中路径与字节如下（DS4 已逐包 hash）：
- `npm/node_modules/pi-web-access` 0.46.0，entry `dist/index.js`
- `npm/node_modules/@juicesharp/rpiv-ask-user-question` 2.15.0，entry `index.ts`
- `npm/node_modules/@juicesharp/rpiv-todo` 2.15.0，entry `index.ts`
- `npm/node_modules/pi-lens` 4.4.8，entry `dist/index.js`
- `npm/node_modules/pi-powerline-footer` 0.22.0，entry `index.ts`（须为后像）
- `npm/node_modules/pi-subagents` 0.84.0，entry `bundle/index.js`
具体 entry SHA 见 `FEATURES.json` 的 `packages.<name>.package.entrySha256`（本报告不做全文重列）。

**DS5 登记方案（DS4 建议，不改用户 package 选择）**：
1. 资产内六包版本保持上述固定值；powerline 条目用 DS4 后像替换原 0.22.0 index.ts；
2. 资产的 `engine_manifest.json` 只声明 pi 版本/assetVersion，不声明扩展清单；扩展可见性仍由用户 settings `packages` 决定 —— 本轮**不**改用户选择；
3. 若 DS1 合并了 writer 增量，powerline 后像 SHA 会变：DS5 必须用新的合并后像重打，并重跑 P4 六场景 + 本报告 P5b 闸门；
4. 引擎pi.tgz必须以已核真实schema14资产（SHA256 `b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801`）为基，合经接受的局部route等补丁后真实重打新assetVersion。DS4原W3输入只绑定其历史实验，不能覆盖schema九反例修复；
5. DS5 交付前必须提供：引擎pi.tgz/manifest/assetVersion与schema provenance；独立扩展资源SHA和实际powerline入口SHA；资源选择/安装路径与设备运行时读回。原C3/fixed-npm.tgz只读，不能整包覆盖用户npm目录或误换提供npm CLI的app/assets/engine/npm.tgz。三组来源分别验证，改文档不等于已完成部署。

## 5. 与 DS6（唯一设备）

**FACT**：DS4 零设备操作（未 adb install / reverse / run-as / 前台切换）。
设备步骤与断言见同目录 `DS6-DEVICE-STEPS.md`；DS4 提供的可复核夹具：
- P4 六场景脚本（TEMP 内已归档清单见 REPORT “交付与复跑”），可在 DS6 批准的主机侧重跑，不触碰设备；
- 44 路径与两行消费者证据（`FIELDS-44.json`）。

## 6. 明确不在 DS4 范围

- 不新增编辑器/供应商/配置开关；不引入第三方依赖；
- 不改 `pipocket/` 共享仓、旧 handoff、桌面 `.pi`；
- 不重写 C4 历史证据；C4-R1/R2 原件保持只读；
- 共同锁实现、large/流式终态归因、lens 安装/升级、文档管线均非 DS4 职责。
