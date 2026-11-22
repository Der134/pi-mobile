import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-14s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-14s %s' % (path, tag))
    N[0] += 1
    return True


ok = True
ok &= sub('CHANGELOG.md',
          '- **代码 HEAD = `9f7880c`**（2026-10-10：**A9 会话列表「只看当前工作区」开关（默认关）**，**v1.2.20 / 209**）；\n'
          '  上一里程碑 = `861a728`',
          '- **代码 HEAD = `3eba5cd`**（2026-10-10：**A9 组头连续化 + 过滤空态/一键出口** + **B16 诊断面扩到对话级失败**，**v1.2.22 / 211**）；\n'
          '  上一里程碑 = `9f7880c`（**A9 会话列表「只看当前工作区」开关（默认关）**，**v1.2.20 / 209**）、`861a728`',
          'CHANGELOG 代码 HEAD')

ok &= sub('CHANGELOG.md',
          '  **当前交付产物 = v1.2.20 / 209**（**单包** `pipocket-v1.2.20-arm64-release.apk` · 72,327,070 B · sha256 `5A351C90…CCB5`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.20.md](pipocket/releases/VERSIONS-v1.2.20.md)；同批 v1.2.19 / 208 见\n'
          '  [VERSIONS-v1.2.19.md](pipocket/releases/VERSIONS-v1.2.19.md)、v1.2.18 / 207 见 [VERSIONS-v1.2.18.md](pipocket/releases/VERSIONS-v1.2.18.md)），\n'
          '  **构建于 `9f7880c` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          '  **当前交付产物 = v1.2.22 / 211**（**单包** `pipocket-v1.2.22-arm64-release.apk` · 72,327,006 B · sha256 `E3FE19AD…37D7`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.22.md](pipocket/releases/VERSIONS-v1.2.22.md)；同日中间版 v1.2.21 / 210（`42E9B203…C1A8`，B16 门控错误）\n'
          '  与 v1.2.20 / 209 见各 `VERSIONS-v*.md`），\n'
          '  **构建于 `3eba5cd` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          'CHANGELOG 当前交付')

ok &= sub('CHANGELOG.md',
          '- **口径区分**：phase/交付基线 = **phase-138 / v1.2.20 / 209**；**代码基线 = HEAD `9f7880c`**\n'
          '  （历史口径：phase-137 / v1.2.19 / 208 / `861a728`；',
          '- **口径区分**：phase/交付基线 = **phase-139 / v1.2.22 / 211**；**代码基线 = HEAD `3eba5cd`**\n'
          '  （历史口径：phase-138 / v1.2.20 / 209 / `9f7880c`；phase-137 / v1.2.19 / 208 / `861a728`；',
          'CHANGELOG 口径区分')

ok &= sub('CHANGELOG.md', '## 版本总表（当前交付 = **v1.2.20 / 209**）',
          '## 版本总表（当前交付 = **v1.2.22 / 211**）', 'CHANGELOG 版本总表头')

ok &= sub('CHANGELOG.md', '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n',
          '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n'
          '| **v1.2.22 / 211** | phase-139 | 2026-10-10 | **A9 组头连续化 + 过滤空态/一键出口** + **B16 诊断面扩到对话级失败（方案 A）**：'
          '① 代码 —— 纯函数 `orderSessionsByWorkspace`（簇顺序=簇内最新、簇内 mtime 降序）⇒ 组头连续化（真机 **7 卡/2 组头**，此前 default/Download/default 三段）；'
          '`_emptyText()` 三分支 + 空态 **「显示全部工作区」**（真机点后开关回 `全部工作区`）；'
          'B16 = `prompt` 只记时刻不落「→」行，入帧落 `success:false` 的 response / `message_end` 失败 / `error` 事件，'
          '判据固化为纯函数 **`messageEndFailed`**（读 `message.stopReason` / `message.errorMessage`，与 `chat_reducer` UI 口径一致）；'
          '② **首版踩坑（v1.2.21，同日中间版）** —— 门控误读**顶层** `stopReason` ⇒ 真机造出的对话级失败**一条帧都没落**，同日修正出 v1.2.22；'
          '③ **真机（FACT，零计费）** —— `httpProxy=127.0.0.1:9` 造真失败 ⇒ 诊断包含 **4 条 `message_end`**（`stopReason:"error"` + `errorMessage:"Connection error."`，usage 全 0）；'
          '正常对话**零新增帧**（新包 429 行中 `[diag]` 40 = 历史 36 + 本轮 4）；脱敏沿用（`org-***`/`ak-fcqu***`）；'
          '④ 测试 39/39（+`diag_failure_frames_test` 19 条、filter 测试增至 25 条）；闸门全绿；装机 1.2.21 → 1.2.22。'
          '方法论（判据字段位置 / IME 遮挡下点不到控件 / `input text` 空格截断）回写 LESSONS L49 |\n',
          'CHANGELOG 版本总表新行')

