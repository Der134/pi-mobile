# F2 源码回源：本机解包 `pi.tgz`（2026-10-09）

> 目的：ISSUE-082（F2）要「照 pi 的语义写 `mcp.json`」，必须回源**随包资产**而不是凭记忆/文档。
> 结论已外迁：根 `CHANGELOG.md` 三十四期、`TODO.md` §7.1 F2、[DECISIONS.md](../../DECISIONS.md) D23、
> [pipocket/issues/ISSUE-082.md](../../pipocket/issues/ISSUE-082.md) §1。

## 怎么来的（可复现）

```powershell
New-Item -ItemType Directory -Force -Path _scratch\pi-dist-inspect-2026-10-09 | Out-Null
tar -xzf pipocket\app\assets\engine\pi.tgz -C _scratch\pi-dist-inspect-2026-10-09
```

- 源 = `pipocket/app/assets/engine/pi.tgz`（**9,224,210 B，assetVersion 7 / pi 1.0.4**，随包资产，权威）。
- 解包结果 = `pi-apk/`（**43.1 MB / 5,780 文件**）⇒ **不入 git**（`.gitignore` 已排除；
  它是上游 bundle，可用上面两行命令随时重建）。本 README 是本目录**唯一**入库文件。

## 被引用到的三处（F2 的全部依据）

| 文件 | 行 | 内容 |
|---|---|---|
| `pi-apk/dist/core/mcp-servers.js` | `:37-39` | `MCP_EXPOSURES = ["codemode","deferred","direct","hidden"]` + 别名 `codemode-deferred → codemode` |
| 同上 | `:107-136` | 校验判据 + `getMcpToolExposure`：**精确名 → 首个命中的通配式 → 服务器级 → 缺省 `codemode`** |
| 同上 | `:141-159` | `validateMcpServerConfig`：非法 exposure ⇒ 该服务器**整条被跳过**（写坏值的代价） |
| `pi-apk/dist/extensions/mcp/config.js` | `:36,64-82` | 全局/项目两级文件；`OVERRIDE_KEYS = ["enabled","exposure","toolExposure"]`；覆盖型条目判据 |
| 同上 | `:123-147,181-193` | `updateMcpServerConfig` 写回语义（`codemode` 写非覆盖项 ⇒ **删键**）+ 缩进/末尾换行保留 |
| `pi-apk/dist/extensions/mcp/cli.js` | `:212-225` | `pi mcp` 选项表：**没有** `--tool-exposure` |
| 同上 | `:369-376` | `list --json` 的 `toolExposure` 是**从已连接工具的生效暴露反推**的 ⇒ 读不回用户配置 |

真机侧对照实验见 `../mcp-exposure-probe-2026-10-09/`；落地验证见 `../f2-verify-2026-10-09/`。

## 复用提示

- **不要**把 `pi-apk/` 提交进任何仓库（上游产物，43 MB）。
- pi 换代后**必须重做本回源**并在 [MEMORY.md](../../MEMORY.md) §3 记录差异（D23 的维护提示）。
