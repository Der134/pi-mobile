# 固定版本复跑

**FACT**：以下入口与参数来自已执行的 npm-ci.json、各 *-command.json 和 runtime-commands.json；未要求取 latest 或改变测试 expected。

1. 在新的系统临时目录解压 `docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz`。先验证 SHA256 为 `1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3`；固定顶层为 `pi-f9a26365568127461c47a07a37dcb42c140a3ac5`。
2. 在该官方源码根执行 `git -c core.autocrlf=false apply --check <本目录/schema-nine.patch>`，随后去掉 `--check` 实际应用。用 source-changes.json 的 after SHA 校验 11 个输出文件，或与 source-overlay.zip 逐字节比较。
3. 执行 `npm ci --workspace packages/schema --include-workspace-root --ignore-scripts --no-audit --no-fund`，再执行 `npm run build --workspace packages/schema` 与 `npm test --workspace packages/schema -- --reporter=dot`。预期构建退出 0、8,732 通过与 17 跳过。安装使用原 package-lock，不添加版本或执行安装脚本。
4. 执行 `node <本目录/run-suite.mjs> <官方源码根/packages/schema> <新的结果.json>`。预期 4,213 项、差异 0、分歧 0，watched 九项的 expected/actual 全部相同。
5. 将本目录 candidate 的 pi.tgz 解压到另一个隔离目录；先核 SHA `b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801`。执行 `node --disallow-code-generation-from-strings <本目录/run-suite.mjs> <官方源码根/packages/schema> <新的运行结果.json> <解压目录/pi-apk/node_modules/@earendil-works/pi-schema/dist>`，同样应为 4,213 项全符合。
6. 执行 `node --disallow-code-generation-from-strings <本目录/runtime-check.mjs> <解压目录/pi-apk> <新的消费者结果.json>`。预期 11 组循环、22 次本地 faux 响应、fetchCalls=0；该脚本把实际校验错误与工具是否执行逐项断言。

**FACT**：本轮使用 Node v24.21.0；完整 argv、退出码和日志在本目录。独立审查的中间源码/脚本及红绿输出保存在 evidence 下；其中历史命令的临时绝对路径作为原证据保留，主复跑入口使用上述显式参数。

**UNKNOWN**：这些步骤不构建 APK、不操作设备。最终候选仍须原来的 App 与手机/平板检查，并绑定 assetVersion 14、资产 SHA 和包内 pipocket-patch.json。
