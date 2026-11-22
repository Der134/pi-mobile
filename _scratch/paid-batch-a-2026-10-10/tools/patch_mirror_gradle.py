import io

p = r'F:\workspace\pipocket-rel-build\app\android\app\build.gradle.kts'
s = io.open(p, encoding='utf-8').read()
old = '''    buildTypes {
        release {
            signingConfig = signingConfigs.getByName("release")
        }
    }'''
new = '''    buildTypes {
        release {
            signingConfig = signingConfigs.getByName("release")
        }
        // 试验包（不入库、不入 releases）：debug 但用 release 密钥签名
        // ⇒ 可 `adb install -r` 覆盖官方包（保数据）+ `run-as` 读私有目录（B5/B6/B14 取证）。
        debug {
            signingConfig = signingConfigs.getByName("release")
        }
    }'''
if old not in s:
    print('ANCHOR NOT FOUND')
else:
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
    print('patched build.gradle.kts')
