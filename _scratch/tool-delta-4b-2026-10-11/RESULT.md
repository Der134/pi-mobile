# 4B 内置工具开关改「纯增量」写入 — 证据

日期：2026-10-11 ｜ 执行：feat-tools-delta（PiPocket 实现专员）
原始输出：`analyze.txt`、`tool_delta_test.txt`、`run-logic-tests.txt`（同目录，Tee-Object 原样落盘）

## 1. 改动文件（4 个，全部在写权限内 + 2 个门控测试文件的连带修正）

| 文件 | 改动 |
|---|---|
| `pipocket/app/lib/settings_merge.dart` | 新增 `toolDeltaFrom`；`toggleTool` 改为**纯增量写回**；文档口径更新 |
| `pipocket/app/lib/settings_page.dart` | 仅「内置工具」卡 `_note` 文案（--no-builtin-tools/--exclude-tools 旧口径 → 增量口径）|
| `pipocket/app/test/logic/tool_delta_test.dart` | 新建（42 断言，5 段） |
| `pipocket/app/test/logic/tool_list_test.dart` | 连带：9 条断言假设「写回 = 全量 plain 清单」，按增量口径重写（读了写回值就必须改成读生效集）|
| `pipocket/app/test/logic/pi110_features_test.dart` | 连带：5 条 plain 写回断言按增量口径重写 |

## 2. 命令与原始输出

```
# 在 F:\workspace\pi-mobile\pipocket\app
& F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe analyze
→ Analyzing app...
→ No issues found!

& F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe run test\logic\tool_delta_test.dart
→ tool_delta_test: 42 通过 / 0 失败

# 在 F:\workspace\pi-mobile\pipocket
powershell -File tools\run-logic-tests.ps1
→ tool_delta_test: 42 通过 / 0 失败        (新增文件)
→ tool_list_test: 全部通过                (连带修正后)
→ pi110_features_test: 29 通过 / 0 失败   (连带修正后，原 27)
→ 逻辑测试：52/52 全部通过                (基线 50/50 → 52/52；Grep "^== .*_test.dart ==" 计数 = 52)
```

## 3. 语义锁定（实现过程中由测试反证确立的两条）

1. **迁移不静默关工具**：plain 老配置里不在 pi 默认工具内的已启用项（`powershell`/`grep`/`find`/`ls`）
   必须显式写成 `+name`，否则关掉一个基线条目后它们会随基线一起消失
   （纯增量分支以 `DEFAULT_TOOL_NAMES` 起算，`settings-manager.js:35,90-93`）。
2. **输出对同一生效集唯一（幂等）**：App 清单内的条目一律由 `toolDeltaFrom` 重算，
   否则反复拨同一开关会追加重复 `+name`、并留下与生效集矛盾的 `-name`
   （首版实现即踩此坑，由 `tool_delta_test.dart` ② 幂等/往返断言抓出）。

## 4. 未验证（UNKNOWN）

- 真机 settings.json 落盘后 pi 1.1.0 的实际工具集：本机无设备交互 ⇒ 未验证。
  判据入口（谁接谁跑）：装机后开/关一个开关 → 读 `<pihome>/settings.json` 的 `defaultTools` 应为纯 `+/-`；
  再用 `pi` 的一次性 CLI 或引擎日志确认工具集变化。
- `flutter test`（widget 级）：本机起不来（AGENTS §5.3），设置页文案只经 `dart analyze` 与人工阅读复核。