ok &= sub('CHANGELOG.md',
          '产物体积（**当前版 = v1.2.20，单包**）：`pipocket-v1.2.20-arm64-release.apk` **72,327,070 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.20.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.19 为 72,296,306 B；',
          '产物体积（**当前版 = v1.2.22，单包**）：`pipocket-v1.2.22-arm64-release.apk` **72,327,006 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.22.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.21 为 72,326,794 B；v1.2.20 为 72,327,070 B；v1.2.19 为 72,296,306 B；',
          'CHANGELOG 产物体积')

entry = '''### 2026-10-10（六十一期）— **A9 余项（组头连续化 + 过滤空态/一键出口）** + **B16 诊断面扩到对话级失败**（**v1.2.21 → v1.2.22 / 211**）

**用户指令**：「先把平板继续做完」⇒ 接手 TODO 平板剩余项，本轮先做 A9 余项与 B16（方案 A，TODO 里标为「推荐先议」）。

1. **A9 余项（FACT）**：新增纯函数 **`orderSessionsByWorkspace`**（簇顺序 = 各簇内**最新会话**的先后，簇内保持 mtime 降序）
   ⇒ **组头连续化**：真机用两个异工作区夹具（`dlonly.jsonl` = Download / `defonly.jsonl` = default）造交错 mtime，
   得到 **7 卡 / 2 个组头**（`default` → `Download`），**不再是 `default/Download/default` 三段**；
   空态新增三分支文案（含「**当前工作区下没有匹配「q」的会话。**」）+ **「显示全部工作区」一键关过滤**（真机点它后开关回 `全部工作区` ✓）。
   测试 `session_workspace_filter_test` 增至 **25 条**。
2. **B16 方案 A（FACT）**：`prompt` **只记时刻**（不落「→」行）；入帧落 ① `success:false` 的 `response`、
   ② `message_end` 且判据命中失败、③ pi 的 `error` 事件帧；判据固化为纯函数 **`messageEndFailed(frame)`**
   （读 `frame['message']['stopReason']=='error'` 或 `frame['message']['errorMessage']` 非空 —— 与 `chat_reducer.dart` 的 UI 口径逐字一致）。
3. **首版踩坑（FACT，v1.2.21）**：第一版门控写的是**顶层** `obj['stopReason']` ⇒ 黑洞代理造出的**真失败一条帧都没落**
   （新包里 `[diag]` 全是历史 compact 帧）。修正后 **v1.2.22 真机取证**：诊断包含 **4 条 `message_end` 失败帧**
   （`stopReason:"error"` + `errorMessage:"Connection error."`，`usage` 全 0 ⇒ **零计费**）。
   **日志量评估**：新包总 429 行，`[diag]` 40 行 = **历史 36 + 本轮 4**（一次尝试一行）⇒ **正常对话零新增**；脱敏沿用（`org-***`/`ak-fcqu***`）。
   ⇒ v1.2.21 同日被 v1.2.22 取代（同版号重打会破坏「一版一产物」纪律，故升版号；中间版如实登记在交付记录 §1）。
4. **方法论（本轮新增，已回写 [LESSONS.md](LESSONS.md) L49）**：① **出帧为空先怀疑判据字段位置**（换数据源对照 UI 口径 ⇒ 一层字段之差）；
   ② **IME 覆盖时 uiautomator 坐标点不到 App 控件**（本轮点到键盘，查询被改成 `DLONLYy`）⇒ 安全收键盘 = 先 `dumpsys input_method | grep mInputShown=true`
   确认显示、再发**一次** BACK，并**前后断言 `mCurrentFocus` 仍是目标包**（ESC 在本机无效）；
   ③ `adb shell input text` 的空格在部分布局会被截断（三条失败探针的会话标题只剩 `reply`）⇒ 自动化判据别依赖完整提示词文本。
5. **闸门**：`dart analyze` 0 / 逻辑测试 **39/39**（+`diag_failure_frames_test` 19 条）/ 单包前台构建 `√ Built …(69.0MB)` /
   两版产物**双读 + zip + 镜像一致** / 装机 **1.2.21 → 1.2.22**。交付记录 [VERSIONS-v1.2.22.md](pipocket/releases/VERSIONS-v1.2.22.md)。
6. **设备还原（FACT）**：探针会话全删（DLONLY/DEFONLY + 三条 `reply` 失败探针）；`httpProxy` 回 `默认`；
   诊断帧开关回 **false**（自动压缩/自动重试仍 true）；引擎运行中；自动旋转 `accel=1`；前台 = PiPocket。

'''
ok &= sub('CHANGELOG.md', '### 2026-10-10（六十期）', entry + '### 2026-10-10（六十期）', 'CHANGELOG 六十一期')

