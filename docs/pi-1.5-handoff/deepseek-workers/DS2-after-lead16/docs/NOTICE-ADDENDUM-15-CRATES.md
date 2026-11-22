# 15 个缺常见许可证文件 crate 的闭包补充（DS2-after-lead16）

**FACT**：以下 15 个第三方 crate 在固定 ast-grep 0.51.0 构建的 **217 crate 编译集合**内（两份构建 stderr 的 `Compiling` 行集合相同，见 `checks/NATIVE-CLOSURE.json`）。每个 crate 均从固定离线 registry 的原始 `.crate` 归档复核：归档 SHA256 与 DS2/C2-R4 记录一致；归档内**确实不含**常见 LICENSE/COPYING/NOTICE 文件；`.cargo_vcs_info.json` 的提交等于下表列出的固定提交；`Cargo.toml` 的 license 表达式与声明一致。
**FACT**：上表许可文本由本 worker 重新从固定提交的官方仓库 URL 获取（HTTP 200），字节与既有候选文本逐字节一致（15/15）。

| crate | license 表达式 | 固定源码提交 | 原始 .crate SHA256 | 官方许可文本 SHA256 | 归档内许可证文件 |
|---|---|---|---|---|---|
| Inflector@0.11.4 | BSD-2-Clause | `a4a95eac75043f4bffb127c7c8ec886b5b106053` | fe438c63458706e03479442743baae6c88256498e6431708f6dfc520a26515d3 | 03d1bd5bfbee8d44651e7f57faf9e5b4eda4233f0d4eda36a716f2f0533d230b | none |
| crokey-proc_macros@1.5.0 | MIT | `a183b1472fe1e098afc150d32beb6f5f243ac0a2` | b88c4ff2d5717616c3bb4a31d06b0b241ed811c7c0c41d077d77631bee7caad0 | 7f4ff78fa7e2caac005ec01964f75971d91d5532ae9680f3b043ec32f6a876a4 | none |
| inquire@0.9.4 | MIT | `3d5b65422a247acc773d767558e34fcb69ab04bf` | 6654738b8024300cf062d04a1c13c10c8e2cea598ec1c47dc9b6641159429756 | f72340c0a3886a23409003bddfd1aeab6c64acd128582ef4436e1ad5ae2033c8 | none |
| lazy-regex-proc_macros@3.6.1 | MIT | `39a459c01e1ba2488075be50a821e2d72e466241` | fd97232314824e6dbef1918a871bb93f51070455e3715bf26e19a6d01aa977a0 | 89461664ce2aee7d80ea8fba7118fe7abd490d76ba435cf1d81d3128e060711f | none |
| schemafy_core@0.6.0 | MIT | `67474df5e88cbf65490e90f894c73d71c7b3e021` | 2bec29dddcfe60f92f3c0d422707b8b56473983ef0481df8d5236ed3ab8fdf24 | a11232911aa0d746688b560af367728021184084eeb6328a1922d60925c5eda0 | none |
| schemafy_lib@0.6.0 | MIT | `67474df5e88cbf65490e90f894c73d71c7b3e021` | af3d87f1df246a9b7e2bfd1f4ee5f88e48b11ef9cfc62e63f0dead255b1a6f5f | a11232911aa0d746688b560af367728021184084eeb6328a1922d60925c5eda0 | none |
| tree-sitter-cpp@0.23.4 | MIT | `f41e1a044c8a84ea9fa8577fdd2eab92ec96de02` | df2196ea9d47b4ab4a31b9297eaa5a5d19a0b121dceb9f118f6790ad0ab94743 | 2e0110e07abef7c2548b26ec9d6969775617ca539a0dc8dbeeb14d6452c711d1 | none |
| tree-sitter-html@0.23.2 | MIT | `5a5ca8551a179998360b4a4ca2c0f366a35acc03` | 261b708e5d92061ede329babaaa427b819329a9d427a1d710abb0f67bbef63ee | 2e0110e07abef7c2548b26ec9d6969775617ca539a0dc8dbeeb14d6452c711d1 | none |
| tree-sitter-java@0.23.5 | MIT | `94703d5a6bed02b98e438d7cad1136c01a60ba2c` | 0aa6cbcdc8c679b214e616fd3300da67da0e492e066df01bcf5a5921a71e90d6 | 52ed137b039cd9c46409bc22e89938af911c95b157feae2d040b51e6084369a7 | none |
| tree-sitter-json@0.24.8 | MIT | `ee35a6ebefcef0c5c416c0d1ccec7370cfca5a24` | 4d727acca406c0020cffc6cf35516764f36c8e3dc4408e5ebe2cb35a947ec471 | 2e0110e07abef7c2548b26ec9d6969775617ca539a0dc8dbeeb14d6452c711d1 | none |
| tree-sitter-lua@0.5.0 | MIT | `10fe0054734eec83049514ea2e718b2a56acd0c9` | 8daaf5f4235188a58603c39760d5fa5d4b920d36a299c934adddae757f32a10c | 9a32b02e4c917b1ce6b5e79d8ea81e25cefd7f27d89c7235f2afb262c06cf32e | none |
| tree-sitter-md@0.5.3 | MIT | `f969cd3ae3f9fbd4e43205431d0ae286014c05b5` | 2efd398be546456c814598ee56c0f51769a77241511b4a58077815d120afa882 | 52ec8a1bf8256511e2a92613e0bb41ffefba3897f16fa958d7bb28c466dd4804 | none |
| tree-sitter-ruby@0.23.1 | MIT | `71bd32fb7607035768799732addba884a37a6210` | be0484ea4ef6bb9c575b4fdabde7e31340a8d2dbc7d52b321ac83da703249f95 | ee006f02a3d856df282e409be2a86e24a65bb573a98b9c28343771141351bb6b | none |
| tree-sitter-typescript@0.23.2 | MIT | `f975a621f4e7f532fe322e13c4f79495e0a7b2e7` | 6c5f76ed8d947a75cc446d5fccd8b602ebf0cde64ccf2ffa434d873d7a575eff | 49bf33cf78ef5897e4e161ce1517df7de1ae5042a65b6bcfd44401e0fc606559 | none |
| tree-sitter-zig@1.1.2 | MIT | `b670c8df85a1568f498aa5c8cae42f51a90473c0` | ab11fc124851b0db4dd5e55983bbd9631192e93238389dcd44521715e5d53e28 | 0eea8dc45e89deeb03c7799bbbc7b4688f365fb274562f4540ecfebdea82e727 | none |

