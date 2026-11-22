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
          '- **代码 HEAD = `3eba5cd`**（2026-10-10：**A9 组头连续化 + 过滤空态/一键出口** + **B16 诊断面扩到对话级失败**，**v1.2.22 / 211**）；\n'
          '  上一里程碑 = `9f7880c`',
          '- **代码 HEAD = `014a9c1`**（2026-10-10：**ISSUE-096 陈旧 npmCommand 清理**（v1.2.23/212）+ **ISSUE-097 npm 目录丢失自愈**（v1.2.24/213）'
          '+ B14/B5/B6 设备级取证）；\n'
          '  上一里程碑 = `3eba5cd`（A9 余项 + B16，**v1.2.22 / 211**）、`9f7880c`',
          'CHANGELOG 代码 HEAD')

ok &= sub('CHANGELOG.md',
          '  **当前交付产物 = v1.2.22 / 211**（**单包** `pipocket-v1.2.22-arm64-release.apk` · 72,327,006 B · sha256 `E3FE19AD…37D7`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.22.md](pipocket/releases/VERSIONS-v1.2.22.md)；同日中间版 v1.2.21 / 210（`42E9B203…C1A8`，B16 门控错误）\n'
          '  与 v1.2.20 / 209 见各 `VERSIONS-v*.md`），\n'
          '  **构建于 `3eba5cd` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          '  **当前交付产物 = v1.2.24 / 213**（**单包** `pipocket-v1.2.24-arm64-release.apk` · 72,327,050 B · sha256 `AF5A6C4F…DC2A`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.24.md](pipocket/releases/VERSIONS-v1.2.24.md)；同批 v1.2.23 / 212 见\n'
          '  [VERSIONS-v1.2.23.md](pipocket/releases/VERSIONS-v1.2.23.md)；v1.2.22 / 211 与同日中间版 v1.2.21 / 210 见各 `VERSIONS-v*.md`），\n'
          '  **构建于 `014a9c1` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          'CHANGELOG 当前交付')

ok &= sub('CHANGELOG.md',
          '- **口径区分**：phase/交付基线 = **phase-139 / v1.2.22 / 211**；**代码基线 = HEAD `3eba5cd`**\n'
          '  （历史口径：phase-138 / v1.2.20 / 209 / `9f7880c`；',
          '- **口径区分**：phase/交付基线 = **phase-140 / v1.2.24 / 213**；**代码基线 = HEAD `014a9c1`**\n'
          '  （历史口径：phase-139 / v1.2.22 / 211 / `3eba5cd`；phase-138 / v1.2.20 / 209 / `9f7880c`；',
          'CHANGELOG 口径区分')

ok &= sub('CHANGELOG.md', '## 版本总表（当前交付 = **v1.2.22 / 211**）',
          '## 版本总表（当前交付 = **v1.2.24 / 213**）', 'CHANGELOG 版本总表头')

ok &= sub('CHANGELOG.md', '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n',
          '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n'
          '| **v1.2.24 / 213** | phase-140 | 2026-10-10 | **ISSUE-097 修复：`<support>/npm` 丢失后不会自愈** —— 根因 = `extractNpm()` 只在 '
          '`extractPi()`（用户点「安装引擎资产」）里跑，而 `start()` 只调 `_injectNpmCommand()` ⇒ 已装机后 npm 目录丢失**永不自愈**'
          '（引擎照跑、npm 能力静默消失、UI 无提示）；修法 = `start()` 在注入前补一次**幂等** `extractNpm()`（健康时仅一次 `existsSync`）；'
          '**真机** = 设备 npm 目录缺失状态下装 1.2.24 重开 ⇒ `npm 命令（npmCommand）` 由「默认」恢复为 `…/npm/bin/npm-cli.js`；测试 40/40 |\n'
          '| **v1.2.23 / 212** | phase-140 | 2026-10-10 | **ISSUE-096 修复：npm 入口缺失时留下指向不存在文件的陈旧 `npmCommand`** —— '
          '现象 = 删 `<support>/npm` 后 `npm-cli.js` 不存在但 `settings.json` 的 `npmCommand` 仍指向它，且「删目录+重启」前后 sha256 逐字节相同；'
          '根因 = `_injectNpmCommand()` 入口缺失时**直接 return**；修法 = 只清「本 App 写过的那条」（末项 `npm-cli.js`），用户自定义不动；'
          '**真机** = 路径 → None、引擎照常启动（pid 8829）。同批 **B5/B6/B14 设备级取证**（debug+release 签名试验包 + `run-as`）：'
          'B5 = marker 启动写入/用户停止删除/再启动重写/**冷启动自动拉起**（force-stop 后重开自动出现引擎 pid）；'
          'B6 = `kill -9` 后 **+8s 新 pid**、引擎卡 `已自愈 1 次`（0→1）、marker 保留；B14 = 无 npm 入口时**引擎可启动** + '
          '`settings.json` 前后**逐字节相同**（未注入/未改动） |\n',
          'CHANGELOG 版本总表新行')

