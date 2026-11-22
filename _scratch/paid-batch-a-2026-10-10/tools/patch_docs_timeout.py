import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def app(path, text):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + text)
    print('HIT   %-40s append' % path)
    N[0] += 1


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-40s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-40s %s' % (path, tag))
    N[0] += 1
    return True


app('_scratch/paid-batch-a-2026-10-10/README.md', '''

---

## 14. 第八批（同日，**补记**）：`httpIdleTimeoutMs` 真实超时样本（批次 B 尾项；**零计费**）

> 说明：本项实际完成于**目标第 1 轮**（比 §11–§13 更早），当时只在对话里报了结论、**证据未落盘**；此处补齐。

**方法（确定性、零计费）**：设置 → 网络把 **`HTTP 代理（httpProxy）` 指向黑洞端口 `http://127.0.0.1:9`**
（请求根本出不了设备 ⇒ **provider 收不到、不计费**），并把 **`HTTP 空闲超时` 调到最小可选值**（选项实测 = `5 分钟（默认）/ 30 秒 / 1 小时 / 2 小时 / 自定义…`，取 **30 秒**）
→ 重启引擎 → 发一条提示词 → 25 秒后读数。

**真机结果（FACT，v1.2.17）**：错误卡 = **`⚠ 网络连接失败或超时`** +
**`检查网络、代理（httpProxy）与空闲超时（httpIdleTimeoutMs）。`** + **`查看网络设置 →`**；
会话卡 `$0.00`（**未计费**，黑洞代理）；`shots/pe1_04_timeout_result.png`、dump `pe1_*.xml`。

**还原（FACT）**：`httpProxy` 回读为 `默认`（已清空）、空闲超时回 `5 分钟（默认）`、引擎重启；自动旋转与前台应用复核 ✓。

**结论**：批次 B 的四项（402 余额不足 / 真中止 / 引擎被停 / **空闲超时**）**全部拿到真机样本**；
其中超时样本**零计费**完成，可作为后续回归的固定手法（黑洞代理 + 最小超时）。
''')

app('CHANGELOG.md', '''### 2026-10-10（六十期）— **补记：`httpIdleTimeoutMs` 真实超时样本（零计费）**（无代码改动）

**背景**：目标 ② 要求补跑真实超时样本；本项**在批次 B 尾项时就已完成**，但当时只在对话里报结论、**证据未落盘**（`_scratch/.../README.md` 当时只写到 §10）。
本轮补齐文档并更正 [VERSIONS-v1.2.18.md](pipocket/releases/VERSIONS-v1.2.18.md) 里「未跑」的旧记载。

1. **方法（FACT，零计费且确定）**：设置 → 网络把 **`httpProxy` 指向黑洞端口 `http://127.0.0.1:9`**（请求出不了设备 ⇒ provider 收不到 ⇒ **不计费**），
   把 **`HTTP 空闲超时`** 调到最小可选值（选项实测 `5 分钟（默认）/ 30 秒 / 1 小时 / 2 小时 / 自定义…` ⇒ 取 **30 秒**）→ 重启引擎 → 发送提示词。
2. **结果（FACT，v1.2.17）**：错误卡 **`⚠ 网络连接失败或超时`** + **`检查网络、代理（httpProxy）与空闲超时（httpIdleTimeoutMs）。`** + **`查看网络设置 →`**；
   会话 `$0.00`（未计费）。
3. **还原**：`httpProxy` 回读 `默认`、超时回 `5 分钟（默认）`、引擎重启 ✓。
4. **批次 B 完整性**：四项（**402 余额不足 / 真中止 / 引擎被停 / 空闲超时**）**全部有真机样本** ⇒ 目标 ② 达成。
5. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §14（`shots/pe1_04_timeout_result.png` + `pe1_*.xml`）。**无代码改动 ⇒ 无版本变更**（交付物仍 v1.2.20 / 209）。

''')

sub('pipocket/releases/VERSIONS-v1.2.18.md',
    '| **HTTP 空闲超时**（`httpIdleTimeoutMs`） | **未跑** | ⚠️ 批次 B 残余 |',
    '| **HTTP 空闲超时**（`httpIdleTimeoutMs`） | ✅ **已补跑（同日，零计费）**：`httpProxy` 指向黑洞 `127.0.0.1:9` + 超时 30 秒 ⇒ 错误卡 `⚠ 网络连接失败或超时` + `检查网络、代理（httpProxy）与空闲超时（httpIdleTimeoutMs）。` + `查看网络设置 →`；会话 `$0.00` | ✅（证据见 `_scratch/paid-batch-a-2026-10-10/README.md` §14） |',
    'VERSIONS-v1.2.18 超时项更正')

print('\n共 %d 处' % N[0])
