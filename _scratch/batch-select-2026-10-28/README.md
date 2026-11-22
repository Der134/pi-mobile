# 会话批量多选 — 平板真机证据（2026-10-28/29，v1.4.4 / 253）

> **环境**：Xiaomi Pad `25053RP5CC`（`02888C1205441540`），横屏 `1280×854dp`（宽屏四栏）。
> **安装（两次，同一版本号）**：`adb install -r releases/pipocket-v1.4.4-arm64-release.apk`；
> ① 首建 `5586639f…` @ 2026-10-28 23:49:13；② 修复「前缀尾空格被 trim」后重建 `60c6f7c4…` @ 2026-10-29 00:09:58。
> 两次 `firstInstallTime=2026-09-26 12:41:19` 均未变（数据保留）。
> **哈希三处一致（FACT，最终产物）**：设备回拉 `base.apk` = 构建镜像产物 = `releases/` =
> `60c6f7c41998f9a18e3fb3f85ec93304f98d118f1dbec6ef5a6b35c2037eca2c`。
> **零模型调用（FACT）**：本轮未发送任何提示词，界面花费保持 `$0.00`。
> **归属**：下表 #1–#12 在**首建**上执行（功能主体）；#13 在**最终重建**上复测（前缀修复）。

## 1. 操作路径与判据（全部真机实测）

| # | 操作 | 结果（FACT） | 证据 |
|---|---|---|---|
| 1 | 会话栏长按「Count from 1 to 300…」 | 进入多选，标题变「已选 1」，出现「全选 / 取消」与底部操作条；选中卡有勾选圈 + 强调描边 | `shots/03-select.png`、`03-select.xml` |
| 2 | 点按另一张会话卡 | 标题「已选 2」；两张卡 `content-desc` 均含「已选中」 | `06-two.xml` |
| 3 | 点「克隆」（选中 2 个） | 显示「正在克隆 2/2…」；完成后 toast「已克隆 2 个会话」；新增 2 个「今天 23:52」会话；当前会话仍为「Count from 1 to 300」 | `shots/07-cloning.png`、`08-cloned.png`、`08-cloned.xml` |
| 4 | 选中 2 个克隆 → 前缀填 `probe` → 确定 | 标题变为 `probeCall subagents_enable…` / `probesubagent-oracle-…`；toast「已重命名 2 个会话」；当前会话仍为「Count from 1 to 300」 | `shots/14-renamed.png`、`14-renamed.xml` |
| 5 | 点「导出」（选中 2 个克隆） | 逐个切换导出后打开系统「另存为」，建议名 `pipocket-exports-1793202846374.zip`；保存到 Download 后回拉核验：`zipfile.testzip()=None`，内含 2 个 HTML（380,522 B / 366,994 B）；随后从 Download 删除并复读「clean」 | `shots/15-export-saf.png`、`_scratch` 未留 zip |
| 6 | 点「删除」（选中 2 个克隆） | 确认框列出两个 `probe…` 标题；确认后 toast「已删除 2 个会话」；列表可见行回到 9 行，全文无 `probe` 残留 | `shots/19-deleted.png`、`18-delete-confirm.xml`、`19-deleted.xml` |
| 7 | 长按后点「全选」 | 标题「已选 64」、按钮变「取消全选」；64 = 当前过滤下的全部会话（不是只选视口内 9 行） | `20-all.xml` |
| 8 | 点「取消全选」 | 标题「已选 0」；删除/导出/克隆/重命名四个操作 `clickable=false`（禁用） | `21-none.xml` |
| 9 | 仅选中 1 个 → 点操作条「更多」 | 弹出原有单会话菜单：继续此会话 / 重命名 / 克隆 / 分叉 / 导出 HTML / 删除会话（无回归） | `23-more.xml` |
| 10 | 点「取消」 | 标题恢复「会话」，右上角恢复「新建」，操作条消失 | `24-exit.xml` |
| 11 | 进「会话」整页（非四栏）长按 | 整页同样是「已选 1 + 全选/取消 + 底部操作条」，无溢出 | `shots/27-page-select.png`、`27-page-select.xml` |
| 12 | 收尾恢复 | 点「新建」回到「新会话」，工作区仍为 `/storage/emulated/0/Android/data/com.pipocket.pipoc/files`；无 `probe` 残留 | `25-final.xml` |
| 13 | **最终重建**：克隆 1 个 → 前缀输入 `probe `（尾空格）→ 确定 | 标题 = `probe Count from 1 to 300…`（**空格保留**，修复前会被 trim 成 `probeCount…`）；随后批量删除 1，无残留 | `shots/06-final-rename-space.png`、`05-space.xml`、`06-renamed.xml`、`08-final.xml` |

## 2. 说明与边界

- **全选口径**：选中集合 = 当前搜索/工作区过滤后的全部会话（不是仅视口）。删除确认框只列前 3 个标题并提示剩余数量。
- **当前会话**：批量克隆/重命名/导出会逐个切换会话，结束后切回原当前会话（实测 3 次均回到
  「Count from 1 to 300」）。批量删除若包含当前会话，代码会新建空会话重新锚定——**本轮未实测该分支**
  （测试只删了非当前的 probe 克隆），登记为 UNKNOWN。
- **导出实现**：系统 SAF 一次只能保存一个文件 ⇒ 批量导出打包为一个 ZIP，再走「另存为」。
- **IME 副作用**：平板当前输入法（讯飞）在 `adb input text "probe-"` 时把 `-` 留在候选栏，
  提交后字段为 `probe`，因此标题是 `probeCall…`（无空格）。这是输入法提交行为，不是 App 逻辑；
  重命名本身按前缀拼接成功。
- **未覆盖**：引擎流式中途执行批量克隆/导出；手机端仍为 v1.4.3（未装 v1.4.4）；AAB 未打。
- 日志：`adb logcat` 过滤 Flutter exception/overflow/assert，本轮 0 命中。