ok &= sub('CHANGELOG.md',
          '产物体积（**当前版 = v1.2.22，单包**）：`pipocket-v1.2.22-arm64-release.apk` **72,327,006 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.22.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.21 为 72,326,794 B；',
          '产物体积（**当前版 = v1.2.24，单包**）：`pipocket-v1.2.24-arm64-release.apk` **72,327,050 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.24.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.23 为 72,327,038 B；v1.2.22 为 72,327,006 B；v1.2.21 为 72,326,794 B；',
          'CHANGELOG 产物体积')

entry = '''### 2026-10-10（六十二期）— **B5/B6/B14 设备级取证**（debug+release 签名试验包）→ 连带修掉 **ISSUE-096**（v1.2.23 / 212）与 **ISSUE-097**（v1.2.24 / 213）

**用户指令**：「先把平板继续做完」⇒ 接手 B5/B6/B14。

1. **使能件（方法学，已回写 [LESSONS.md](LESSONS.md) L50）**：造一个 **debug 但用 release 密钥签名**的试验包
   （**只在镜像**里把 `android/app/build.gradle.kts` 的 `buildTypes.debug.signingConfig` 指向 release）
   ⇒ 可 `adb install -r` **覆盖官方包且保数据**、同时可 `run-as` 读私有目录。试验包**不入 `releases/`**（143.9 MB，含调试符号）。
2. **B5（FACT）**：`engine_active` marker 时机 —— 引擎启动写入 ISO 时间戳；**用户点「停止引擎」⇒ marker 被删除**；
   再启动 ⇒ 重写新时间戳；**杀引擎 + `am force-stop` + 重开（未点「启动引擎」）⇒ 引擎 pid 自动出现**（`autoResumeIfNeeded()` 生效）。
3. **B6（FACT）**：`run-as kill -9 <引擎 pid>`（模拟系统杀进程）⇒ +2s 进程消失、**+8s 新 pid**（退避 1s/2s/4s）、
   引擎卡 **`已自愈 1 次`**（基线 0 → 1）、marker 保留 ⇒ 「被系统杀 ⇒ 自动恢复」判据成立。
4. **B14（FACT）**：删 `<support>/npm` + 空 `npm.tgz` 试验包 ⇒ **引擎可启动**（pid 7806），且「删目录 + 重启 App」前后
   `settings.json` **sha256 逐字节相同**（`049ab90f…`）⇒ **本次启动没有注入/改动 `npmCommand`**（两项验收达成）。
   原始形态（**漏打 npm.tgz 的新装机**）为免清空用户数据（会话 + 凭证）未复现，已如实登记。
5. **ISSUE-096（发现并修，v1.2.23 / 212）**：入口缺失时旧实现**直接 return** ⇒ 留下**指向不存在文件**的陈旧 `npmCommand`
   ⇒ pi 的 `npm:` 会 spawn 悬空路径，而不是承诺的 `spawn npm ENOENT`。修法：**只清「本 App 写过的那条」**（末项 `npm-cli.js`）。
   真机：`npmCommand` 由路径变 **None**、`npm-cli.js` 仍缺失、**引擎照常启动**（pid 8829）。
6. **ISSUE-097（发现并修，v1.2.24 / 213）**：`extractNpm()` 只在 `extractPi()`（用户点「安装引擎资产」）里被调，
   而 `start()` 只调 `_injectNpmCommand()` ⇒ 已 marker 命中的机子上，被清掉/丢掉的 `<support>/npm` **永远不会回来**
   （引擎照跑、npm 装包能力静默消失、UI 无提示）。修法：`start()` 在 `_injectNpmCommand()` **之前**补一次**幂等** `extractNpm()`
   （入口存在时只做一次 `existsSync`）。真机：设备 npm 目录缺失状态下装 1.2.24 重开 ⇒ `npm 命令（npmCommand）`
   由「默认」恢复为 `…/libnode.so …/npm/bin/npm-cli.js` ⇒ **目录被自动解压回来 + 注入成功**。
7. **闸门**：`dart analyze` 0 / 逻辑测试 **40/40**（+`npm_degrade_test` 12 条）/ 单包前台构建 `√ Built …(69.0MB)` ×2 /
   两版产物**双读 + zip + 镜像一致**、**v1.2.24 另与设备 `pm path` 拉回的 `base.apk` 三处同哈希** / 装机 **1.2.23 → 1.2.24**。
   交付记录 [VERSIONS-v1.2.23.md](pipocket/releases/VERSIONS-v1.2.23.md)、[VERSIONS-v1.2.24.md](pipocket/releases/VERSIONS-v1.2.24.md)。
8. **数据保全（FACT）**：试验包与官方包均 `install -r` 覆盖，`files/pihome/sessions/` 始终 **5 个文件**（用户会话未丢）。
9. **残余**：B14 原始形态（全新安装 + 漏打 npm.tgz）未复现（需清数据）；自愈解压 3.4 MB tgz 对**冷启动耗时**未实测。

'''
ok &= sub('CHANGELOG.md', '### 2026-10-10（六十一期）', entry + '### 2026-10-10（六十一期）', 'CHANGELOG 六十二期')

