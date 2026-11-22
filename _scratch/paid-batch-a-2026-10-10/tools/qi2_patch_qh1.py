import io

P = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\qh1_progress_capture.py'
s = io.open(P, encoding='utf-8').read()

old = """raw('rm', '-rf', '/sdcard/Download/%s' % NAME)
raw('mkdir', '-p', '/sdcard/Download/%s' % NAME)
raw('sh', '-c',
    'i=1; while [ $i -le %d ]; do echo "line-$i" > /sdcard/Download/%s/h$i.txt; i=$((i+1)); done' % (N, NAME))
cnt = raw('sh', '-c', 'ls /sdcard/Download/%s | wc -l' % NAME).strip()"""
new = """# 夹具由 `qi1_make_fixture.py` 预先生成（400 个）：这里只**校验**，不再生成
# （教训：`adb shell sh -c '...'` 会被 adb 拆成多参 ⇒ 设备端 `while` 报 syntax error，夹具从来没生成对，
#  旧脚本读到的 "38" 是历史残留 ⇒ 生成必须**整条命令作为单个参数**传 adb shell）
cnt = raw('ls /sdcard/Download/%s | wc -l' % NAME).strip()"""
assert old in s, 'anchor fixture block'
s = s.replace(old, new, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('qh1：夹具改为只校验')
