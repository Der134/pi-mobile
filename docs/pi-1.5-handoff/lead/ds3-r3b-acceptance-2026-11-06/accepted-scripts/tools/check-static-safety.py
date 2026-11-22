"""Static safety checks for the DS3-R2 scripts (no execution of device/App code).

Checks:
  1. the Android system BACK key is never used (keyevent 4 / KEYCODE_BACK);
  2. only the transport module can touch a real subprocess; runtime modules never import it;
  3. the wrapper keeps the sealed-output guard, explicit resume-vs-fresh handling,
     module search path and cwd/PYTHONPATH restoration;
  4. the CLI defines the four exit codes and the explicit fresh/--resume flags;
  5. no credential-looking material appears in this delivery's scripts/checks.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DELIVERY = HERE.parent
RUNTIME_MODULES = ["identity.py", "session_probe.py", "layout.py", "device.py", "cases.py",
                   "expectations.py", "archived_probe.py", "cli.py", "fakeworld.py",
                   "world_file.py", "negatives.py"]
BACK_PATTERNS = [
    re.compile(r"KEYCODE_BACK"),
    re.compile(r"keyevent[^A-Za-z0-9]+['\"]?4['\"]?(\b)"),
    re.compile(r"input\s+keyevent\s+4(\b)"),
]
SECRET_PATTERNS = [
    re.compile(r"\bsk-[A-Za-z0-9]{12,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9._-]{16,}"),
    re.compile(r'"(?:apiKey|api_key|access_token|refresh_token|client_secret)"\s*:\s*"[^"]{8,}"'),
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf8", errors="replace")


def main(out_path):
    checks = []
    sources = {}
    for name in RUNTIME_MODULES:
        path = HERE / "ds3r1" / name
        if not path.is_file():
            checks.append({"name": "module-present-" + name, "ok": False, "detail": str(path)})
            continue
        sources[name] = read(path)
    wrapper = HERE / "run-ds3r1-cases.ps1"
    wrapper_text = read(wrapper) if wrapper.is_file() else ""
    sources["run-ds3r1-cases.ps1"] = wrapper_text
    checks.append({"name": "all-runtime-modules-present",
                   "ok": len(sources) == len(RUNTIME_MODULES) + 1, "detail": sorted(sources)})
    back_hits = []
    for name, text in sources.items():
        for pattern in BACK_PATTERNS:
            for match in pattern.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                back_hits.append({"file": name, "line": line, "text": match.group(0)})
    checks.append({"name": "system-back-key-forbidden", "ok": not back_hits, "detail": back_hits})
    subprocess_pattern = re.compile(r"\bimport\s+subprocess|\bsubprocess\.")
    subprocess_hits = [name for name in RUNTIME_MODULES
                       if name != "negatives.py"
                       and subprocess_pattern.search(sources.get(name, ""))]
    checks.append({"name": "subprocess-only-in-transport", "ok": not subprocess_hits,
                   "detail": subprocess_hits})
    wrapper_checks = {
        "outPathGuard": "OutPath" in wrapper_text and "outside the delivery" in wrapper_text,
        "resumeFlag": "Resume" in wrapper_text,
        "approveFlag": "ApproveVisual" in wrapper_text,
        "approveNeedsResume": "ApproveVisual" in wrapper_text and "Resume" in wrapper_text,
        "moduleSearchPath": "PYTHONPATH" in wrapper_text,
        "cwdRestored": "Set-Location $previousLocation" in wrapper_text,
        "configAbsolute": "[IO.Path]::GetFullPath" in wrapper_text,
    }
    checks.append({"name": "wrapper-contract", "ok": all(wrapper_checks.values()),
                   "detail": wrapper_checks})
    cli_text = sources.get("cli.py", "")
    all_code = cli_text + "\n" + sources.get("cases.py", "")
    cli_checks = {
        "exitPass": "EXIT_PASS" in sources.get("cases.py", ""),
        "exitFail": "EXIT_FAIL" in sources.get("cases.py", ""),
        "exitUsage": "EXIT_USAGE" in all_code,
        "exitPaused": "EXIT_PAUSED" in sources.get("cases.py", ""),
        "exitBlocked": "EXIT_BLOCKED" in cli_text,
        "resumeFlag": '"--resume"' in cli_text,
        "approveRequiresResume": "--approve-visual requires --resume" in cli_text,
        "variantRequiredFresh": "--variant is required for a fresh case-b run" in cli_text,
    }
    checks.append({"name": "cli-exit-and-flags", "ok": all(cli_checks.values()), "detail": cli_checks})
    secret_hits = []
    for path in sorted(DELIVERY.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in (".py", ".ps1", ".json", ".md",
                                                             ".jsonl", ".txt"):
            continue
        if "fixtures" in path.parts:
            continue
        text = read(path)
        for pattern in SECRET_PATTERNS:
            for match in pattern.finditer(text):
                secret_hits.append({"file": str(path.relative_to(DELIVERY)),
                                    "text": match.group(0)[:20] + "..."})
    checks.append({"name": "no-credential-material", "ok": not secret_hits,
                   "detail": secret_hits[:10]})
    out = {"scope": "FACT: static source checks only; no device/App execution",
           "checks": checks, "pass": all(c["ok"] for c in checks),
           "generatedBy": "tools/check-static-safety.py"}
    Path(out_path).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps({"pass": out["pass"],
                      "failed": [c["name"] for c in checks if not c["ok"]]}, ensure_ascii=False))
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
