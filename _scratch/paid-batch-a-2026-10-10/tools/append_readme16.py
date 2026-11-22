import io

p = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\README.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## 16. 第十批（同日）：B5/B6/B14 设备级取证 + 两个 npm 真缺陷（v1.2.23 / 212、v1.2.24 / 213）

### 16.1 使能件：**debug 但用 release 密钥签名**的试验包

release 包不能 `run-as`；debug 包签名不同 ⇒ 直接 `install -r` 会失败、强装要卸载 ⇒ 清数据。
解法（**只在镜像**改一行）：`android/app/build.gradle.kts` 的 `buildTypes.debug.signingConfig = signingConfigs.getByName("release")` ⇒
产出「`DEBUGGABLE` + release 密钥」的包 ⇒ **`install -r` 覆盖官方包且保数据** + **`run-as` 可用**。
实测：`adb install -r` 成功、`flags=[DEBUGGABLE …]`、`files/pihome/sessions/` 始终 **5 个文件**（用户会话未丢）。
试验包 `pipocket-v1.2.22-DEBUG-test.apk` / `pipocket-v1.2.23-DEBUG-test.apk` 放在 `_scratch/…`，**不入 `releases/`**；验证后装回官方包。

### 16.2 B5：`engine_active` marker 时机 + 冷启动自动拉起（FACT）

| 步 | 结果 |
|---|---|
| 引擎运行中 | `files/engine_active` 存在，内容 = `2026-10-10T14:52:38.848338`（ISO 时间戳） |
| 用户点「停止引擎」 | marker **被删除**（`ls` → No such file）；引擎卡变 `引擎已停止` |
| 再点「启动引擎」 | marker **重写**且时间戳更新（`14:53:02.600684`） |
| **冷启动自动拉起** | 杀引擎（pid 6186）→ `am force-stop` → 重开（**未点「启动引擎」**）⇒ 引擎 **pid 7102 自动出现**、marker 仍在、引擎卡 `引擎运行中` |

### 16.3 B6：运行中被系统杀 → 自愈（FACT）

`run-as kill -9 5680` ⇒ +2s 引擎进程消失（pid None）⇒ **+8s 新 pid 6186**（退避 1s/2s/4s）⇒
引擎卡 **`已自愈 1 次`**（基线 0 → 1）、marker 保留。
⇒ **自动恢复判据 = 退避窗口内回到运行中 + 自愈计数 +1 + marker 未被删**。

### 16.4 B14：内置 npm 降级路径（FACT）+ 连带两个真缺陷

**构造**：空 `npm.tgz` 试验包 + `run-as rm -rf files/npm`（等价于「入口缺失」）。

| 验收项 | 结果 |
|---|---|
| 引擎可启动 | ✅ pid 7806 |
| 无 `npmCommand` 注入 | ✅「删目录 + 重启 App」前后 `settings.json` **sha256 逐字节相同**（`049ab90f…`） |

**ISSUE-096（v1.2.23 修）**：入口缺失时旧实现**直接 return** ⇒ 留下**指向不存在文件**的陈旧 `npmCommand`
（`pi` 会 spawn 悬空路径，而非承诺的 `spawn npm ENOENT`）。修法：只清「本 App 写过的那条」。真机：`npmCommand` → **None**、引擎照常启动（pid 8829）。

**ISSUE-097（v1.2.24 修）**：`extractNpm()` 只在 `extractPi()`（用户点「安装引擎资产」）里跑 ⇒ 已装机后 `<support>/npm` 丢失**永不自愈**
（官方包重启后 `设置 → Shell` 的 `npm 命令（npmCommand）` 仍是 **`默认`**）。修法：`start()` 在注入前补一次**幂等** `extractNpm()`。
真机：**在 npm 目录缺失的状态下**装 1.2.24 重开 ⇒ `npm 命令（npmCommand）` = `…/lib/arm64/libnode.so /data/user/0/com.pipocket.pip…/npm/bin/npm-cli.js`
⇒ **目录被自动解压回来 + 注入成功**（`shell_rows3.txt`）。

### 16.5 收尾状态（FACT）

官方包 **v1.2.24 / 213**（`AF5A6C4F…DC2A`）已装机并与 `releases/`、构建镜像**三处同哈希**；引擎运行中；用户会话 5 条；`accel=1`；
镜像的试验补丁（debug 签名 / 空 npm.tgz）已还原为仓库内容（重出官方包前核对过 npm.tgz = 3,389,735 B、`debug {` 补丁 0 处）。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)
print('README §16 appended')
