
from pathlib import Path
import hashlib, io, json, os, shutil, subprocess, sys, tarfile
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
sha = lambda b: hashlib.sha256(b).hexdigest()
pengine = ROOT / "pristine/pi-apk"
assert pengine.is_dir()
assert sha((pengine / "dist/bundle/cli.js").read_bytes()) == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774"
env2 = dict(os.environ, PROBE_ENGINE=str(pengine))
r = subprocess.run([sys.executable, str(ROOT / "scripts/probe_red.py")], cwd=ROOT, env=env2,
                   capture_output=True, text=True, encoding="utf-8", timeout=180)
print("red-rerun exit=", r.returncode)
print(r.stdout.strip()[:1500])
print(r.stderr.strip()[:2000])
assert r.returncode == 0, (r.returncode, r.stdout[-2000:], r.stderr[-2000:])
(DELIVERY / "checks/RED-TEST-RERUN-run.json").write_text(json.dumps({
    "argv": [sys.executable, "scripts/probe_red.py"], "cwd": str(ROOT),
    "env": {"PROBE_ENGINE": str(pengine)}, "exit": r.returncode,
    "stdout": r.stdout[-2000:], "stderr": r.stderr[-2000:],
    "pristineCliSha256": sha((pengine / "dist/bundle/cli.js").read_bytes()),
    "note": "Delivered test harness scripts/probe_red.py rerun against a pristine asset16 engine extraction; reproduces original case 3 red.",
}, indent=2), encoding="utf-8")
print("DONE")