# TODO：B5/B6/B14 结项 + 基线
ok &= sub('TODO.md', '- **B5 ISSUE-077 marker 读写时机**：做什么=debug 包 + `run-as` 验证 `engine_active` marker；验收=有设备级证据，静态文案不再当拉起判据；阻塞=release 无 `run-as`，文案未修未立项。（INDEX:210）',
          '- **B5**（ISSUE-077 marker 读写时机）：✅ **已设备级取证（2026-10-10，v1.2.23，debug+release 签名试验包 + `run-as`）** —— \n'
          '  启动 ⇒ `files/engine_active` 写入 ISO 时间戳；**用户点「停止引擎」⇒ marker 被删除**；再启动 ⇒ 重写；\n'
          '  **杀引擎 + force-stop + 重开（未点启动）⇒ 引擎 pid 自动出现**（`autoResumeIfNeeded()`）⇒ 静态文案不再需要当拉起判据。证据 §16。（INDEX:210）',
          'TODO B5')
ok &= sub('TODO.md', '- **B6 ISSUE-077 自愈路径**：做什么=补「引擎运行中被系统杀」实测（属 ISSUE-050 域）；验收=给出自动恢复判据；阻塞=未测。（INDEX:210）',
          '- **B6**（ISSUE-077 自愈路径）：✅ **已实测（2026-10-10，v1.2.23）** —— `run-as kill -9 引擎 pid` ⇒ +2s 消失、**+8s 新 pid**（退避 1s/2s/4s）、\n'
          '  引擎卡 **`已自愈 1 次`**（0→1）、marker 保留 ⇒ **自动恢复判据 = 退避窗口内回到运行中 + 自愈计数 +1 + marker 未被删**。证据 §16。（INDEX:210）',
          'TODO B6')
