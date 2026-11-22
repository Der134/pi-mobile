#!/usr/bin/env python3
"""Copy the leader's archived CLI/MCP interleave probes into this worker's delivery dir and
re-point them at (a) this worker's own TEMP and (b) the helper program from the FINAL source
bytes. Records source and adapted hashes; nothing in the sealed handoff is modified.
"""
import hashlib, json, shutil, sys
from pathlib import Path

OUT = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16")
BASE = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06")
TEMP_ROOT = Path(sys.argv[1])
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

copies = {}
for src in [BASE / "BUNDLE-V2/run-cli-probes.py", BASE / "BUNDLE-V2/cli-hook.mjs",
            BASE / "BUNDLE-V2/actual-app-settings-helper.cjs",
            BASE / "mcp-lock-probe-exact.py"]:
    dst = OUT / "interleave" / src.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    copies[src.name] = {"source": str(src), "sourceSha256": sha(src), "copy": str(dst),
                        "copySha256": sha(dst), "match": sha(src) == sha(dst)}

# run-cli-probes.py needs its sibling files; already copied next to it.
# mcp-lock-probe-exact.py: replace the hardcoded leader TEMP engine path and TEMP.json use.
mcp = OUT / "interleave/mcp-lock-probe-exact.py"
text = mcp.read_text(encoding="utf-8")
old = "engine = Path('C:\\\\Users\\\\12648\\\\AppData\\\\Local\\\\Temp\\\\pipocket-final16-runtime-20261106-s7oxxhnw') / 'engine/pi-apk'"
assert old in text, "leader engine line not found"
text = text.replace(old, "engine = Path(sys.argv[2])")
old2 = "out = Path(__file__).resolve().parent\nmeta = json.loads((out / 'TEMP.json').read_text())\nwork, repo = Path(meta['root']), Path(meta['repo'])"
assert old2 in text, "leader work root not found"
text = text.replace(old2, "out = Path(__file__).resolve().parent\nwork = Path(sys.argv[2])")
old3 = "program = (out.parents[3] / 'docs/pi-1.5-handoff/deepseek-workers/DS1-R2/files/app/lib/settings_file_lock.dart').read_text(encoding='utf8').split('const String settingsLockProgram = r\"\"\"', 1)[1].split('\"\"\";', 1)[0]"
assert old3 in text, "helper program source line not found"
text = text.replace(old3, "program = (Path(sys.argv[3]) / 'app/lib/settings_file_lock.dart').read_text(encoding='utf8').split('const String settingsLockProgram = r\"\"\"', 1)[1].split('\"\"\";', 1)[0]")
mcp.write_text(text, encoding="utf-8")
copies["mcp-lock-probe-exact.py"]["adaptedSha256"] = sha(mcp)

summary = {
  "copies": copies,
  "engine": str(TEMP_ROOT / "fixtures/pristine/pi-apk"),
  "engineCli": str(TEMP_ROOT / "fixtures/pristine/pi-apk/dist/bundle/cli.js"),
  "cliSha256": sha(TEMP_ROOT / "fixtures/pristine/pi-apk/dist/bundle/cli.js"),
  "mcpModuleSha256": sha(TEMP_ROOT / "fixtures/pristine/pi-apk/dist/extensions/mcp/config.js"),
  "finalLibRoot": str(TEMP_ROOT / "repo"),
  "finalHelperProgramSha256": sha(TEMP_ROOT / "repo/app/lib/settings_file_lock.dart"),
  "scope": "final candidate bytes; this worker's own TEMP; frozen asset16 pi-apk as the real pi "
           "CLI/module tree; no user files, no network, no device",
}
(OUT / "interleave/STAGE.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in summary.items() if k != "copies"}, ensure_ascii=False, indent=2))
print("copies ok:", all(c["match"] for c in copies.values()))
