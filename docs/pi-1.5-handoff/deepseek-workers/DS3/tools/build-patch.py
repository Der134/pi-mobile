import json, os, shutil, subprocess
from pathlib import Path
DELIV = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3")
WORK = Path(r"C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-ds3-20261105-150917")
rel = "app/test/runtime/ds3_frame_latency_test.dart"
src = WORK / "src" / rel
text = src.read_text(encoding="utf-8")
if not text.endswith("\n"):
    src.write_text(text + "\n", encoding="utf-8", newline="\n")
text = src.read_text(encoding="utf-8")
after = DELIV / "after" / rel
after.parent.mkdir(parents=True, exist_ok=True)
after.write_text(text, encoding="utf-8", newline="\n")
# build a proper new-file patch (no external git needed)
lines = text.splitlines(keepends=True)
header = ["diff --git a/%s b/%s\n" % (rel, rel), "new file mode 100644\n", "--- /dev/null\n", "+++ b/%s\n" % rel]
body = "@@ -0,0 +1,%d @@\n" % len(lines) + "".join("+" + line if line.endswith("\n") else "+" + line + "\n" for line in lines)
patch_text = "".join(header) + body
(patches := DELIV / "patches").mkdir(exist_ok=True)
patch_path = patches / "tests-ds3-frame-latency.patch"
patch_path.write_text(patch_text, encoding="utf-8", newline="\n")
check = WORK / "patch-check"
if check.exists():
    shutil.rmtree(check)
(check / "app/test/runtime").mkdir(parents=True)
env = {k: v for k, v in os.environ.items()}
r = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--check", str(patch_path)], cwd=str(check), capture_output=True, text=True, env=env)
r2 = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(patch_path)], cwd=str(check), capture_output=True, text=True, env=env)
applied = (check / rel)
out = {"patch": str(patch_path), "checkExit": r.returncode, "checkStderr": r.stderr[:300],
       "applyExit": r2.returncode, "applyStderr": r2.stderr[:300],
       "appliedFileExists": applied.exists(),
       "appliedBytesEqualSource": applied.exists() and applied.read_bytes() == src.read_bytes(),
       "patchBytes": patch_path.stat().st_size,
       "sourceEndsWithNewline": text.endswith("\n")}
(DELIV / "checks" / "PATCH-CHECK.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
