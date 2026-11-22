import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
miss = []
def rep(fname, old, new):
    p = ROOT / fname
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((fname, old[:60].replace('\n','\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

# ① LESSONS 索引补 L39（正文已加，索引上次没匹配上）
t = (ROOT / 'LESSONS.md').read_text(encoding='utf-8')
if '| L39 |' not in t:
    import re
    m = re.search(r'\| L38 \|[^\n]*\n', t)
    if m:
        t = t[:m.end()] + "| L39 | **有诊断代码 ≠ 可诊断**：开关若只藏在 App 私有目录的自定义配置键里，用户永远打不开（A3 卡了一整天就此一项） |\n" + t[m.end():]
        (ROOT / 'LESSONS.md').write_text(t, encoding='utf-8')
        print('LESSONS 索引已补 L39')
    else:
        print('MISS L38 索引行')
else:
    print('LESSONS 索引已有 L39')

# ② MEMORY：当前交付 / 三处一致 / 历史链
rep('MEMORY.md',
 "- 当前交付 **v1.2.9 / 198**（phase-126，2026-10-10，**ISSUE-088 带附图消息重复气泡**——回显去重失配；",
 "- 当前交付 **v1.2.10 / 199**（phase-127，2026-10-10，**B15 compact 诊断开关 UI 化**——A3 由此收尾；")
rep('MEMORY.md',
 "  上一版 v1.2.8 / 197 = ISSUE-087 工具卡失败态徽标；v1.2.3/192 为中间构建已删除）；",
 "  上一版 v1.2.9 / 198 = ISSUE-088 带附图消息重复气泡修复；v1.2.3/192 为中间构建已删除）；")
rep('MEMORY.md',
 "→「v1.2.7 / 196」→「v1.2.8 / 197」→ 现「**v1.2.9 / 198**」（v1.2.3/192 为中间构建，依据",
 "→「v1.2.7 / 196」→「v1.2.8 / 197」→「v1.2.9 / 198」→ 现「**v1.2.10 / 199**」（v1.2.3/192 为中间构建，依据")
rep('MEMORY.md',
 "**当前三处一致 = v1.2.9 / 198，无漂移（2026-10-10 ISSUE-088 实测：",
 "**当前三处一致 = v1.2.10 / 199，无漂移（2026-10-10 B15 实测：")

# ③ MEMORY：把「诊断开关」这条产品级事实记进长期知识（避免再次踩 L39）
anchor = "- **模型能力（2026-10-10 付费轮，零成本 RPC 实测，FACT）**："
add = """- **compact 诊断面（FACT，2026-10-10）**：开关 = `engine_args.json` 的**自定义键** `diagCompactFrames`（`engine_service.dart:268`），
  **需重启引擎生效**；v1.2.10 起在「设置 → 压缩与重试」有 UI 开关（B15）。开启后引擎日志落
  `[diag →] type=compact` / `[diag ←] compaction_start|compaction_end`（脱敏；`←` 行**不含** `elapsedMs`，只能按时间戳相减）。
  实测：~30.6k tokens 会话手动压缩 **7.2 s** 完成（首帧 12.7 ms）；**不开诊断面时 App 侧完全无痕**（400 行日志零 compact）⇒ 排障先确认观测面已开（LESSONS L39）。
- **模型能力（2026-10-10 付费轮，零成本 RPC 实测，FACT）**："""
rep('MEMORY.md', anchor, add)

print('miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])

# ④ 复扫
import re
pats = [re.compile(r'当前交付 = \*\*v1\.2\.(?:[0-9]|10)\b'), re.compile(r'当前交付 \*\*v1\.2\.\d+ / \d+\*\*'),
        re.compile(r'当前交付产物 = v1\.2\.\d+'), re.compile(r'当前版 = v1\.2\.\d+'),
        re.compile(r'当前三处一致 = v1\.2\.\d+'), re.compile(r'逻辑测试基线 = \*\*\d+/\d+'),
        re.compile(r'## 版本总表（当前交付 = \*\*v1\.2\.\d+ / \d+\*\*）')]
print('\n=== 复扫 ===')
for f in ['CHANGELOG.md','TODO.md','PROJECT.md','MEMORY.md','RESEARCH.md','TROUBLESHOOTING.md']:
    for i, line in enumerate((ROOT / f).read_text(encoding='utf-8').splitlines(), 1):
        for p in pats:
            if p.search(line):
                print(f'{f}:{i}: ' + line.strip()[:80].encode('ascii', 'replace').decode())
                break
