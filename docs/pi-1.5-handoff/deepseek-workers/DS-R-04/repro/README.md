# repro/：DS-R-04 的 DS5 阶段A 复核脚本

- 50-ds5-identity.py：交付清单两遍核验/排除/未列文件
- 51-ds5-evidence.py：派发包与固定输入、交付内输入、DS4 ZIP、operations clean/scan、cleanup
- 52-ds5-assets.py：source pi/npm 与 asset17 逐成员 diff、DS4 bundle 对比、npm 计数
- 53-ds5-apk.py：APK 哈希/内资产/ABI/内 bundle 与 DS4 ZIP 对比、npm 结构/版本初查
- 55b/56：独立 CLI 运行（pi --version/--help、npm --version）、runtime/源码补丁回放、证据字段
- 57/58：模型/清理记录、npm 分区、source manifest 复算、DS4 source patch 证据
- apkcheck-ds5.ps1：aapt2 badging + apksigner verify（只读）

脚本只读 F: 固定输入与 DS5 交付；路径按本轮 D 根适配。
