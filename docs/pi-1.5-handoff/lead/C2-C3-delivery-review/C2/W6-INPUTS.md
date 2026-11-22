# C2 可接收的最小 W6 输入

| FACT：输入 | 固定身份与可用范围 |
|---|---|
| 候选归档 | C2-R5/lens-assets-candidate.tgz；13,596,608 B；SHA256 `6563b91213bb4135591b174bc9df322b8f6bd6487da1c7adbbf57247bf97f0ed`；1,674文件 |
| 逐文件清单 | C2-R5/lens-assets-candidate.json及handoff-20261105/lens-assets-manifest.json；已回算全匹配 |
| 完整产品补丁链 | R4/resume-20261105/lens-android-lsp2.patch → R5/lens-android-realpath.patch → R5/lens-android-lsp-cold-cache.patch；不能漏第一步 |
| 原 npm 输入 | C3/fixed-npm.tgz；SHA256 `44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5`；lens4.4.8 |
| LSP输入 | TypeScript5.9.3、typescript-language-server5.3.0，固定归档、integrity及SHA在候选元数据；本轮未取latest |
| native CLI另项 | C2-R4/resume-20261105/artifacts/libast_grep-apk.so；SHA256 `ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def`；不在候选tgz内 |
| 安装草稿 | R5/handoff-20261105/lens-assets-draft.patch，SHA256 `955709046f061fe5b74f9f2a76097813e4d695bf09363bfae0bb2e75345161f1`；尚未接产品启动 |
| 准确基线 | C3-R4 v2源码ZIP `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`，资产13/1.5.0；其他基线需重新检查 |

集成顺序和验证门槛：

1. 对照各输入SHA，在隔离候选中使用完整三补丁链；检验patched index.js与已验证候选字节相同。
2. 决定并实现独立资产根、扩展真实路径、TOOLS_DIR、Node入口、托管`.bin`映射和native CLI路径，避免与用户既有lens登记重复。
3. 将安装草稿接到实际启动/恢复入口；验证异常不替换好资产、真实两版本升级、坏/缺文件恢复、进程运行时的资产切换和所需权限。
4. 在同一组合重新运行项目规定的analyze/逻辑检查，并构建绑定源码与资产的APK；核镜像、交付及拉回APK。
5. 逐项执行TOOL_MATRIX的13行与冷/热、defer内存/恢复、可信边界及生命周期；再按约定设备队列完成手机和平板。
6. 按最终实际APK核对Node/CLI/grammar及notice闭包；候选license映射只作索引。

**UNKNOWN**：schema修复资产14、C3后续补丁及C4改动合并后的真实候选尚未经过C2验收；以上门槛缺任一对应证据，仍需按相应能力标未验证，不以“交付已收”代替。
