import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def app(path, text):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + text)
    print('HIT   %-44s append' % path)
    N[0] += 1


app('pipocket/docs/progress.md', '''

---

## phase-139（2026-10-10）— A9 余项（组头连续化 + 过滤空态/一键出口）+ B16（诊断面扩到对话级失败，方案 A）｜v1.2.21 / 210 → **v1.2.22 / 211**

- **用户指令**：「先把平板继续做完」⇒ 接手 TODO 里平板剩余项，先做 A9 余项与 B16。
- **A9 余项（FACT）**：新增纯函数 `orderSessionsByWorkspace`（簇顺序 = 簇内最新会话先后、簇内保持 mtime 降序）⇒
  **组头连续化**：真机 7 卡 / **2 个组头**（不再 `default/Download/default` 三段）；空态新增三分支文案 +
  **「显示全部工作区」一键关过滤**（真机点它后开关回 `全部工作区` ✓）；测试增至 **25 条**。
- **B16 方案 A（FACT）**：`prompt` 只记时刻不落「→」行；入帧落 `success:false` 的 response / `message_end` 失败 / `error` 事件；
  新增纯函数 **`messageEndFailed(frame)`**（读 `message.stopReason` / `message.errorMessage`，与 `chat_reducer` UI 口径一致）。
  **首版踩坑**：v1.2.21 读的是**顶层** `stopReason` ⇒ 黑洞代理造出的真失败**一条帧都没落**；修正后 v1.2.22 真机取证
  **4 条 `message_end` 失败帧**（`stopReason:"error"` + `errorMessage:"Connection error."`，usage 全 0 ⇒ **零计费**），
  且**正常对话零新增帧**（新包 429 行中 `[diag]` 40 行 = 历史 36 + 本轮 4）。
- **方法论**：① 出帧为空先怀疑**判据字段位置**（换数据源对照 UI 口径）；② **IME 遮挡**下 uiautomator 坐标点不到控件
  （本轮点到键盘把查询变成 `DLONLYy`）⇒ 安全收键盘 = 先 `dumpsys` 确认 IME 显示、发一次 BACK、**前后断言前台包名**；
  ③ `input text` 空格在部分布局会截断（三条失败探针标题只剩 `reply`）。
- 闸门：analyze 0 / 逻辑测试 **39/39** / 单包构建 `√ Built 69.0MB` / 两版产物双读 + zip + 镜像一致 / 装机 **1.2.21 → 1.2.22**。
- 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §15；交付记录 `releases/VERSIONS-v1.2.22.md`（含 1.2.21 中间版登记）。
''')

app('pipocket/docs/acceptance.md', '''

## 45. A9 余项 + B16 诊断面扩类型（phase-139，2026-10-10，v1.2.22 / 211）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 组头连续化 | 交错 mtime 的异工作区会话 ⇒ 组头不再 A/B/A | ✅ 7 卡 / 2 组头 |
| 2 | 组头连续化不丢条目 | 条目数不变、簇内仍最新在前 | ✅ 25 条断言（含 6 条排序） |
| 3 | 过滤空态三分支 | 无命中+过滤 / 仅无命中 / 仅过滤 | ✅ 真机命中 `当前工作区下没有匹配「DLONLY」的会话。` |
| 4 | 空态一键出口可用 | 点「显示全部工作区」⇒ 开关回 `全部工作区` | ✅（先按 §5.3 法收键盘再点） |
| 5 | B16 失败帧落盘 | 真机含对话级失败的诊断包含 `success:false` 或 `message_end` 失败帧 | ✅ 4 条 `message_end`（`stopReason:error` + `errorMessage`） |
| 6 | B16 不噪音化正常对话 | 正常回合不新增 `[diag]` 行 | ✅ 新包 429 行，`[diag]` 仅 +4 |
| 7 | 脱敏不变 | 导出行内 token 已掩码 | ✅ `org-***` / `ak-fcqu***` |
| 8 | 判据字段位置（首轮踩坑固化） | 纯函数 `messageEndFailed` 断言「顶层 stopReason 不算」 | ✅ 19 条契约/纯函数断言 |
| 9 | 闸门 | analyze 0 + 测试全绿 + 单包构建 + 装机 | ✅ 39/39；`E3FE19AD…37D7` |
| — | **过程登记** | v1.2.21（同日中间版）：A9 同内容 + B16 门控错误（一层字段之差）⇒ 真机零出帧 | ⚠️ 已如实登记于 `VERSIONS-v1.2.22.md` §1 |
''')
print('\n共 %d 处' % N[0])
