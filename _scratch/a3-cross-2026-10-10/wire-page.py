import pathlib
p = pathlib.Path(r'F:\workspace\pi-mobile\pipocket\app\lib\chat_page.dart')
t = p.read_text(encoding='utf-8')
miss = 0
def rep(old, new):
    global t, miss
    if old in t:
        t = t.replace(old, new, 1)
    else:
        miss += 1
        print('MISS', old[:70].replace('\n', '\\n'))

# ① import
rep("import 'attach.dart';", "import 'attach.dart';\nimport 'usage_metrics.dart';")

# ② PiComposer 传 statsBar
rep("""              hintLine: metrics.compact
                  ? null
                  : 'Enter 发送 · Shift+Enter 换行 · 「/」本地命令零费用，永不发送给模型',""",
    """              hintLine: metrics.compact
                  ? null
                  : 'Enter 发送 · Shift+Enter 换行 · 「/」本地命令零费用，永不发送给模型',
              // ISSUE-090：底栏状态条（会话统计）——与上面那行提示**同一行**，点击开统计面板。
              statsBar: _statsBar(t, compact: metrics.compact),""")

# ③ 两个新方法：状态条 + 统计面板（插在 _pendingChip 之前）
anchor = "  Widget _pendingChip(PiTokens t, PendingAttachment f) {"
methods = '''  /// ISSUE-090：底栏状态条（会话统计）。
  ///
  /// 数据源 = [ChatReducer.liveStats]（**客户端现算**，零 token）：
  /// 轮/步/工具数从渲染消息数出；用量按 pi `usage` 累加；模型用时/TTFT/工具用时来自实时事件。
  /// 口径与 pi TUI 一致（见 lib/usage_metrics.dart 文件头）。
  Widget _statsBar(PiTokens t, {required bool compact}) {
    final s = _reducer.liveStats;
    return InkWell(
      onTap: _openStatsPanel,
      borderRadius: BorderRadius.circular(6),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 3, vertical: 2),
        child: Row(mainAxisSize: MainAxisSize.min, children: [
          Icon(Icons.insights_outlined, size: 12, color: t.text3),
          const SizedBox(width: 4),
          Text(s.stripPrimary,
              style: piText(t, size: 10.5, mono: true, color: t.text2)),
          if (!compact) ...[
            const SizedBox(width: 8),
            Text(s.stripSecondary,
                style: piText(t, size: 10.5, mono: true, color: t.text3)),
          ],
        ]),
      ),
    );
  }

  /// ISSUE-090：会话统计面板（点底栏状态条打开）。
  ///
  /// 版式对齐需求截图：上半「会话统计」（模型用时 / 工具调用用时 / TTFT / TPS），
  /// 下半「Token 用量」（总量 / 缓存命中 / 未缓存输入 / 缓存读取 / 输出）。
  /// **缺数据一律显示 `—`**（历史/导入会话没有时长样本 ⇒ 不猜、不编）。
  Future<void> _openStatsPanel() async {
    final s = _reducer.liveStats;
    final totals = s.totals;
    final rate = totals.cacheHitRate;
    await showDialog<void>(
      context: context,
      builder: (ctx) {
        final t = PiTokens.of(ctx);
        Widget kv(String k, String v) => Padding(
              padding: const EdgeInsets.symmetric(vertical: 3),
              child: Row(children: [
                Expanded(
                    child: Text(k,
                        style: piText(t, size: 12.5, color: t.text2))),
                Text(v,
                    style: piText(t, size: 12.5, mono: true, color: t.text)),
              ]),
            );
        Widget section(String title) => Padding(
              padding: const EdgeInsets.only(top: 12, bottom: 2),
              child: Text(title,
                  style: piText(t, size: 12,
                      weight: FontWeight.w700, color: t.text3)),
            );
        final noTiming = s.modelSeconds == null;
        return AlertDialog(
          title: Row(children: [
            Icon(Icons.insights_outlined, size: 18, color: t.text2),
            const SizedBox(width: 6),
            Text('会话统计', style: piText(t, size: 16, color: t.text)),
          ]),
          content: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                section('会话统计'),
                kv('轮次 · 步数', '${s.rounds} 轮 · ${s.steps} 步'),
                kv('工具调用', '${s.toolCalls} 次'),
                kv('模型用时', fmtDuration(s.modelSeconds)),
                kv('工具调用用时', fmtDuration(s.toolSeconds)),
                kv('首 token 平均（TTFT）', fmtTtft(s.ttftMs)),
                kv('输出速度（TPS）', fmtTps(s.tps)),
                section('Token 用量'),
                kv('总量', '${fmtTokensFull(totals.total)} tok'),
                kv('缓存命中',
                    rate == null ? '—' : '${rate.toStringAsFixed(1)}%'),
                kv('未缓存输入', '${fmtTokensFull(totals.input)} tok'),
                kv('缓存读取', '${fmtTokensFull(totals.cacheRead)} tok'),
                if (totals.cacheWrite > 0)
                  kv('缓存写入', '${fmtTokensFull(totals.cacheWrite)} tok'),
                kv('输出', '${fmtTokensFull(totals.output)} tok'),
                if (totals.cost > 0)
                  kv('费用', '\\\$${totals.cost.toStringAsFixed(4)}'),
                if (noTiming)
                  Padding(
                    padding: const EdgeInsets.only(top: 10),
                    child: Text(
                      '时长类指标（模型用时 / TTFT / TPS）只统计本 App 实时观测到的消息；'
                      '历史或导入的会话没有时长样本，故显示 —。',
                      style: piText(t, size: 11, color: t.text3),
                    ),
                  ),
              ],
            ),
          ),
          actions: [
            TextButton(
                onPressed: () => Navigator.pop(ctx), child: const Text('关闭')),
          ],
        );
      },
    );
  }

'''
rep(anchor, methods + anchor)

p.write_text(t, encoding='utf-8')
print('applied =', 3 - miss, '/ 3')
