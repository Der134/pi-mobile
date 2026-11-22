import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')

tl = """
### 2026-10-10（四十四期）— **ISSUE-089 诊断包脱敏漏口修复** + **A3 另一半**（跨供应商 + 客户端中止）（v1.2.11 / 200）

**用户指令**：「继续」（承接上轮末尾的 A3 另一半计划；预算上限 $0.1）。

1. **发现（FACT，安全向）**：跨供应商对照时，Kimi 429 与 opencode-go 429 的**原始错误文本**出现在引擎日志与诊断帧里 ——
   含 `org-038d9cf6df854204a9fef58f9e9bd55f`、`<ak-fcqugx8chnc111cfmhd1>`、`wrk_01M2MQTFGAC70S4F1DNB016XFA`。
   而 `EngineLog.redactLine` 旧规则只覆盖 `sk-` 前缀 / `Bearer` / JSON 凭据字段 ⇒ **这三类标识既落引擎日志、也进导出的诊断包**
   （诊断包是「可外发」交付物）⇒ 违反 AGENTS §5.4「宁可误伤不可漏」⇒ 立 **ISSUE-089**。
2. **修复（FACT）**：`redactLine` 扩为五条规则并按序应用 —— JSON 凭据字段 → token 前缀族
   （`sk|ak|pk|rk|api|key|tok|token`，保留「前缀+4 位」）→ 平台标识符
   （`org|wrk|acct|account|team|project|workspace|tenant|user|uid` + 分隔符 + ≥8 位，只留前缀）→ `<id>`⇒`<***>` → `Bearer`。
3. **测试与真机（FACT）**：`compact_diag_frame_test` **+11 断言**（三类**真实样本**被打码且只留前缀、`<裸 id>` 归一、
   **3 条负例**不被误伤：`compaction_start`／`user-agent`／`key-value pairs ok`）⇒ 逻辑测试 **32/32**；
   **真机导出诊断包**（`/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/…`，36,574 字节）：
   三处真实标识 **0 泄露**、打码形态（`ak-fcqu***`／`org-***`／`wrk-***`）齐备。
4. **A3 另一半（FACT）**：同一份 ~30.6k tokens 合成会话（`/import` 导入，零成本）跨供应商手动压缩 ——
   `deepseek·v4-pro` **成功 7,206 ms**；`moonshotai-cn·kimi-k3` **807 ms 失败 429（账户余额不足/已暂停）**；
   `opencode-go·qwen3.8-max` **1,039 ms 失败 429（Go 月度用量上限）**；
   **中止样本**：触发后 2 秒手动停引擎 ⇒ `compaction_end(aborted:true, willRetry:false)` +
   `response(success:false, error="Compaction cancelled", elapsedMs=7078)` + `引擎退出 code=143`
   ⇒ **客户端中止第一次有痕**，历史「3 次 abort 无痕」的解释就是**当时诊断面没开**（v1.2.9 实测 400 行日志零 compact 行）。
5. **两条自我更正（FACT）**：① 诊断帧**确实**落 RPC response 帧且**带 `elapsedMs`**（上一轮说「未落」是没滚到那一行）；
   ② qwen3.8-max 那次**确实发出了请求**（id=r30，1,039 ms 失败）—— 上一轮读的是**滞后日志视图**。
6. **闸门**：`dart analyze` 0；逻辑测试 32/32；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.11/200，数据保留）。
7. **花费（FACT）**：本轮 1 次成功压缩 + 1 次中止 + 2 次被拒 429（**未计费**）⇒ **≈$0.005 以内**，未超 $0.1。
8. **设备还原（FACT）**：诊断帧关回 OFF、**自动压缩保持 ON**、4 个探针会话删除、**107 个临时文件**清理、引擎强制重启；
   诊断包导出物删除；更早会话遗留文件未动。
9. **仍未做（如实）**：App 侧压缩期间**无停止按钮**（历史「用户点停止」路径本版不可达，需另立小项）；跨供应商只覆盖 3 家；
   `AKIA…`/`AIza…` 等无分隔符标识未覆盖。
"""

p = ROOT / 'CHANGELOG.md'
t = p.read_text(encoding='utf-8')
a = "## 时间线（倒序）\n"
if a in t:
    p.write_text(t.replace(a, a + tl, 1), encoding='utf-8')
    print('CHANGELOG 时间线已插入（四十四期）')
else:
    print('MISS CHANGELOG anchor')

# LESSONS L40：日志/诊断包脱敏要按「provider 会回显什么」扩，不能只认自家 key 格式
p2 = ROOT / 'LESSONS.md'
t2 = p2.read_text(encoding='utf-8')
idx = "| L39 | **有诊断代码 ≠ 可诊断**：开关若只藏在 App 私有目录的自定义配置键里，用户永远打不开（A3 卡了一整天就此一项） |"
row = idx + "\n| L40 | **脱敏要按「上游会回显什么」扩**：provider 错误文本会带 `ak-`/`org-`/`wrk_` 等自家格式之外的标识；诊断包一旦外发就收不回 |"
if 'L40' not in t2:
    if idx in t2:
        t2 = t2.replace(idx, row, 1)
        print('LESSONS 索引已加 L40')
    else:
        print('MISS L39 索引行')
sec = """

---

## L40 脱敏规则要按「上游会回显什么」来扩（2026-10-10，v1.2.11 / ISSUE-089）

- **FACT**：诊断帧与诊断包的脱敏只认 `sk-` 前缀 token / `Bearer` / JSON 凭据字段 —— 这是我们**自己**的凭据形态。
  但 provider 的**错误文本**会回显**它们自己**的标识：Moonshot 429 带 `org-038d…` 与 `<ak-fcqugx…>`、
  opencode-go 429 带 `wrk_01M2…`。这些既落引擎日志、也进**可外发的诊断包**。
- **为什么会漏**：脱敏清单是照着「我们写出去的 secret 长什么样」列的，而**真正的泄露面是「上游原样回给我们的东西」**。
- **Rule**：
  ① 凡是「把原文写进可外发文件」的路径（诊断包、日志导出、崩溃报告），脱敏清单必须**同时覆盖上游回显形态**：
     密钥前缀族（`sk|ak|pk|rk|api|key|tok`…）、平台标识符（`org|wrk|acct|workspace|tenant|user`…）、`<id>` 包裹形态；
  ② 每接一个新供应商/新网关，**回看一次**这份清单（新前缀很可能是无分隔符形态，如 `AKIA…`/`AIza…` —— 当前**仍未覆盖**）；
  ③ 验证不要只看单测：**导出真实诊断包，grep 已泄露过的原串**（本轮即用此法：0 泄露 + 打码形态齐备）；
  ④ 诊断包落点固定在 `/sdcard/Android/data/<pkg>/files/diagnostics/`（adb 可读）⇒ 自检成本很低，应常态化。
"""
if '## L40' not in t2:
    t2 = t2 + sec
    print('LESSONS 正文已加 L40')
p2.write_text(t2, encoding='utf-8')