# TODO：A9 余项结项 + B16 结项 + 基线
ok &= sub('TODO.md',
          '- **残余**：组头可能不连续（列表按 mtime 排序、分组只看相邻 ⇒ 7 条 3 组头；与本改动无关，改法待拍板）；搜索与过滤为「与」关系未确认；"当前工作区未知⇒不过滤"仅纯函数覆盖。',
          '- **余项已补齐（FACT，v1.2.22 / 211）**：① **组头连续化** —— 纯函数 `orderSessionsByWorkspace`（簇顺序=簇内最新、簇内 mtime 降序）⇒ 真机 **7 卡/2 组头**；'
          '② **过滤空态** —— 三分支文案 + **「显示全部工作区」一键关过滤**（真机点后开关回 `全部工作区`）；'
          '③ 残余：搜索与过滤为「与」关系（未与用户确认）；"当前工作区未知⇒不过滤"仅纯函数覆盖；**空态动作会被软键盘遮挡**（须先收键盘，见 LESSONS L49）。',
          'TODO A9 余项')

ok &= sub('TODO.md', '- **B16（新，2026-10-10，**待用户拍板**）诊断面只覆盖 compact/abort ⇒ 对话级失败无取证路径**：',
          '- **B16**（2026-10-10）诊断面只覆盖 compact/abort ⇒ 对话级失败无取证路径：✅ **已按方案 A 落地并真机取证（2026-10-10，v1.2.22 / 211）**\n'
          '  —— `prompt` 只记时刻不落「→」行；入帧落 `success:false` 的 response / `message_end` 失败 / `error` 事件；判据纯函数 `messageEndFailed`\n'
          '  （读 `message.stopReason` / `message.errorMessage`）。**真机（零计费）**：黑洞代理造失败 ⇒ 诊断包 **4 条 `message_end`**（`stopReason:error`+`errorMessage`，usage 全 0）；\n'
          '  正常对话**零新增帧**（429 行中 `[diag]` 40 = 历史 36 + 本轮 4）。**首版踩坑**：v1.2.21 误读顶层 `stopReason` ⇒ 一条没落（同日修正）。\n'
          '  残余：`response(success:false)` 的**真实 provider 失败**样本未单独复跑（本轮用的是本地连接失败）；\n'
          '  原条目（保留）：- **B16（新，2026-10-10，**待用户拍板**）诊断面只覆盖 compact/abort ⇒ 对话级失败无取证路径**：',
          'TODO B16 结项')

ok &= sub('TODO.md', '> 当前交付 = **v1.2.20 / 209**（phase-138），逻辑测试基线 = **38/38 文件**，构建 = **单包**（不再带 `--flavor`）。',
          '> 当前交付 = **v1.2.22 / 211**（phase-139），逻辑测试基线 = **39/39 文件**，构建 = **单包**（不再带 `--flavor`）。',
          'TODO §B 基线')
ok &= sub('TODO.md', '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **38/38**（当前基线）；',
          '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **39/39**（当前基线）；', 'TODO 判据 3')
ok &= sub('TODO.md', '4. 每版必跑：`dart analyze` + 逻辑测试（当前 38/38）',
          '4. 每版必跑：`dart analyze` + 逻辑测试（当前 39/39）', 'TODO 每版必跑')

# MEMORY / PROJECT / RESEARCH
ok &= sub('MEMORY.md',
          '- 当前交付 **v1.2.20 / 209**（phase-138，2026-10-10，**A9 会话列表「只看当前工作区」开关（默认关）**；',
          '- 当前交付 **v1.2.22 / 211**（phase-139，2026-10-10，**A9 组头连续化 + 过滤空态/一键出口** + **B16 诊断面扩到对话级失败**；'
          '上一版 v1.2.20 / 209 = A9「只看当前工作区」开关（默认关）；',
          'MEMORY 当前交付')
ok &= sub('MEMORY.md', '→ 现「**v1.2.20 / 209**」（代码 HEAD `9f7880c`', '→ 现「**v1.2.22 / 211**」（代码 HEAD `3eba5cd`', 'MEMORY 已更正链')
ok &= sub('MEMORY.md', '**当前三处一致 = v1.2.20 / 209，无漂移（2026-10-10 v1.2.20 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          '**当前三处一致 = v1.2.22 / 211，无漂移（2026-10-10 v1.2.22 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          'MEMORY 三处一致')
ok &= sub('MEMORY.md', '- **流式中发送 = steer / followUp 二选一**（2026-10-10 五十八期实测）：',
          '- **`message_end` 的失败信息在 `message.*` 里**（2026-10-10 B16，v1.2.22）：判对话级失败要读 '
          '**`frame["message"]["stopReason"] == "error"`** 或 **`frame["message"]["errorMessage"]` 非空** —— '
          '**不是**顶层 `stopReason`（首版按顶层读 ⇒ 真机诊断帧一条没落）。纯函数 `messageEndFailed()`（`engine_log.dart`）固化该判据，'
          '与 `chat_reducer.dart` 的 UI 口径一致。\n'
          '- **流式中发送 = steer / followUp 二选一**（2026-10-10 五十八期实测）：',
          'MEMORY message_end 口径')

