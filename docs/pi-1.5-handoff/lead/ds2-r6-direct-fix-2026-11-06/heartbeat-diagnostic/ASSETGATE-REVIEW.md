# Asset gate R2 独立审查

**FACT**：受审补丁 `fsync/assetgate-r2-product.patch` SHA256 `813597672262f4d205a3ebbfb99afb852e8ed2ec3da413e14bf35d2cb833a402`。测试绑定的候选 `app/lib/engine_service.dart` SHA256 `ef26baa91a0035de4e08c5bbe1f852f978a7bebd13c76f2475b6917f309e71ab`、`app/lib/engine_asset_transaction.dart` SHA256 `7b151df2fab83974215408a6d4351ce8e68d620540a6eb4c7ef615272628313f`。

**FACT**：`EngineSetup.assetsStatus`、`piCli`、`extractNpm` 会调用 `recoverBundle`；有效 journal 允许恢复删除当前 pi/npm，重命名旧目录并删除 journal。R2 的 `withAssetRead` 允许多个读者并发，而 `recoverBundle` 的 `_installing` 只针对安装，未串行化两个恢复。

**FACT**：`assetgate-recovery-probe.dart` 在独立 D 根调用实际 `EngineAssetTransaction.recoverBundle`，每次构造有效 journal 和旧/新 pi/npm canary。`ASSETGATE-RECOVERY-RED.json` SHA256 `7555003c1c8b1ccc2d45d8d324e4efdfac132f8a132f5d379c9faa846edbcdab`：20 次同实例并发，20 次至少一个操作抛系统路径或访问异常；20 次顺序对照全部成功。40 次最终均显示 old/old，journal 不存在。该证据**不证明数据丢失**，不代表真实设备或页面入口已运行。

**INFERENCE**：不能接受 R2 为恢复串行、全局资产保护或最终发布门。可把页面安装与直接进程等待保护当作候选局部能力，仍须合并并实测同实例恢复单飞，以及安装、重置、启动和原调用者的互斥；任何后续代码变更须重新绑定测试字节。

**INFERENCE**：`restart` 直接排队而不增加 `_pendingStarts`；在 `_stopInternal` 同步通知 stopped 与 `_startInternal` 之间，监听器可能预约资产修改并拒绝原重启。是否真实发生须真实生命周期/进程夹具红绿验证。

**UNKNOWN**：Android 故障恢复、独立实例互斥、脱离的后台 runner 存活或文件读取、强制中止后的恢复、跨设备行为。要关闭分别需要同一冻结包的实体设备证据、实例间互斥设计、可验证的后台任务所有权及实际故障注入；不得通过终止未知用户进程取证。

**FACT**：两个自有实验根已在归档证据后逐路径验证无 reparse point、删除并复读不存在，见 `CLEANUP-RECOVERY-PROBE.json`；未改作者候选树，未操作设备或读取凭据。
