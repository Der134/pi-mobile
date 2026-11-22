import io

ROOT = r'F:\workspace\pi-mobile\pipocket\releases'
N = [0]


def sub(fname, old, new, tag):
    p = ROOT + '\\' + fname
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-24s %s' % (fname, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
    print('HIT   %-24s %s' % (fname, tag))
    N[0] += 1
    return True


sub('VERSIONS-v1.2.16.md',
    '| **HTTP 空闲超时**（`httpIdleTimeoutMs`） | **未跑** | ⚠️ 批次 B 残余 |',
    '| **HTTP 空闲超时**（`httpIdleTimeoutMs`） | ✅ **已补跑（同日，零计费，见 [README §14](../../_scratch/paid-batch-a-2026-10-10/README.md)）**：`httpProxy` 指向黑洞 `127.0.0.1:9` + 超时 30 秒 ⇒ 错误卡 `⚠ 网络连接失败或超时` + `检查网络、代理（httpProxy）与空闲超时（httpIdleTimeoutMs）。` + `查看网络设置 →`；会话 `$0.00` | ✅（**更正原记载**） |',
    'v1.2.16 超时项更正')

sub('VERSIONS-v1.2.16.md',
    '2. **HTTP 空闲超时**真实样本未跑（批次 B 第三项）。',
    '2. ~~**HTTP 空闲超时**真实样本未跑（批次 B 第三项）。~~ ⇒ **已补跑（同日，零计费）**：`httpProxy` 黑洞 `127.0.0.1:9` + 30 秒超时 ⇒ 错误卡归因正确；详见 [README §14](../../_scratch/paid-batch-a-2026-10-10/README.md)。',
    'v1.2.16 §4 未验证更正')

sub('VERSIONS-v1.2.17.md',
    '1. **`httpIdleTimeoutMs` 真实超时样本仍未跑**：本轮两次尝试都因**设置项定位**失败而中止（第二次还误触桌面图标打开了第三方 App，已 force-stop 并恢复）；',
    '1. ~~**`httpIdleTimeoutMs` 真实超时样本仍未跑**：本轮两次尝试都因**设置项定位**失败而中止（第二次还误触桌面图标打开了第三方 App，已 force-stop 并恢复）；~~ ⇒ **已补跑（同日，零计费，见 [README §14](../../_scratch/paid-batch-a-2026-10-10/README.md)）**：改用**黑洞代理**手法（`httpProxy=http://127.0.0.1:9` + 超时 30 秒）一次成功；',
    'v1.2.17 超时项更正')

print('\n共 %d 处' % N[0])
