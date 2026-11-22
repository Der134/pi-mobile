# 固定 web-access 运行时闭包

**FACT**：本目录仅从 `C3/fixed-npm.tgz` 流式只读生成，不操作设备、网络、任何 TEMP 或固定资产。输入完整 SHA256：`44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5`；原锁文件 SHA256：`eec87a22081654b34eb658f63a8ef1bd5b0c17d71ce8dad62b0dbd327e413cdd`。构建脚本为 `build.py`，实际命令和结束记录见 `COMMAND.json`、`BUILD.json`。

**FACT**：`probe-C4-web-runtime.tar` 当前 SHA256 为 `779d114201662826a4ec8f3ccd9383a9e287eeb2f847cf0fca5cacfce8f178b0`，56,371,200 B；210 个已锁实际依赖包，10,677 个文件，47,732,737 B 文件负载。tar 全部成员已重新读回并逐文件校验，记录在 `PAYLOAD-SHA256.json`。这里的最小范围是固定包已声明的运行时依赖图闭包，并非声称打包源码可裁减到理论最少字节。

**FACT**：固定 `pi-web-access` 为 0.46.0；完整内部 `dist/` 和 package.json 保留原字节。`dist/index.js` SHA256：`5c29722416ef5dd2a6e075899f8bdeb8ef285ee32258ac5e9c61ac5f6bee31e6`。其余包按 Node 的就近 node_modules 解析规则递归收集实际 dependencies、已安装 optionalDependencies 和 peers，保留原安装位置；不加入 devDependencies。完整版本、锁记录和依赖边见 `DEPENDENCY-GRAPH.json`。

**FACT**：固定 npm 树本身没有 typebox 或 OpenAI SDK。pi-web-access 的 typebox peer 由同一固定 pi 1.5.0 引擎提供；不是在本轮增加库。已回源 C3-R4/final-v2 源归档中 pi.tgz：SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`，其中 typebox 1.3.27 package.json SHA256 为 `c59ddfd977ce941f1e8ee8b0a0b14396c332fa27cc5fa6fa165227ffd5a3992f`，扩展 loader.js 的 42–44、81–86 行把 typebox/compile/value 映射给 jiti。`@earendil-works/pi-ai`、其 compat 子路径、pi-coding-agent、pi-tui 同样依赖实际引擎的别名/导出；不能独立用普通 Node 从这个 tar 直接执行扩展来代替 App 加载。

**FACT**：`BARE-IMPORTS.json` 保留固定 dist 两个 JS 文件的原始正则检索，包含两个字符串内容误匹配；`KNOWN-IMPORTS.json` 将这两个非模块字符串单列。已知 npm 入口涉及 MCP SDK、readability、defuddle/node、linkedom、p-limit、promise.try、turndown、undici、unpdf 及 unpdf/pdfjs；声明图已将其实际依赖收齐。Node 内建入口包括 node:sqlite 等，具体 Android 定制 Node 是否支持仍须实际加载验证。

**FACT**：未发现本 tar 中的 `.node/.so/.dll/.exe/.dylib` 文件；这不证明全部功能跨平台可用。固定安装树缺失的可选 peers 为 unpdf 的 `@napi-rs/canvas`、嵌套 linkedom 的 `canvas`、MCP SDK 的 `@cfworker/json-schema`，已明确保留在依赖图和 BUILD.json。PDF 渲染、画布及其他可选功能不得由本轮普通 HTTP 搜索样本宣称通过。

1. 只在 root 已拥有的 fresh `com.pipocket.pipoc.debug` 数据区操作。tar 成员根为 `pihome/npm/node_modules/...`，解到 `/data/user/0/com.pipocket.pipoc.debug/files` 后，扩展入口为 `/data/user/0/com.pipocket.pipoc.debug/files/pihome/npm/node_modules/pi-web-access/dist/index.js`。
2. 本 tar 不含 settings/auth/models/mcp，不会替换 powerline 包；root 通过本轮隔离配置及现有管理入口添加上述真实扩展路径，保留现有配置键。不要修改正式 App 或项目只读配置。
3. 由实际 App EngineService 启动固定 pi 1.5.0，复读实际环境、命令表 sourceInfo.path、加载错误及包内文件 SHA。此处的路径是部署目标，不能冒充实际命令来源。
4. 与本轮 controlled_server.py 配合的假凭证、模型、web-search.json 及反向端口由 root 单独管理；本子任务没有修改 server，也没有发起任何 HTTP/模型请求。
5. 若设备已有完整且逐文件匹配此 fixed-npm 的六包资产，可直接复用相同的 web 依赖，无需重复部署；只看版本号不够，至少应绑定入口与依赖清单字节哈希。不要运行 npm install 或重新解析版本。
6. 设备完成后清除本轮 probe 配置并复读基线；本准备没有触碰或重试任何旧清理拒绝目录。

**UNKNOWN**：本 tar 是静态安装树闭包，不是 Android 加载/执行通过证据。尚缺实际 App 加载、sourceInfo.path、受控 fetch/search/source_check 的工具结果与页面、原始帧及本轮配置恢复证据；未测的收费供应商、可选原生/PDF/视频路径继续未知。