ok &= sub('PROJECT.md',
          '- 当前交付 **v1.2.20 / 209**（phase-138，2026-10-10；**A9 会话列表「只看当前工作区」开关（默认关）**；',
          '- 当前交付 **v1.2.22 / 211**（phase-139，2026-10-10；**A9 组头连续化 + 过滤空态/一键出口** + **B16 诊断面扩到对话级失败**；\n'
          '  上一版 v1.2.20 / 209 = A9「只看当前工作区」开关（默认关）；',
          'PROJECT 当前交付')
ok &= sub('PROJECT.md', '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.20.md](pipocket/releases/VERSIONS-v1.2.20.md)）',
          '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.22.md](pipocket/releases/VERSIONS-v1.2.22.md)）', 'PROJECT VERSIONS 链接')
ok &= sub('PROJECT.md', '- 代码基线 = HEAD `9f7880c`（2026-10-10：**A9 会话列表工作区过滤开关** + 升版 v1.2.20/209）；此前 `861a728`',
          '- 代码基线 = HEAD `3eba5cd`（2026-10-10：**A9 余项 + B16 诊断面扩类型** + 升版 v1.2.22/211）；此前 `9f7880c`（A9 过滤开关 + v1.2.20/209）、`861a728`',
          'PROJECT 代码基线')
ok &= sub('PROJECT.md', '- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **38/38**）',
          '- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **39/39**）', 'PROJECT 测试基线')
ok &= sub('PROJECT.md', '- 交付装机（2026-10-10 **v1.2.20/209** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.20/209** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          '- 交付装机（2026-10-10 **v1.2.22/211** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.22/211** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          'PROJECT 装机')
ok &= sub('RESEARCH.md', '> 当前交付 **v1.2.20 / 209**', '> 当前交付 **v1.2.22 / 211**', 'RESEARCH 当前交付')

# LESSONS L49
l49 = '''

## L49 诊断「出帧为空」先怀疑判据字段位置；IME 覆盖下点不到 App 控件（2026-10-10，v1.2.22）

- **FACT**：
  ① **B16 首版真机一条失败帧都没落** —— 门控写的是**顶层** `obj['stopReason'] == 'error'`，而 pi 的失败信息在
     **`frame['message']['stopReason']` / `frame['message']['errorMessage']`**（App 的 `chat_reducer.dart:543-544` 一直就是这么读的）。
     **一层字段之差** ⇒ 新诊断包里 `[diag]` 全是历史帧，看起来像"功能没生效"；
  ② **软键盘覆盖时，uiautomator 坐标点不到 App 控件**：语义树给的是 **Flutter 布局坐标**，键盘浮在上层 ⇒ 点击落到键盘。
     本轮点空态里的「显示全部工作区」实际敲进了 `y`（搜索词变成 `DLONLYy`），差点误判成「动作按钮失效」；
  ③ **ESC（keyevent 111）在本机不收起键盘**；而 **IME 显示时发一次 BACK 只收键盘**（实测 IME `mInputShown` 1→0、
     前台仍是 `com.pipocket.pipoc`）—— 这才是「BACK 会退 App」规则的安全例外（该规则针对**无** IME/面板时的 BACK）；
  ④ `adb shell input text` 的空格在部分布局会被截断（三条失败探针的会话标题只剩 `reply`）。
- **Rule**：
  ① **出帧/日志为空时，第一嫌疑是"判据字段位置"**，不是"功能没实现"——换一条**独立数据源**对照（本例：UI 侧 reducer 的读法）往往一眼定位；
     落判据时**写成纯函数 + 断言**（含一条"错位置不算"的反例断言），把坑固化；
  ② 会弹软键盘的界面：**点击前先确认 IME 状态**（`dumpsys input_method | grep mInputShown=true`），
     需要时**安全收键盘**（确认显示 → 发一次 BACK → **复断言前台包名**）；ESC 不可依赖；
  ③ **自动化判据不要依赖输入框里的完整文本**（`input text` 可能截断），用不变量（条数/结点存在/状态回读）判别；
  ④ 一次失败要留"为什么"：诊断帧里带上 `errorMessage` 原文（本例 `Connection error.`）+ usage（本例全 0 ⇒ 零计费）。
'''
p = ROOT + r'\LESSONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + l49)
print('HIT   LESSONS.md     L49')
N[0] += 1

print('\n共 %d 处命中' % N[0])
if not ok:
    print('!! 有 MISS')
