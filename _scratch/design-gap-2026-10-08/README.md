# design-gap-2026-10-08 — 设计稿组件级对齐（v1.1.13）真机证据

> 起因：用户验收指出「当前 UI 与设计方案存在大量错误问题」；复核认定为本方此前**范围收缩疏漏**
> （只做令牌 + 背景特效，未做 `00-MASTER-INDEX` §2 的组件级形态）。
> 设备：平板 `02888C1205441540`（v1.1.13）+ 手机 `3B1647011PA00000`（v1.1.12→v1.1.13）。
> 结论外迁：`pipocket/docs/acceptance.md` §14、`pipocket/docs/progress.md` phase-89、根 `CHANGELOG.md`（三期）。

| 文件 | 内容 | 复核 |
|---|---|---|
| `01_nav.png` / `02_crop.png` | 平板设置左导航（新增「MCP 协议生态」）与分组卡 | ✅ |
| `03_crop.png` | MCP hub 右上「＋ 添加 Server」菜单（stdio / HTTP 两项） | ✅ |
| `04_crop.png` / `04_drawer.png` | MCP 新增**底部抽屉**（设计字段 + 「保存并重启引擎生效」） | ✅ |
| `05_board.png` | 引擎栏签名板（PiPoC = CHAPTER 01 章节模块 + 真实数据行） | ✅ |
| `06_card.png` | 工具卡新形态：`bash · {…}` + `0.0s ✓` + 折叠态结果摘要 | ✅ |
| `sig_01_bento.png` / `sig_17_win95.png` / `sig_20_vu.png` / `sig_combo.png` | 三种主题签名形态真机（便当四格 / Win95 渐变标题栏 `[_][□][✕]` / 黄铜 VU 表头） | ✅ |

手机侧证据在 `_scratch/phone-2026-10-08/`：`04_header.png`（顶栏两行 + 团队 3）、`06_small.png`（设置两级树 +
顶部签名模块）、`08_small.png`（MCP hub）。

## 已知问题与处置

- **手机端 MCP 页按钮置灰**：`pi mcp list` 未返回 ⇒ 页面 `_busy` 长期为 true（点不动）。
  已加**双层超时护栏**（`McpManager._run`：`runCli` kill + `Future.timeout(+5s)`），随 v1.1.13 交付，待手机复验。
- **其余 15 种签名形态**未逐套截图（同一代码路径）；**220 张渲染图**未逐张比对 ⇒ 登记 TODO A13 第二期。
