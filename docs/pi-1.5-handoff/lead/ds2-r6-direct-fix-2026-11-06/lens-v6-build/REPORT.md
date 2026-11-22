# lens v6 独立模拟器诊断包

**FACT｜交付**：`pipocket-lens-v6-diagnostic-debug.apk` SHA256 `0a78a8e03b67a6b221c8c0548a0d53cf09b3e14be849f6c86b61dfe3ec3814e7`，独立包名 `com.pipocket.pipoc.codexlensv6.debug`。包使用本任务新生成的调试签名，构建源和交付包双次回读一致（`APK-VERIFY.json`、`apksigner.stdout.log`、`aapt.stdout.log`）。

**FACT｜输入与构建**：基于先前已构建组合源码：FINAL16 + DS2 R6 六产品补丁 + 生命周期时序补丁 + 会话目录链接补丁；本次仅替换 v6 lens 归档和清单，并调整隔离构建身份，未叠加资产门或 npm 入口校验候选。复制前核对组合源码 83 项哈希；逐文件复制后额外核对内容和非硬链接（`PREPARE.json`、`COPIES.json`）。

**FACT｜资产**：v6 lens 归档 SHA256 `982189f307474cb06631ad91f6b239f01d26d3de0b581b93b16c33fac6ffdd5a`、清单 `906f6c9e3032f53001b40722a9cabc977d64c69fc5ca270b7120eb5c179b54e2`，归档 1,691 文件逐项与清单一致；APK 内五项引擎资产与三个 arm64 原生库均与构建源哈希一致。引擎 assetVersion 16 / pi 1.5.0，lens 清单 version 5；均不是最终版本分配。

**FACT｜验证与失败**：离线依赖解析、`dart analyze lib`、离线 debug 构建均退出 0，构建输出含 `Built build`；APK ZIP 完好、签名与包名校验通过。准备首轮曾将归档内 index 路径的 `package/` 前缀漏写而停止，未开始构建；修正后用新隔离目录准备，首轮目录保留在同一 D 盘任务根中。

**UNKNOWN｜诊断范围**：未操作设备；真实 Android 原生链接、身份校验、LSP 和 13 工具仍需单独测试。本包不代表安全审查通过、正式签名、覆盖安装或发布认可；只按 leader 的设备安排用于隔离模拟器诊断。
