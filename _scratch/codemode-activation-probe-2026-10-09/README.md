# codemode 激活设备级 A/B 证据（2026-10-09）

> 目的：把 ISSUE-081 验收 #1「重启引擎后该工具真的进入活跃工具集（设备级证据，不是只看 UI 开关态）」坐实，
> 并给出用户拍板 (a) 要求的「开启前后 prompt 体量对照」。
> **全程零真实调用**：用**假 key + 设备本地 mock provider**（项目既有方法 L4），不触网、不计费。
> 结论已外迁：`pipocket/issues/ISSUE-081.md`、根 `TODO.md` §7.1、`CHANGELOG.md`。

## 1. 方法

1. 设备侧起一个 OpenAI 兼容 mock（`mock_openai.mjs`，监听 `127.0.0.1:8788`），**记录 pi 实际发出的请求**：
   `toolCount` / `toolNames` / `bodyBytes` / `systemPromptBytes`，并回一个最小 SSE 响应（`MOCK_OK`）。
2. 临时 agent 目录（`/data/local/tmp/u9probe/agent{A,B}`，**不碰 App 私有数据**）：
   - `auth.json` = `{"deepseek":{"type":"api_key","key":"sk-mock-fake-not-a-real-key"}}`（假 key）
   - `models.json` = `{"providers":{"deepseek":{"baseUrl":"http://127.0.0.1:8788/v1"}}}`（把 deepseek 指向 mock）
   - `settings.json` = A：`defaultTools` 8 项；B：8 项 + `"codemode"`（其余逐字相同）
3. 跑 `pi -p 'say hi'`（A / B 各一次），读 mock 记录的请求摘要。

## 2. 结果（FACT，raw）

pi 两次都正常走完（stdout = `MOCK_OK`）。mock 收到的两行：

```json
{"url":"/v1/chat/completions","model":"deepseek-v4-pro","stream":true,"bodyBytes":9026,"toolCount":8,"toolNames":["read","bash","powershell","edit","write","grep","find","ls"],"systemPromptBytes":2776,"systemMentionsCodemode":true,"messageCount":2}
{"url":"/v1/chat/completions","model":"deepseek-v4-pro","stream":true,"bodyBytes":11138,"toolCount":9,"toolNames":["read","bash","powershell","edit","write","grep","find","ls","codemode"],"systemPromptBytes":2963,"systemMentionsCodemode":true,"messageCount":2}
```

| 指标 | A（无 codemode） | B（含 codemode） | 差 |
|---|---|---|---|
| `toolCount` | 8 | **9** | +1 |
| `toolNames` | …`ls` | …`ls`, **`codemode`** | +codemode |
| `bodyBytes` | 9,026 | **11,138** | **+2,112 B** |
| `systemPromptBytes` | 2,776 | 2,963 | +187 B |

**结论（FACT）**：`settings.json` 的 `defaultTools` 加入 `"codemode"` ⇒ 引擎**真的**把它放进请求的 tools 数组
（不是只写了个配置键）。**token 增量实测 ≈ +2,112 B/请求**（按 3.5–4 B/token 粗估 ≈ **0.5–0.7k token**），
远低于 `codemode.inlineBudget` 默认约 3000 —— 该增量只在用户开启后产生（默认关闭，符合拍板 (a)）。

**旁证（FACT）**：两次 `systemMentionsCodemode` 均为 `true` ⇒ system prompt 里本来就有 codemode 字样
（与「工具是否激活」无关），所以**判据必须看 tools 数组**，不能看 system prompt 里有没有该词。

## 3. 本实验**未**证明的

- [ ] App 设置页开关 → 写 `settings.json` → 同一效果：**UI 侧未验证**（逻辑测试覆盖了纯函数语义，UI 待装机）。
- [ ] 端到端脚本执行：模型发起 `codemode` 调用 → 脚本内再调工具（需真实模型或更强的 mock，未做）。
- [ ] `tool_search` 的同等 A/B（同机制，未单独跑）。

## 4. 复现（逐字）

```powershell
# 设备侧
adb -s 02888C1205441540 push <repo>\_scratch\codemode-activation-probe-2026-10-09\mock_openai.mjs /data/local/tmp/u9probe/mock_openai.mjs
adb -s 02888C1205441540 shell "cd /data/local/tmp/u9probe && LD_LIBRARY_PATH=`$PWD/libs OPENSSL_CONF=/dev/null HOME=`$PWD nohup <nd>/libnode.so mock_openai.mjs > mock.log 2>&1 &"
# <nd> = adb shell dumpsys package com.pipocket.pipoc | grep legacyNativeLibraryDir 的值 + /arm64
adb -s 02888C1205441540 shell "cd /data/local/tmp/u9probe && LD_LIBRARY_PATH=`$PWD/libs OPENSSL_CONF=/dev/null HOME=`$PWD PI_CODING_AGENT_DIR=`$PWD/agentB <nd>/libnode.so pi/pi-apk/dist/bundle/cli.js -p 'say hi'"
adb -s 02888C1205441540 shell 'cat /data/local/tmp/u9probe/mock-req.jsonl'
# 收尾：kill <mock pid>（本次 PID 15029）
```

agent 目录内容（A/B 仅 `defaultTools` 不同）：

```json
// auth.json
{"deepseek":{"type":"api_key","key":"sk-mock-fake-not-a-real-key"}}
// models.json
{"providers":{"deepseek":{"baseUrl":"http://127.0.0.1:8788/v1"}}}
// settings.json（A）
{"defaultThinkingLevel":"off","defaultTools":["read","bash","powershell","edit","write","grep","find","ls"]}
// settings.json（B）
{"defaultThinkingLevel":"off","defaultTools":["read","bash","powershell","edit","write","grep","find","ls","codemode"]}
```
