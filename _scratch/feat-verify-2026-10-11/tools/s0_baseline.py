# -*- coding: utf-8 -*-
"""00 基线：设备/包版本/前台/截图尺寸/配置路径可见性。只读。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tb  # noqa: E402


def main():
    tb.log('=== BASELINE %s ===' % tb.SERIAL)
    tb.log('PACKAGES: ' + tb.sh('pm', 'list', 'packages', '|', 'grep', 'pipocket').replace('\n', ' '))
    tb.log('VERSION: ' + tb.sh('dumpsys', 'package', tb.PKG, '|', 'grep', 'versionName').strip())
    tb.log('FOCUS_RAW: ' + tb.focused())
    ok, f = tb.safety_gate()
    tb.log('SAFETY_GATE(target=%s): %s' % (tb.PKG, 'PASS' if ok else 'REJECT -> ' + f))
    tb.log('SHOT_SIZE: %s' % (tb.shot_size(),))
    tb.log('WM_SIZE: %s' % tb.sh('wm', 'size').strip())
    # 配置路径可见性（只读）
    for p in ('/sdcard/Android/data/%s/files/' % tb.PKG,
              '/sdcard/Android/data/%s/files/diagnostics/' % tb.PKG,
              '/sdcard/Download/'):
        tb.log('LS %s => %s' % (p, tb.sh('ls', '-t', p).replace('\n', ' | ')))
    tb.log('RUN-AS: ' + tb.sh('run-as', tb.PKG, 'ls', '-R', 'files').replace('\n', ' ')[:1500])


if __name__ == '__main__':
    main()
