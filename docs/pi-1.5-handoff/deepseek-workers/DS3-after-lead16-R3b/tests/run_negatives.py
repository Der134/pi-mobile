"""Run the sealed 37-negative no-device suite against one tree via the real CLI."""
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TREE = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "work")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / "checks" / "negatives-37.json")
OUT.parent.mkdir(parents=True, exist_ok=True)
if OUT.exists():
    OUT.unlink()
env = dict(os.environ)
env["PYTHONPATH"] = str(TREE / "tools")
cmd = [sys.executable, "-X", "utf8", "-B", "-m", "ds3r1.cli", "negatives", "--out", str(OUT)]
print(json.dumps({"argv": cmd, "cwd": str(TREE / "tools")}))
proc = subprocess.run(cmd, cwd=str(TREE / "tools"), env=env, capture_output=True, text=True,
                      encoding="utf8", errors="replace", timeout=900)
print("exit", proc.returncode)
print(proc.stdout[-4000:])
print(proc.stderr[-6000:], file=sys.stderr)
report = {"argv": cmd, "cwd": str(TREE / "tools"), "exit": proc.returncode,
          "stdout": proc.stdout[-8000:], "stderr": proc.stderr[-8000:],
          "outPath": str(OUT)}
Path(ROOT / "checks" / "negatives-run.json").write_text(
    json.dumps(report, indent=1), encoding="utf8")
sys.exit(0 if proc.returncode == 0 else 1)
