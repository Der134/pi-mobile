# Pi 1.5 最终可派发提示词（D盘执行，2026-11-06）

**FACT**：本包收拢DS1–DS6的当前完整提示词及已知返工条件，替代旧版派发入口。D盘耐久副本在 `D:/PiAndroidDispatch/pi-1.5-final-20261106/`；仓库留同内容记录在 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds-dispatch-final-2026-11-06/`。本包是工作派发材料，功能、设备、发布通过仍取决于对应验收证据。

| 派发文件 | 本轮工作 | 执行顺序 |
|---|---|---|
| [DS1](D:/PiAndroidDispatch/pi-1.5-final-20261106/DS1.md) | 证据更正、超时Future隔离、完整原断言 | 宿主可先行 |
| [DS2](D:/PiAndroidDispatch/pi-1.5-final-20261106/DS2.md) | 复审新交付，专用模拟器真实RPC/包选择/13工具/LSP/语法来源及缺失回读 | 与1/3/4可并行，真机交6 |
| [DS3](D:/PiAndroidDispatch/pi-1.5-final-20261106/DS3.md) | 两轮身份与验收判据、进程/截图硬门及CLI正反例 | 宿主工具修正可先行，旧C/D/E停用 |
| [DS4](D:/PiAndroidDispatch/pi-1.5-final-20261106/DS4.md) | schemaDocuments实际完整消费者链/缓存/类型/九反例/真实bundle | 独立实现可先行 |
| [DS5](D:/PiAndroidDispatch/pi-1.5-final-20261106/DS5.md) | 最终组合、真实bundle/完整App检查、构建身份、APK许可范围和恢复配对 | 可准备；必要实现接收后冻结 |
| [DS6](D:/PiAndroidDispatch/pi-1.5-final-20261106/DS6.md) | 平板阶段A采集恢复、阶段B最终同包完整矩阵 | A可先行，B等5冻结及脚本接收 |

**INFERENCE｜模型建议**：均使用用户指定DeepSeek V4.1 Flash 1017，开启思考；有档位时最高可用，实际不可见标UNKNOWN。DS6必须能实际查看截图；缺图像能力在图片门暂停交leader。每份提示词均包含完整共用规范，可单独复制，不需要另外拼接旧版本。

## D盘执行方法

每次新工具命令均使用本worker入口，例如：

```powershell
& 'D:\PiAndroidDispatch\pi-1.5-final-20261106\Run-DS2.cmd' python -X utf8 -B 'D:\PiAndroidDispatch\pi-1.5-final-20261106\Verify-Environment.py'
& 'D:\PiAndroidDispatch\pi-1.5-final-20261106\Run-DS2.cmd' pwsh -NoProfile -File 'D:\PiAndroidTemp\workspaces\DS2-<本轮nonce>\task.ps1'
```

先从模型文本生成任务脚本，再用入口启动；不要把示例中的nonce占位符原样执行。含管道/百分号/复杂引号的命令写到自有脚本中，避免cmd二次解释。入口内部调用AGENTS §5.8指定的F盘Use-ProjectTemp.cmd，设置仅作用于该进程及子进程。

**FACT**：临时根为 `D:/PiAndroidTemp/temp`，隔离任务根为 `D:/PiAndroidTemp/workspaces/<worker>-<唯一nonce>`。D盘派发目录是耐久交付，不能作为临时清理目标。最终worker证据仍归档到各自F盘handoff新目录；原SDK、签名材料、固定源码和历史证据保留只读位置。本包依赖本机F盘原始输入，未包含400MB源码及全部历史证据，不能当作可脱离工作区的完整源码包。

## 已知边界与验收

**FACT**：DS2新交付的局部证据接收与勘误见 [DS2-RECEIPT.md](D:/PiAndroidDispatch/pi-1.5-final-20261106/DS2-RECEIPT.md)；未取得13工具证据不能标全部可用。DS3旧新增C/D/E存在漏检和执行阻断，修复并独立接收前不得用于设备验收。240秒只属宿主候选测试预算，不能豁免超时污染或产品性能。

**UNKNOWN**：最终schema九项消费者实现、真实13工具/语言服务、同包平板/手机和正式覆盖恢复仍需实际结果；当前手机无使用条件，平板不能代替手机。第二期文档预览和明确发送模型仍保留。

完整性见SHA256.json及仓库内PACKAGE-VERIFY.json；子进程实际落点见ENV-RUNS.json。封存清单不含自身，ZIP另在仓库DELIVERY.json记录完整哈希。执行者不得自行批准交付。