ok &= sub('TODO.md', '- **B14 内置 npm 降级路径未构造验证（A4 残余）**：做什么=打一个**故意不含 `npm.tgz`** 的测试包，验证 `extractNpm`',
          '- **B14**（内置 npm 降级路径）：✅ **已构造并真机装了一次（2026-10-10，v1.2.23）** —— 空 `npm.tgz` 试验包 + 删 `<support>/npm` ⇒\n'
          '  **引擎可启动**（pid 7806）+「删目录 + 重启」前后 `settings.json` **sha256 逐字节相同** ⇒ **未注入/未改动 `npmCommand`**（两项验收）。\n'
          '  连带发现并修掉 **ISSUE-096**（陈旧 `npmCommand`）与 **ISSUE-097**（npm 目录丢失不自愈）。\n'
          '  **残余**：原始形态（**漏打 npm.tgz 的新装机**）未复现（会清空用户数据，需用户同意）；自愈解压对冷启动耗时未实测。\n'
          '  原条目（保留）：- **B14 内置 npm 降级路径未构造验证（A4 残余）**：做什么=打一个**故意不含 `npm.tgz`** 的测试包，验证 `extractNpm`',
          'TODO B14')

ok &= sub('TODO.md', '> 当前交付 = **v1.2.22 / 211**（phase-139），逻辑测试基线 = **39/39 文件**，构建 = **单包**（不再带 `--flavor`）。',
          '> 当前交付 = **v1.2.24 / 213**（phase-140），逻辑测试基线 = **40/40 文件**，构建 = **单包**（不再带 `--flavor`）。',
          'TODO §B 基线')
ok &= sub('TODO.md', '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **39/39**（当前基线）；',
          '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **40/40**（当前基线）；', 'TODO 判据 3')
ok &= sub('TODO.md', '4. 每版必跑：`dart analyze` + 逻辑测试（当前 39/39）',
          '4. 每版必跑：`dart analyze` + 逻辑测试（当前 40/40）', 'TODO 每版必跑')

# MEMORY / PROJECT / RESEARCH
ok &= sub('MEMORY.md',
          '- 当前交付 **v1.2.22 / 211**（phase-139，2026-10-10，**A9 组头连续化 + 过滤空态/一键出口** + **B16 诊断面扩到对话级失败**；',
          '- 当前交付 **v1.2.24 / 213**（phase-140，2026-10-10，**ISSUE-097 npm 目录丢失自愈**（v1.2.24）+ **ISSUE-096 陈旧 npmCommand 清理**（v1.2.23）；'
          '上一版 v1.2.22 / 211 = A9 组头连续化 + 过滤空态 + B16 诊断面扩类型；',
          'MEMORY 当前交付')
ok &= sub('MEMORY.md', '→ 现「**v1.2.22 / 211**」（代码 HEAD `3eba5cd`', '→ 现「**v1.2.24 / 213**」（代码 HEAD `014a9c1`', 'MEMORY 已更正链')
ok &= sub('MEMORY.md', '**当前三处一致 = v1.2.22 / 211，无漂移（2026-10-10 v1.2.22 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          '**当前三处一致 = v1.2.24 / 213，无漂移（2026-10-10 v1.2.24 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          'MEMORY 三处一致')
ok &= sub('MEMORY.md', '- **`message_end` 的失败信息在 `message.*` 里**（2026-10-10 B16，v1.2.22）：',
          '- **内置 npm 的两条不变量**（2026-10-10 ISSUE-096/097，v1.2.23/24）：① `npmCommand` 只在 '
          '`<support>/npm/bin/npm-cli.js` **存在**时注入；入口缺失时**必须清掉自己写过的那条**（否则留下悬空路径，pi 会 spawn 不存在的文件）；'
          '② `extractNpm()` **幂等且必须在引擎启动前跑一次**（它原来只在用户点「安装引擎资产」时跑 ⇒ 目录丢失永不自愈）。\n'
          '- **`engine_active` marker 语义**（2026-10-10 B5/B6 实测，v1.2.23）：引擎启动写入 ISO 时间戳、**用户显式停止时删除**、'
          '被系统杀时保留 ⇒ App 启动见「marker 存在 + 引擎未运行」即 `autoResumeIfNeeded()` 自动拉起；运行中被杀由退避策略自愈（引擎卡显示「已自愈 N 次」）。\n'
          '- **`message_end` 的失败信息在 `message.*` 里**（2026-10-10 B16，v1.2.22）：',
          'MEMORY npm/marker 口径')

