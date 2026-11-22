import pathlib, re
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')

# ① CHANGELOG：补 v1.2.7 行与 v1.2.8 行（此前 PowerShell 批次解析失败 ⇒ 两行从未写入）
p = ROOT / 'CHANGELOG.md'
t = p.read_text(encoding='utf-8')
anchor = "| **v1.2.6 / 195** | phase-123 |"
rows = (
 "| **v1.2.8 / 197** | phase-125 | 2026-10-10 | **ISSUE-087 工具卡失败态徽标**（渲染层假成功）+ **A12 残余/B11 引擎级验证**："
 "`ChatBlock.isError` 一直被 reducer 正确记录，但 **UI 从不读它**（`_badge()` 硬编码成功分支、页面未传参）"
 "⇒ MCP `Tool … not found` 等失败回执全顶着绿色「执行成功 · 0.0s ✓」；修复 = `PiToolCallCard` 增 `isError`、"
 "失败分支在成功分支**之前**渲染 `执行失败 · <secs> ✗`（`t.errText`/`t.errBg`）、页面传 `isError: b.isError`、"
 "新增 `tool_error_badge_test`（11 条契约断言 ⇒ 逻辑测试 **30 → 31 文件**）。真机 A/B（同一 hidden 会话）："
 "v1.2.7「执行成功 ✓」⇒ v1.2.8「**执行失败 ✗**」，direct 仍成功（无回归）。同批零成本验 **B11 进程级启停**"
 "（`direct` ⇒ initialize+list+call；`hidden` ⇒ 仅 initialize、调用 `not found`+`isError:true`）与**入参条**"
 "（真实 MCP 名 → `[MCP] × · ×` + `入参: {…}`）。闸门：analyze 0 / 31-31 / 单包构建 / 产物双次哈希 + zip / 装机 1.2.8。"
 "交付记录 `pipocket/releases/VERSIONS-v1.2.8.md` |\n"
 "| **v1.2.7 / 196** | phase-124 | 2026-10-10 | **A5 会话类 RPC 补成功位校验**（ISSUE-075 同族）+ **A1 空会话首条实跑收尾**："
 "`exportHtml`/`forkPoints`/`forkFrom`/`cloneSession`/`renameCurrent` 五处补 `_ensureRpcOk` 且**先校验后副作用**，"
 "消掉「导出/克隆/分叉/改名失败仍弹成功」「forkPoints 失败被说成没有可分叉消息」五类假成功（调用点本来就有 toast ⇒ 未改 UI）；"
 "真机（停引擎）克隆「克隆失败：引擎未运行」、导出「导出失败：引擎未运行」。A1：空会话首条回复 `A1CHECKOK`、无 410，"
 "出厂默认留空生效，根因复核 `model-resolver.js:40` = `kimi-k3`（旧值即被 410 的 kimi-k2.6）⇒ 根因随换代消除；"
 "**仅 1 次真实调用 <$0.01**。闸门：analyze 0 / 逻辑测试 30/30（`rpc_result_guard_test` +19 断言）/ 单包构建 / "
 "产物双次哈希 + zip / 平板装机。交付记录 `pipocket/releases/VERSIONS-v1.2.7.md` |\n"
)
if 'v1.2.7 / 196** | phase-124' in t:
    print('CHANGELOG：v1.2.7 行已存在，跳过')
elif anchor in t:
    t = t.replace(anchor, rows + anchor, 1)
    p.write_text(t, encoding='utf-8')
    print('CHANGELOG：已补 v1.2.8 + v1.2.7 两行')
else:
    print('MISS CHANGELOG anchor')

# ② TODO：当前交付行（此前批次漏改）
p2 = ROOT / 'TODO.md'
t2 = p2.read_text(encoding='utf-8')
old = "> 当前交付 = **v1.2.6 / 195**（phase-123），逻辑测试基线 = **30/30 文件**，构建 = **单包**（不再带 `--flavor`）。"
new = "> 当前交付 = **v1.2.8 / 197**（phase-125），逻辑测试基线 = **31/31 文件**，构建 = **单包**（不再带 `--flavor`）。"
if old in t2:
    p2.write_text(t2.replace(old, new, 1), encoding='utf-8')
    print('TODO：当前交付行已回填')
else:
    print('MISS TODO 当前交付行' if new not in t2 else 'TODO 已是新值')

# ③ 全量复扫「当前值」类断言
print('\n=== 复扫（应只剩历史/规则文本）===')
pats = [
    re.compile(r'当前交付 = \*\*v1\.\d+\.\d+'),
    re.compile(r'当前交付 \*\*v1\.\d+\.\d+ / \d+\*\*'),
    re.compile(r'当前交付产物 = v1\.\d+\.\d+'),
    re.compile(r'当前版 = v1\.\d+\.\d+'),
    re.compile(r'当前三处一致 = v1\.\d+\.\d+'),
    re.compile(r'逻辑测试基线 = \*\*\d+/\d+'),
    re.compile(r'逻辑测试：\d+/\d+ 全部通过'),
    re.compile(r'## 版本总表（当前交付 = \*\*v1\.\d+\.\d+ / \d+\*\*）'),
]
import glob
for f in ['CHANGELOG.md','TODO.md','PROJECT.md','MEMORY.md','RESEARCH.md','AGENTS.md','DECISIONS.md','LESSONS.md','TROUBLESHOOTING.md','FAILURES.md']:
    fp = ROOT / f
    for i, line in enumerate(fp.read_text(encoding='utf-8').splitlines(), 1):
        for pat in pats:
            if pat.search(line):
                print(f'{f}:{i}: {line.strip()[:105]}')
                break
