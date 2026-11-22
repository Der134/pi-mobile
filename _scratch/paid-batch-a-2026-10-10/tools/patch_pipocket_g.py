import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def app(path, text):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + text)
    print('HIT   %-34s append' % path)
    N[0] += 1


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-34s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-34s %s' % (path, tag))
    N[0] += 1
    return True


app('pipocket/docs/progress.md', '''

---

## phase-140（2026-10-10）— B14 降级取证 + B5/B6 设备级取证（debug+release 签名试验包）→ ISSUE-096（v1.2.23/212）、ISSUE-097（v1.2.24/213）

- **用户指令**：「先把平板继续做完」⇒ 接手 B5/B6/B14 与相关缺陷。
- **使能件（方法学）**：造 **debug 但用 release 密钥签名**的试验包（仅镜像里把 `buildTypes.debug.signingConfig` 指向 release）
  ⇒ 可 `install -r` **保数据**覆盖官方包 + 可 `run-as` 读私有目录。试验包**不入 `releases/`**。
- **B5（FACT）**：`engine_active` marker 时机 —— 启动写入 ISO 时间戳；**用户点「停止引擎」⇒ marker 被删除**；
  再启动 ⇒ 重写新时间戳；**杀引擎 + force-stop + 重开（未点启动）⇒ 引擎 pid 自动出现**（`autoResumeIfNeeded()` 生效）。
- **B6（FACT）**：`run-as kill -9 <引擎 pid>` ⇒ +2s 进程消失、**+8s 新 pid**（退避 1s/2s/4s）、引擎卡 **`已自愈 1 次`**（0→1）、marker 保留。
- **B14（FACT）**：删 `<support>/npm` + 空 `npm.tgz` 试验包 ⇒ **引擎可启动**（pid 7806）+ `settings.json` 前后 **sha256 逐字节相同**
  ⇒ 本次启动**未注入/未改动 `npmCommand`**（两项验收达成）。B14 原始形态（漏打 npm.tgz 的**新装机**）为免清用户数据未复现，已如实登记。
- **ISSUE-096（发现并修，v1.2.23/212）**：入口缺失时旧实现**直接 return** ⇒ 留下**指向不存在文件**的陈旧 `npmCommand`
  （pi 会 spawn 悬空路径，而非承诺的 `spawn npm ENOENT`）。修法：只清「本 App 写过的那条」。
  真机：`npmCommand` 由路径变 **None**、`npm-cli.js` 仍缺失、引擎照常启动（pid 8829）。
- **ISSUE-097（发现并修，v1.2.24/213）**：`extractNpm()` 只在 `extractPi()`（用户点「安装引擎资产」）里跑
  ⇒ 已装机后 `<support>/npm` 丢失**永不自愈**（引擎照跑、npm 静默失效、UI 无提示）。修法：`start()` 在 `_injectNpmCommand` **前**
  补一次幂等 `extractNpm()`。真机：`npm 命令（npmCommand）` 从「默认」恢复为 `…/npm/bin/npm-cli.js` 路径。
- 闸门：analyze 0 / 逻辑测试 **40/40**（+`npm_degrade_test` 12 条）/ 单包构建 69.0MB / 两版产物双读 + zip + 镜像 +
  v1.2.24 **设备拉回同哈希** / 装机 1.2.23 → 1.2.24。证据 `_scratch/paid-batch-a-2026-10-10/README.md` §16。
''')

app('pipocket/docs/acceptance.md', '''

## 46. B5 / B6 / B14 设备级取证 + ISSUE-096/097（phase-140，2026-10-10，v1.2.23 / 212 → v1.2.24 / 213）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | B5 marker 写入时机 | 引擎启动 ⇒ `files/engine_active` 存在且为 ISO 时间戳 | ✅ `2026-10-10T14:52:38.848338` |
| 2 | B5 用户停止清标记 | 点「停止引擎」⇒ marker 不存在 | ✅ |
| 3 | B5 冷启动自动拉起 | 杀引擎 + force-stop + 重开（未点启动）⇒ 引擎自动回来 | ✅ 新 pid 7102 |
| 4 | B6 被系统杀自愈 | `kill -9` ⇒ 退避后自动重启且计数 +1、marker 保留 | ✅ +8s 新 pid、`已自愈 1 次` |
| 5 | B14 引擎可启动 | 无 npm 入口时引擎仍能起 | ✅ pid 7806 |
| 6 | B14 无 npmCommand 注入 | 删 npm + 重启前后 settings.json **逐字节相同** | ✅ sha `049ab90f…` 两份一致 |
| 7 | ISSUE-096 | 陈旧 `npmCommand` 在入口缺失时被清 | ✅ 路径 → None |
| 8 | ISSUE-097 | npm 目录缺失 ⇒ 启动自愈重建 + 重新注入 | ✅ 路径恢复 |
| 9 | 数据保全 | 试验包/官方包 `install -r` 后用户会话仍在 | ✅ `sessions/` 5 个文件 |
| 10 | 闸门 | analyze 0 + 测试全绿 + 单包构建 + 三处哈希 + 装机 | ✅ 40/40；`AF5A6C4F…DC2A` |
| — | **未验证** | B14 原始形态（漏打 npm.tgz 的**新装机**，需清数据）；自愈解压对冷启动耗时的影响 | ⚠️ |
''')

p = ROOT + r'\pipocket\issues\INDEX.md'
s = io.open(p, encoding='utf-8').read()
rows = ('| ISSUE-096 | npm 入口缺失时留下**指向不存在文件的陈旧 `npmCommand`**（B14 取证时发现） '
        '| ✅ **已修复 + 真机验证（v1.2.23 / 212）**。现象：删 `<support>/npm` 后 `npm-cli.js` 不存在但 `settings.json` 的 `npmCommand` 仍指向它，'
        '且「删目录 + 重启」前后 sha256 逐字节相同（没清理）。根因：`_injectNpmCommand()` 入口缺失时**直接 return**。'
        '修法：只清「本 App 写过的那条」（末项 `npm-cli.js`），用户自定义不动。真机：路径 → None、引擎照常启动（pid 8829）。'
        '测试 `npm_degrade_test` 12 条。证据 §16 |\n'
        '| ISSUE-097 | **`<support>/npm` 丢失后不会自愈**（引擎照跑、npm 能力静默消失、UI 无提示） '
        '| ✅ **已修复 + 真机验证（v1.2.24 / 213）**。根因：`extractNpm()` 只在 `extractPi()`（用户点「安装引擎资产」）里跑，'
        '`start()` 只调 `_injectNpmCommand()`。修法：`start()` 在注入前补一次**幂等** `extractNpm()`（健康时仅一次 `existsSync`）。'
        '真机：设备上 npm 目录缺失状态下装 1.2.24 并重开 ⇒ `npm 命令（npmCommand）` 由「默认」恢复为 `…/npm/bin/npm-cli.js` 路径。'
        '残余：自愈解压对冷启动耗时未实测。证据 §16 |\n')
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + rows)
print('HIT   pipocket/issues/INDEX.md      ISSUE-096/097')
N[0] += 1
print('\n共 %d 处' % N[0])
