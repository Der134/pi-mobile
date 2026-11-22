# -*- coding: utf-8 -*-
"""QI1：在设备上可靠生成 400 个文件的夹具（单参数传 adb shell，避免 adb 拆参 + 避免 PowerShell 插值）。"""
import subprocess

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'
DIR = '/sdcard/Download/saf-progress-test'
N = 400


def sh1(cmd):
    return subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=900).stdout.decode('utf-8', 'replace').strip()


sh1('rm -rf ' + DIR)
sh1('mkdir -p ' + DIR)
# 整条命令作为**单个参数**传给 adb shell（adb 会交给设备 sh 解析）
loop = ('i=1; while [ $i -le %d ]; do printf "line-%%s\\n" "$i" > %s/h$i.txt; '
        'i=$((i+1)); done; echo loop_done' % (N, DIR))
print('loop out:', repr(sh1(loop)))
print('count  :', sh1('ls %s | wc -l' % DIR))
print('head   :', sh1('ls %s | head -3' % DIR).replace('\n', ' '))
print('tail   :', sh1('ls %s | tail -3' % DIR).replace('\n', ' '))
print('content:', sh1('cat %s/h7.txt' % DIR).strip(), '|', sh1('cat %s/h400.txt' % DIR).strip())
