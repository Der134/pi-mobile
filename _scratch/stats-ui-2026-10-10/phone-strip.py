import pathlib
miss = 0
def rep(path, old, new):
    global miss
    p = pathlib.Path(path)
    t = p.read_text(encoding='utf-8')
    if old in t:
        p.write_text(t.replace(old, new, 1), encoding='utf-8')
    else:
        miss += 1
        print('MISS', path.split('\\')[-1], '|', old[:60].replace('\n', '\\n'))

LIB = r'F:\workspace\pi-mobile\pipocket\app\lib\chat_page.dart'
UI = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\chat.dart'
TEST = r'F:\workspace\pi-mobile\pipocket\app\test\logic\usage_metrics_test.dart'

# ① 状态条：手机也给副串（短版），不再整段隐藏
rep(LIB, """          if (!compact) ...[
            const SizedBox(width: 8),
            Text(s.stripSecondary,
                style: piText(t, size: 10.5, mono: true, color: t.text3)),
          ],""",
    """          const SizedBox(width: 8),
          // ISSUE-090 收口：手机不隐藏副串，只省掉「缓存命中」标签（数值仍可见）。
          Text(compact ? s.stripSecondaryShort : s.stripSecondary,
              style: piText(t, size: 10.5, mono: true, color: t.text3)),""")

# ② 面板：把「步」的口径写在标签里（避免歧义）
rep(LIB, "kv('轮次 · 步数', '${s.rounds} 轮 · ${s.steps} 步'),",
    "kv('轮次 · 步数（模型推进）', '${s.rounds} 轮 · ${s.steps} 步'),")

# ③ 测试：新增短副串断言
rep(TEST, """    check(s.stripSecondary == '1.1k tok · 缓存命中 0.0%', '底栏副串（截图格式）',
        s.stripSecondary);""",
    """    check(s.stripSecondary == '1.1k tok · 缓存命中 0.0%', '底栏副串（截图格式）',
        s.stripSecondary);
    check(s.stripSecondaryShort == '1.1k tok · 0.0%', '窄屏短副串（省标签不省数值）',
        s.stripSecondaryShort);""")

print('applied =', 3 - miss, '/ 3')
