# SettingsManager专项

**FACT**：产品SettingsManager没有修改；实际入口为SettingsManager.instance，沿用ConfigStore/EngineSetup/EngineService实现。测试只把现有PathProviderPlatform支持目录指向自建临时目录，没有重写合并器、没有新增依赖。新增显式入口files/app/test/host/settings_manager_host.dart，不进入默认Flutter测试发现。

**FACT**：plain/BOM两案最终命令与退出码见logs/settings-host-final-v2.command.json；逐步原始字节、损坏备份、恢复与operation.json在settings-manager-final-v2。auth.json全部由测试创建且只有假字段；未读/复制用户实际auth.json。

|真实调用与条件|FACT断言|
|---|---|
|read/writeSettings、setNested、setValue/删除、并发同文件修改|未知嵌套键/其他键保留；普通/BOM相同|
|MCP四枚举、toolExposure、别名、codemode|url/env/headers/未知字段保留；non-override写codemode删exposure，override-only保留显式codemode；空toolExposure删键|
|非法枚举/未知server/空pattern|拒绝且原字节不变|
|save/delete假credential及route/models|其他provider、headers、models数组/未知键保留；跨文件部分失败按真实CredentialPartialFailure断言，不伪称原子事务|
|settings/models/mcp/auth损坏与恢复|拒绝写回、保留损坏备份、恢复测试输入后再次修改成功|
|项目.pi四文件哨兵|每一步复读逐字节不变；不声称项目models被引擎支持|

**FACT**：C4责任产品文件本轮不改；读C4提示词时未发现C4交付目录。新增宿主测试与C3-R2 async_runs补丁无重叠。

**UNKNOWN**：Android设置页面点击、显示、落盘和恢复仍需C3/W6的最终APK/截图证据；宿主测试不替代页面验收。
