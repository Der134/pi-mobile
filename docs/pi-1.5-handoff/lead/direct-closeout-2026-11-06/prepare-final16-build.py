from pathlib import Path
import json

out = Path(__file__).resolve().parent
source = (out / 'prepare-debug-build.py').read_text()
source = source.replace("work / 'build-debug/app'", "work / 'build-debug-v2/app'")
source = source.replace("PI-REPACK.json", "PI-V2-REPACK.json").replace("NPM-REPACK.json", "NPM-V2-REPACK.json")
source = source.replace("DEBUG-BUILD-INPUTS.json", "FINAL16/BUILD-INPUTS.json").replace("SOURCE-BEFORE-BUILD.json", "FINAL16/SOURCE-BEFORE-BUILD.json")
(out / 'prepare-debug-build-v2.py').write_text(source, encoding='utf8')
source = (out / 'build-debug-isolated.py').read_text()
source = source.replace("work / 'build-debug/app'", "work / 'build-debug-v2/app'")
source = source.replace("DEBUG-BUILD-isolated.", "FINAL16/BUILD.")
(out / 'build-debug-v2.py').write_text(source, encoding='utf8')
source = (out / 'mcp-lock-probe.py').read_text()
runtime = json.loads((out / 'FINAL16/TEMP.json').read_text())['root']
source = source.replace("engine = work / 'engine/pi-apk'", "engine = Path(" + repr(runtime) + ") / 'engine/pi-apk'")
source = source.replace("(repo / 'app/lib/settings_file_lock.dart')", "(out.parents[3] / 'docs/pi-1.5-handoff/deepseek-workers/DS1-R2/files/app/lib/settings_file_lock.dart')")
source = source.replace("'MCP-LOCK-' + phase", "'MCP-LOCK-exact-' + phase")
(out / 'mcp-lock-probe-exact.py').write_text(source, encoding='utf8')
print('prepared isolated build and exact-helper comparison entries')
