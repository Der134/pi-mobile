# -*- coding: utf-8 -*-
"""QH1（进度弹窗取证·干净版）：
 0) force-stop DocumentsUI（清残留视图）+ appops deny；1) 设备上生成 400 文件夹具并**校验数量**；
 2) 从 App 走导入：入口→开始导入→SAF（EXTRA_INITIAL_URI 起点=primary 根）→Download→夹具→使用此文件夹→允许；
 3) 允许后轮询前台回 App，0.35s 连拍抓「正在导入…／已拷贝 N 个文件」；
 4) 校验导入文件数 = 400；5) 复开选择器看「最近」是否含夹具名；6) 收尾（不删证据目录，留给复核）。"""
import io
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qh1.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
NAME = 'saf-progress-test'
N = 400


def raw(*a):
    return subprocess.run([ADB, '-s', SER, 'shell', *a], capture_output=True, timeout=600).stdout.decode('utf-8', 'replace')


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def tap_exact(text, tag):
    for nd, b in dn(tag):
        if nd is not None and b.strip() == text and nd.get('clickable') == 'true':
            pi.tap(nd['cx'], nd['cy'], 1.6)
            return list(nd['box'])
    return None


def dump_texts(tag):
    return [b[:46] for nd, b in dn(tag) if nd is not None and b.strip()]


def find_scroll(text, tag, tries=6, exact=True):
    for i in range(tries):
        if exact:
            hit = tap_exact(text, tag + str(i))
        else:
            hit = None
            for nd, b in dn(tag + str(i)):
                if nd is not None and text in b and nd.get('clickable') == 'true':
                    pi.tap(nd['cx'], nd['cy'], 1.6)
                    hit = list(nd['box'])
                    break
        if hit is not None:
            return hit
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.9)
    return None


L = []
L.append('=== QH1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))

# 0) 清残留 + 未授权态
raw('am', 'force-stop', 'com.google.android.documentsui')
time.sleep(1.5)
raw('appops', 'set', '--uid', PKG, 'MANAGE_EXTERNAL_STORAGE', 'deny')
L.append('0) 选择器已清；appops=%s' % raw('appops', 'get', PKG, 'MANAGE_EXTERNAL_STORAGE').strip().split('\r\n')[0])

# 1) 设备上生成夹具（POSIX while，避免主机 push 计数问题）
# 夹具由 `qi1_make_fixture.py` 预先生成（400 个）：这里只**校验**，不再生成
# （教训：`adb shell sh -c '...'` 会被 adb 拆成多参 ⇒ 设备端 `while` 报 syntax error，夹具从来没生成对，
#  旧脚本读到的 "38" 是历史残留 ⇒ 生成必须**整条命令作为单个参数**传 adb shell）
cnt = raw('ls /sdcard/Download/%s | wc -l' % NAME).strip()
L.append('1) 夹具文件数 = %s（期望 %d）' % (cnt, N))
if cnt != str(N):
    L.append('   ⚠️ 夹具数量不符 ⇒ 退出（不继续）')
    io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
    print('\n'.join(L).encode('unicode_escape').decode('ascii'))
    sys.exit(1)

pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
tap_exact('聊天', 'qh1_chat')
time.sleep(1.2)
for nd, b in dn('qh1_ws'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.2)
L.append('2) 导入入口 = %r' % (tap_exact('免授权：导入系统目录', 'qh1_banner'),))
time.sleep(1.4)
L.append('   开始导入 = %r' % (tap_exact('开始导入', 'qh1_dlg'),))
time.sleep(5.0)
L.append('   SAF = %s' % pi.focused())
L.append('   选择器首屏 = %s' % (dump_texts('qh1_saf')[:10],))
L.append('3) Download = %r' % (find_scroll('Download', 'qh1_dl'),))
time.sleep(1.6)
L.append('   夹具目录 = %r' % (find_scroll(NAME, 'qh1_fx'),))
time.sleep(1.6)
L.append('   使用此文件夹 = %r' % (tap_exact('使用此文件夹', 'qh1_use'),))
time.sleep(2.0)
L.append('   允许 = %r' % (tap_exact('允许', 'qh1_allow'),))

t0 = time.time()
back = False
while time.time() - t0 < 30:
    if 'pipocket' in pi.focused():
        back = True
        break
    time.sleep(0.3)
L.append('4) 回到 App = %s（%.1fs）' % (back, time.time() - t0))
got = []
for i in range(10):
    img = pi.shot('qh1_prog_%d' % i)
    rows = dump_texts('qh1_p%d' % i)
    hit = [r for r in rows if '已拷贝' in r or '正在导入' in r or '大目录' in r]
    if hit:
        got.append((i, hit[:2]))
        L.append('   连拍#%d 进度行=%s' % (i, hit[:2]))
    time.sleep(0.35)
if not got:
    L.append('   ⚠️ 未捕获进度行')
time.sleep(8.0)
copied = raw('sh', '-c', 'ls /sdcard/Android/data/%s/files/imported/%s 2>/dev/null | wc -l' % (PKG, NAME)).strip()
L.append('5) 导入后前台 = %s；导入文件数 = %s（期望 %d）' % (pi.focused(), copied, N))

time.sleep(1.0)
for nd, b in dn('qh1_after'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.4)
allnodes = dump_texts('qh1_picker')
L.append('6) 选择器含夹具名 = %s' % any(NAME in x for x in allnodes))
L.append('   前 12 = %s' % (allnodes[:12],))
tap_exact('取消', 'qh1_cancel')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2400])
