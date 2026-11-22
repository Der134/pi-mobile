"""等手机空闲：前台连续 N 次为 PiPocket / 桌面 / 熄屏 才认为可以接管。

用法：python wait_idle.py [最大等待秒数]
退出码 0 = 空闲（可接管）；1 = 超时仍被占用。
"""
import sys
import time

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import ph  # noqa: E402

IDLE_HINTS = ('com.pipocket.pipoc', 'com.android.launcher', 'com.coloros.launcher',
              'com.android.systemui', 'com.oplus.launcher')
NEED = 2


def screen_on():
    return 'mWakefulness=Awake' in ph.sh('dumpsys', 'power', timeout=60)


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 900
    t0 = time.time()
    good = 0
    while time.time() - t0 < limit:
        f = ph.focused()
        idle = (not f) or any(h in f for h in IDLE_HINTS) or (not screen_on())
        good = good + 1 if idle else 0
        ph.log(f'[wait] t={int(time.time()-t0)}s focus={f[:60]!r} idle_streak={good}')
        if good >= NEED:
            ph.log('[wait] IDLE — 可接管')
            return 0
        time.sleep(15)
    ph.log('[wait] TIMEOUT — 仍被占用')
    return 1


if __name__ == '__main__':
    sys.exit(main())