ok &= sub('PROJECT.md',
          '- 当前交付 **v1.2.22 / 211**（phase-139，2026-10-10；**A9 组头连续化 + 过滤空态/一键出口** + **B16 诊断面扩到对话级失败**；',
          '- 当前交付 **v1.2.24 / 213**（phase-140，2026-10-10；**ISSUE-097 npm 自愈** + **ISSUE-096 陈旧 npmCommand 清理**；\n'
          '  上一版 v1.2.22 / 211 = A9 组头连续化 + 过滤空态 + B16 诊断面扩类型；',
          'PROJECT 当前交付')
ok &= sub('PROJECT.md', '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.22.md](pipocket/releases/VERSIONS-v1.2.22.md)）',
          '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.24.md](pipocket/releases/VERSIONS-v1.2.24.md)）', 'PROJECT VERSIONS 链接')
ok &= sub('PROJECT.md', '- 代码基线 = HEAD `3eba5cd`（2026-10-10：**A9 余项 + B16 诊断面扩类型** + 升版 v1.2.22/211）；此前 `9f7880c`',
          '- 代码基线 = HEAD `014a9c1`（2026-10-10：**ISSUE-096/097 npm 修复** + 升版 v1.2.23/212、v1.2.24/213）；此前 `3eba5cd`（A9 余项 + B16 + v1.2.22/211）、`9f7880c`',
          'PROJECT 代码基线')
ok &= sub('PROJECT.md', '- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **39/39**）',
          '- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **40/40**）', 'PROJECT 测试基线')
ok &= sub('PROJECT.md', '- 交付装机（2026-10-10 **v1.2.22/211** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.22/211** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          '- 交付装机（2026-10-10 **v1.2.24/213** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.24/213** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          'PROJECT 装机')
ok &= sub('RESEARCH.md', '> 当前交付 **v1.2.22 / 211**', '> 当前交付 **v1.2.24 / 213**', 'RESEARCH 当前交付')

# LESSONS L50
l50 = '''

## L50 设备级取证的使能件：**debug 但用 release 密钥签名**的试验包；以及 npm/marker 两条不变量（2026-10-10，v1.2.23/24）

- **FACT**：
  ① release 包**不能** `run-as`（读不到 App 私有目录），而 **debug 包与 release 包签名不同** ⇒ 直接 `install -r` 会失败、
     强装必须卸载 ⇒ **清空用户数据（会话 + 凭证）**；
  ② 解法：**只在镜像**里把 `android/app/build.gradle.kts` 的 `buildTypes.debug.signingConfig` 指向 **release 签名配置** ⇒
     得到一个「`DEBUGGABLE` 但仍用 release 密钥」的包 ⇒ `adb install -r` **覆盖官方包且保数据**，同时 `run-as` 可用
     ⇒ 一次拿到 B5（marker 时机）/B6（被杀自愈）/B14（npm 降级）三组设备级证据（本轮实测：`sessions/` 始终 5 个文件）；
  ③ 试验包**不入 `releases/`**（本轮 143.9 MB、含调试符号），验证完装回官方 release 包；
  ④ 本轮连带抓到两条 npm 真缺陷：**入口缺失时留下悬空 `npmCommand`**（ISSUE-096）与 **npm 目录丢失不自愈**（ISSUE-097）。
- **Rule**：
  ① 需要读 App 私有目录/文件的验证，**一律走「debug + release 签名」试验包**这条既保数据又可取证的路子（不要为了 debug 而卸装）；
  ② 试验包的镜像改动（签名/资产）**只在镜像**、验证后**必须还原并重出官方包**，并核对三处哈希；
  ③ 「降级路径」的验收要问两件事：**功能是否还可预期**（本例：不留悬空路径）+ **能力丢失是否可自愈**（本例：目录缺失要重建）；
     只验「引擎还能起」会把这两条都漏掉。
'''
p = ROOT + r'\LESSONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + l50)
print('HIT   LESSONS.md     L50')
N[0] += 1

print('\n共 %d 处命中' % N[0])
if not ok:
    print('!! 有 MISS')
