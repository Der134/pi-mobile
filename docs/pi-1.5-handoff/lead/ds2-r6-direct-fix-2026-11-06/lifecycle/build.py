import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

out = Path(__file__).parent
root = Path((out / 'ROOT.txt').read_text(encoding='utf-8'))
app = root / 'app'
android = app / 'android'
shared = Path('F:/workspace/pi-mobile/pipocket/app/android')
def sha(data): return hashlib.sha256(data).hexdigest()
wrapper = (shared / 'gradlew.bat').read_bytes()
needle = b'org.gradle.wrapper.GradleWrapperMain %CMD_LINE_ARGS%'
assert wrapper.count(needle) == 1
offline = wrapper.replace(needle, b'org.gradle.wrapper.GradleWrapperMain --offline %CMD_LINE_ARGS%')
(android / 'gradlew.bat').write_bytes(offline)
jar = (shared / 'gradle/wrapper/gradle-wrapper.jar').read_bytes()
(android / 'gradle/wrapper/gradle-wrapper.jar').write_bytes(jar)
env = os.environ.copy()
local_appdata = root / 'build-localappdata'
local_appdata.mkdir(exist_ok=True)
env.update({'JAVA_HOME': 'C:/Program Files/Java/jdk-22', 'ANDROID_HOME': 'D:/Android/sdk', 'ANDROID_SDK_ROOT': 'D:/Android/sdk', 'GRADLE_USER_HOME': 'F:/Gradle', 'LOCALAPPDATA': str(local_appdata), 'PUB_CACHE': 'C:/Users/12648/AppData/Local/Pub/Cache'})
cmd = ['F:/flutter-sdk/bin/flutter.bat', '--suppress-analytics', 'build', 'apk', '--debug', '--target-platform', 'android-arm64', '--no-pub']
proc = subprocess.run(cmd, cwd=app, env=env, capture_output=True)
(out / 'build.stdout.log').write_bytes(proc.stdout)
(out / 'build.stderr.log').write_bytes(proc.stderr)
report = {'argv': cmd, 'cwd': str(app), 'exit': proc.returncode, 'built_message': b'Built build' in proc.stdout or b'Built build' in proc.stderr, 'offline_wrapper_original_sha256': sha(wrapper), 'offline_wrapper_sha256': sha(offline), 'wrapper_jar_sha256': sha(jar), 'sdk': env['ANDROID_HOME'], 'gradle_user_home': env['GRADLE_USER_HOME'], 'java_home': env['JAVA_HOME']}
(out / 'BUILD.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report, indent=2))
sys.exit(0 if proc.returncode == 0 and report['built_message'] else 1)
