#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P5e: run the complete logic suite on the rebuilt 602-file source the same
way C4-R2 did (python -> powershell -File, stdout/stderr to plain files, no
PowerShell pipeline stage). Records exact exit code and duration."""
import hashlib, json, os, subprocess, sys, time

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
REPO = os.path.join(T, "repo")
OUT = os.path.join(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4\checks")
os.makedirs(OUT, exist_ok=True)
env = dict(os.environ, CI="true", DART_SUPPRESS_ANALYTICS="true", FLUTTER_SUPPRESS_ANALYTICS="true",
           PUB_CACHE=r"C:\Users\12648\AppData\Local\Pub\Cache",
           TEMP=os.path.join(T, "tmp"), TMP=os.path.join(T, "tmp"), TMPDIR=os.path.join(T, "tmp"))
argv = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
        os.path.join(REPO, "tools", "run-logic-tests.ps1")]
started = time.time()
with open(os.path.join(OUT, "P5e-logic.stdout.txt"), "wb") as so, open(os.path.join(OUT, "P5e-logic.stderr.txt"), "wb") as se:
    p = subprocess.run(argv, cwd=REPO, env=env, stdout=so, stderr=se, timeout=3600)
secs = round(time.time() - started, 1)
text = open(os.path.join(OUT, "P5e-logic.stdout.txt"), encoding="utf-8", errors="replace").read()
import re
pass_lines = len(re.findall(r"^PASS ", text, re.M))
fail_lines = len(re.findall(r"^FAIL ", text, re.M))
failed_files = re.findall(r"^== (.+_test\.dart) 失败 ==$", text, re.M)
banners = re.findall(r"^== (.+_test\.dart) ==$", text, re.M)
summary = [ln for ln in text.splitlines() if "逻辑测试：" in ln]
res = {"classification": "FACT",
       "argv": argv, "cwd": REPO, "exit": p.returncode, "seconds": secs,
       "dartFileBanners": len(banners), "passLines": pass_lines, "failLines": fail_lines,
       "failedFiles": failed_files, "summaryLines": summary,
       "stdout": os.path.join(OUT, "P5e-logic.stdout.txt"),
       "stdoutSha256": hashlib.sha256(open(os.path.join(OUT, "P5e-logic.stdout.txt"), "rb").read()).hexdigest(),
       "stderrTail": open(os.path.join(OUT, "P5e-logic.stderr.txt"), encoding="utf-8", errors="replace").read()[-2000:]}
res["allPassed"] = p.returncode == 0 and bool(summary) and "全部通过" in summary[-1] and len(banners) == 63
json.dump(res, open(os.path.join(OUT, "P5e-logic.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("exit", "seconds", "dartFileBanners", "failedFiles", "summaryLines", "allPassed")}, ensure_ascii=False))
sys.exit(0 if res["allPassed"] else 1)