**FACT｜工作区 crate**：7 个编译进二进制的 ast-grep 工作区包（ast-grep, -config, -core, -dynamic, -language, -lsp, -outline）无独立 `.crate`；其 `license.workspace = true`（MIT）映射到固定源码归档根 `LICENSE`。根文本在源码归档中为 CRLF 渲染（1098 B / `9929990d…`），官方 GitHub 固定提交文件为 LF（1077 B / `81471889…`），**内容按行尾归一后完全一致**（325/325 文件归一后与官方 tag 归档 0 差异）。
**FACT｜其余 crate**：DS2 记录的 262 条 resolved 文本中 254 条（8 个工作区无归档）已从原始 `.crate` 重新逐字节核对，0 缺失/0 不匹配。
**INFERENCE｜分发闭包**：217 编译集合全部有合法许可映射；但 shipped `.so` 已 strip，仅能用二进制内源码路径字符串观察 67 个 crate（均已有许可映射），"每个链接 crate" 不是逐符号证明。
**UNKNOWN**：`r-efi@6.0.0`、`winapi-*-gnu@0.4.0` 为 Windows/UEFI-only，未进入 217 编译集合；`ast-grep-py`、`wasm`、`ast-grep-napi`、`xtask`、`difflib`、`valuable` 未编译。DS2 已记录其声明许可；上游无文本者未伪造。补证者：DS4/leader（如需发布级法律审核）。

**UNKNOWN｜lens 侧**：18 个 wasm 中 3 个 web-tree-sitter 运行时文件已用官方 tarball 复核字节一致；12 个 pi-lens 语法 wasm 与 2 个 override 本轮未重新下载（沿用 DS2 grammars.json 的来源/哈希记录）；cue wasm 在官方 pi-lens 4.4.8 tarball 内（除 `dist/index.js` 外逐字节一致），其上游 commit 声明未独立复核。

**FACT｜fixed APK**：`pipocket-engine16-lead-debug.apk`（`59617510…`，192,885,617 B）内的 lens tgz / manifest / pi.tgz / npm.tgz / engine_manifest / `lib/arm64-v8a/libast_grep.so` 与源码固定资产逐字节相同；本 NOTICE 的闭包对象就是这些分发成员。

**边界**：本文件不构成法律意见；APK 内非 lens 成员（Flutter engine、libnode、bash/ICU/字体、Dart 包、AndroidX）不在本次 DS2 闭包内，不得据此宣称整包许可已审完。
