# Theme ↔ Engine test — PiPocket tablet, 2026-10-20

Device: `02888C1205441540` (Xiaomi 25053RP5CC / Pad 7S Pro), pkg `com.pipocket.pipoc`,
versionName 1.4.1 / versionCode 250 (debug). Phone `3B1647011PA00000` never touched.
Screen: 2136×3200 px portrait (854×1280 dp @2.5x). All taps from fresh `uiautomator dump`; no BACK key.

## Baseline (13:47:34)
- Engine: `pi` PID **10765**, PPID 32562 (= app), STIME 13:29:42, ETIME 17:37. `pidof libnode.so` → empty.
- App PID 32562 (started 12:43:20).
- Applied theme: settings label `App 主题（当前：有机亲自然）` = tile **15**, not 21 (task assumption wrong).
- Chat session had an async oracle subagent run in flight (`run id 72a3015c`).

## Navigation path (tablet, two-pane settings)
1. Rail `设置` bounds `[58,705][133,840]` → tap (95,772).
2. Left section list `外观` `[228,1852][723,1955]` → tap (475,1903) (scrolls right pane).
3. Button `选择主题` `[1742,2203][2041,2323]` → tap (1891,2263/2280).
4. Modal `外观 · 22 套主题`: brightness segments 浅色/深色/跟随系统 at y≈581; grid header
   `设计风格 01–20` then `官方原生 21–22`. Two columns: x `[303,1056]` and `[1081,1833]`,
   tile height ≈223 px, row pitch ≈247 px. Tiles 01–20 fit one screen; 21/22 need one swipe-up.
5. Apply is immediate, sheet stays open; `关闭` at `[1728,438][1848,558]`.
- All 21 tested tiles report `clickable="true"`; **`selected` is always `false`**, so the applied
  tile is only readable from the checkmark/border in a screenshot, or from the settings label.
- Fixed-brightness themes: 浅/深/跟随系统 `clickable="false"` + note `该主题为设计固定亮度`.
  Theme 22: segments clickable + note `仅官方主题支持浅/深双亮度`.

## Sweep (9 applies) and engine PID
| time | theme | main `pi` PID |
|---|---|---|
| 13:49:22 | 22 | 10765 |
| 13:49:45 | 09 | 10765 |
| 13:50:19 | 06 | 10765 |
| 13:50:25 | 20 | 10765 |
| 13:50:30 | 21 | 10765 |
| 13:50:34 | 15 | 10765 |
| 13:52:28 | 22 | 10765 |
| 13:55:41 | 22 | 10765 |
| 13:56:53 | 21 | 10765 |
| 13:57:56 | 15 (restore) | 10765 |
| 13:58:47 end | 15 | 10765 (ETIME 29:05) |

Idle control: 12 s at 0.4 s sampling → only 10765 (100+47 samples), no extra `pi`.
During applies a **second short-lived `pi`** appears (PIDs 14509, 14755, 14820, 16195, 18818),
lifetime ≈2 s (8 samples @0.25 s for 16195). logcat at 13:52:28.774 shows a fresh `libnode.so`
launch under `com.pipocket.pipoc` (node_libs loads) at the moment of the tap.
Raw sampling: `ps-sample.txt`, `transient-catch.txt` (catch attempt missed the rename race).

## Probes without model tokens
- Engine page: `引擎运行中 · 已自愈 0 次 · 电池白名单 ✓ · 上次自检 1.7s ✓`, live `RPC 延迟`
  777ms → 0.59ms → 0.46ms → 34.6ms → 2.76ms, `MCP 生态 100% OK`.
- Sessions page opened after 6 switches: 14 session rows incl. `subagent-oracle-72a3015c…`
  and the live chat at `今天 13:30 · 9 条`.
- `连通性自检` is **not** free: its dialog says it sends a minimal message to the model
  (“只回复 OK”, 极小额调用, message stays in session). Cancelled, no call made.

## Paid check (2 calls)
- Theme 22, 13:56:15: prompt `Reply with exactly THEMEOK` → reply `THEMEOK`; chip `$0.00`,
  `3 轮 · 5 步 · 100 tok/s · 45.6k tok · 缓存命中 91.4%`, header `11 条`.
- Theme 21, 13:57:21: same prompt → reply `THEMEOK`; `$0.00`,
  `4 轮 · 6 步 · 85 tok/s · 55.3k tok · 缓存命中 92.6%`, header `13 条`.
- Sessions list after both: `今天 13:57 · 13 条 · <$0.01`. No 429 / balance error.

## State at end
Theme label re-read `App 主题（当前：有机亲自然）` = 15 (baseline, not 21 — restoring 21 would have
been a config change). App left on 聊天 page, keyboard closed, 13 条, `$0.00`.
Device-side `/sdcard/u*.xml` dumps deleted; screenshots pulled with `exec-out` (no device copies).

## Labels
- FACT: main engine PID 10765 constant across all 9 applies; no `引擎已重启` toast; no FATAL/ANR
  for pipoc in logcat; both paid replies exactly `THEMEOK`; displayed cost `$0.00` / `<$0.01`.
- INFERENCE: theme switching does not restart the chat engine; it does fire a one-shot node/`pi`
  CLI (~2 s) per apply, whose purpose is unknown and which is not the session engine.
- UNKNOWN: what that one-shot CLI runs (cmdline reads back as bare `pi`); whether sessions list is
  read via RPC or from `sessionDir`; why engine log pane ends at 11:06:57 while ps shows start
  13:29:42 (pane may show the 400-line head only).
