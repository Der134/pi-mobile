from pathlib import Path
import datetime
import json
import os
import subprocess
import time

out = Path(__file__).resolve().parent
meta = json.loads((out / 'TEMP.json').read_text())
work = Path(meta['root'])
mirror = work / 'build-debug/app'
assert Path('C:/Program Files/Java/jdk-22/bin/java.exe').is_file()
local = work / 'isolated-localappdata'; local.mkdir(exist_ok=True)
temp = work / 'build-temp'; temp.mkdir(exist_ok=True)
env = {k: v for k, v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN', 'SECRET', 'API_KEY', 'CREDENTIAL'])}
env.update(JAVA_HOME='C:/Program Files/Java/jdk-22', ANDROID_HOME='D:/Android/sdk', ANDROID_SDK_ROOT='D:/Android/sdk', GRADLE_USER_HOME='F:/Gradle', LOCALAPPDATA=str(local), PUB_CACHE='C:/Users/12648/AppData/Local/Pub/Cache', TEMP=str(temp), TMP=str(temp), TMPDIR=str(temp), DART_SUPPRESS_ANALYTICS='true')
argv = ['F:/flutter-sdk/bin/flutter.bat', 'build', 'apk', '--debug', '--target-platform', 'android-arm64', '--no-pub']
started = datetime.datetime.now().astimezone().isoformat()
clock = time.monotonic()
with (out / 'DEBUG-BUILD-isolated.stdout').open('wb') as stdout, (out / 'DEBUG-BUILD-isolated.stderr').open('wb') as stderr:
    result = subprocess.run(argv, cwd=mirror, env=env, stdout=stdout, stderr=stderr, timeout=1800)
stdout_text = (out / 'DEBUG-BUILD-isolated.stdout').read_text(encoding='utf8', errors='replace')
report = {'argv': argv, 'cwd': str(mirror), 'startedAt': started, 'finishedAt': datetime.datetime.now().astimezone().isoformat(), 'durationSeconds': time.monotonic() - clock, 'exit': result.returncode, 'builtMessageFound': 'Built build' in stdout_text, 'environmentFix': 'Scoped LOCALAPPDATA avoids the stale AndroidStudio .home pointer; explicit existing JDK22/PUB_CACHE/SDK. No user config or Flutter SDK files changed.'}
(out / 'DEBUG-BUILD-isolated.json').write_text(json.dumps(report, indent=2), encoding='utf8')
print(json.dumps(report))
raise SystemExit(result.returncode if result.returncode else (0 if report['builtMessageFound'] else 1))
