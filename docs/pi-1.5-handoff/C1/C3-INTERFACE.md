# C1-v1 给C3的接口与验收要求

**FACT**：C1补丁只改chat_reducer.dart及原始帧重放测试，未改EngineService。基线、补丁完整hash和文件hash见REPORT.md、VERSIONS.json、CHANGED-FILES.json。

1. 在C3隔离最终基线上先check再apply本补丁。若chat_reducer.dart已变化，先对照CHANGED-FILES的beforeHash与当前文件；比较后合并，不全量覆盖files/。startup候选由C3单独维护。
2. 实际启动最终App，断言目标包名与截图尺寸；每次点按前重读界面。运行本地假凭证/SSE探针，覆盖500KiB参数、参数流abort、工具部分文字/图后abort、断流与后续新请求。观察工具卡唯一、在飞/中止/耗时及部分文字和图片可见。
3. 从真实EngineService记录每个id的完成次数、settled前后pending数量、旧代退出/stop/restart后pending清理；旧进程末帧不得改变新代。C1的客户端pending=0不能代替这些App内部证据。
4. 核对App SettingsManager实际改全局一项MCP暴露后，url/env/headers/未知键保持；项目配置只读且hash不变。C1的引擎读取不变hash仅关闭只读启动边界。
5. 截图及原始帧绑定实际APK hash、引擎assetVersion13/pi1.5.0与pi.tgz完整hash。正式覆盖安装由W6-A完成恢复验证后进行。

**UNKNOWN**：C1专用x86_64 AVD的ARM64 native bridge未能解析libz.so.1，所以没有最终App设备通过证据。C1没有将此归因于EngineService或上游引擎。无须重复其已关闭的纯逻辑/发送层矩阵；需补的是上面实际App接口与画面证据。
