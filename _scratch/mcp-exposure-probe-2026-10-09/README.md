# MCP exposure 真机实验证据（2026-10-09）

> 目的：用户拍板「F2 先补一条真机实验再定」——用**设备上已装的 pi 1.0.4 资产**坐实「五级 exposure 在 MCP 上是否可用」。
> 结论已外迁：根 `TODO.md` §7.1 F2、`CHANGELOG.md` 三十一期。
> 环境：平板 `02888C1205441540`；`pi.tgz`（9,224,210 B，assetVersion 7）推到 `/data/local/tmp/u9probe` 解包；
> 运行 = `<nativeLibraryDir>/libnode.so pi/pi-apk/dist/bundle/cli.js`，env 与引擎同源
> （`LD_LIBRARY_PATH` / `OPENSSL_CONF=/dev/null` / `HOME` / `PI_CODING_AGENT_DIR` 指向临时目录，**不碰 App 私有数据**）。

## 1. 实验与结果（raw）

| # | 命令要点 | 结果 | 原文 |
|---|---|---|---|
| 1 | `mcp add mo-test --url … --exposure model-only` | **被拒绝，EXIT=1** | `server "mo-test": exposure must be one of "codemode", "deferred", "direct", "hidden"` |
| 2 | `mcp add direct-test --url … --exposure direct`（对照） | **成功，EXIT=0** | `Added global MCP server "direct-test" in /data/local/tmp/u9probe/agent/mcp.json.` |
| 3 | `mcp add alias-test --url … --exposure codemode-deferred` | **接受，EXIT=0** | 随后 `mcp list --json` 回显 `"exposure": "codemode"` ⇒ **别名被规范化** |
| 4 | 手写 `mcp.json` 带 `"toolExposure":{"*":"hidden","special_tool":"direct"}` → `mcp list --json` | **静默接受**（无报错/警告），但 **JSON 里没有 `toolExposure` 字段** | 见 §2 源码解释 |

## 2. 为什么实验 4 看不到 `toolExposure`（源码回源，纠正一条转引）

`dist/extensions/mcp/cli.js:369-375` 原文逻辑：

```js
report.tools = connection.tools.map((tool) => tool.name);
const overrides = connection.tools.flatMap((tool) => {
    const exposure = getMcpToolExposure(entry.config, tool.name);
    return exposure === report.exposure ? [] : [[tool.name, exposure]];
});
if (overrides.length > 0) report.toolExposure = Object.fromEntries(overrides);
```

⇒ `list --json` 里的 `toolExposure` 是**从「已连接工具的生效暴露」反推的覆盖项**，且只在
`connection.tools` 非空且与 server 级 exposure **不同**时才输出。本次探针指向 `https://example.com/mcp`，
连接失败（`state: "failed"`、405）⇒ `tools: []` ⇒ 无覆盖项 ⇒ 字段不出现。

**推论（对 F2 的实现约束）**：App **不能**靠 `pi mcp list --json` 读回**用户配置的** `toolExposure`；
要读配置必须**直接读 `<pihome>/mcp.json`**（`SettingsManager` 归口）。写同理（CLI 无 `--tool-exposure` 选项，`cli.js:212-225` 选项表实测）。

## 3. 结论（FACT）

1. **MCP 只支持 4 级**：`codemode` / `deferred` / `direct` / `hidden`；**`model-only` 不可用于 MCP**（真机拒绝，原文见 §1#1）。
   与源码一致：`dist/core/mcp-servers.js:37` 的 `MCP_EXPOSURES` 只有 4 值。
2. `codemode-deferred` 是**可接受别名**，落盘/回显规范化为 `codemode`（真机实测）。
3. `toolExposure` **可以直写 `mcp.json`**（pi 静默接受，未报错）；但**读回只能读配置文件**（§2）。
4. 因此 F2 的可行范围 = **「MCP 4 级 exposure + `toolExposure`（直写 mcp.json）+ 卡片显示」**，
   原候选名「工具暴露五级 UI」中**五级不可达**（第五级 `model-only` 只对扩展注册工具自身有意义，
   `dist/core/agent-session.js:1132-1133,2890-2891`）。

## 4. 复现命令

```powershell
adb -s 02888C1205441540 push <repo>\pipocket\app\assets\engine\pi.tgz /data/local/tmp/u9probe/pi.tgz
adb -s 02888C1205441540 shell 'cd /data/local/tmp/u9probe && mkdir -p pi agent && tar -xzf pi.tgz -C pi'
# 下列命令中 <nd> = adb shell dumpsys package com.pipocket.pipoc | grep legacyNativeLibraryDir 的值 + /arm64
adb -s 02888C1205441540 shell "cd /data/local/tmp/u9probe && LD_LIBRARY_PATH=`$PWD/libs OPENSSL_CONF=/dev/null HOME=`$PWD PI_CODING_AGENT_DIR=`$PWD/agent <nd>/libnode.so pi/pi-apk/dist/bundle/cli.js mcp add mo-test --url https://example.com/mcp --exposure model-only"
```
