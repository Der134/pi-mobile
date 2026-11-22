"""Cross-process CLI/wrapper entry checks (real subprocesses, fake transport only).

The case-a/case-b commands are executed as real 'python -B -m ds3r1.cli'
processes against the file-backed scripted world (TEST ONLY).  This verifies the
public entry, path resolution, fresh-vs-resume split, exit codes and sealed-output
guards, unlike a test that only calls a single Python function.

Four exit paths are exercised: PASS (0), FAILED (1), PAUSED (3), BLOCKED (4),
plus usage errors (2).  No device, model or paid call happens anywhere here.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DELIVERY = HERE.parent
SEALED_DELIVERY = (DELIVERY / "SHA256.json").is_file()
PYTHON = sys.executable


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def base_config(root, **over):
    root = Path(root)
    cfg = {
        "deviceSerial": "3B1647011PA00000",
        "package": "com.pipocket.pipoc.debug",
        "apkSha256": "5c0ed1e0016e00aacc9ddb8127b8daa3f810b4ac95cf47902a32f85874f6ac59",
        "fakeProvider": "probe-c1-r2",
        "fakeModel": "c1-r2",
        "evidenceRoot": str(root / "evidence"),
        "gateStateRoot": str(root / "gate"),
        "screenshotSizes": [[1440, 3168], [3168, 1440]],
        "androidCliPath": "C:/fake/AndroidCLI/android.exe",
        "adbPath": "D:/fake/adb.exe",
        "sdk": "D:/fake/sdk",
        "pollSeconds": 0.001,
        "sendEffectSeconds": 8,
        "largeTimeoutSeconds": 8,
        "modeTimeoutSeconds": 8,
        "partialTimeoutSeconds": 8,
        "abortSettleSeconds": 8,
        "engineStopSeconds": 8,
        "engineStartSeconds": 8,
        "offscreenMaxScrolls": 3,
        "promptLarge": "C1R2 large",
        "promptSuccess": "C1R2 success",
        "promptError": "C1R2 error",
        "promptAbort": "C1R2 abort",
        "fixtureRequestLog": str(root / "fixture" / "requests.jsonl"),
    }
    cfg.update(over)
    for key in ("evidenceRoot", "gateStateRoot"):
        Path(cfg[key]).mkdir(parents=True, exist_ok=True)
    Path(cfg["fixtureRequestLog"]).parent.mkdir(parents=True, exist_ok=True)
    Path(cfg["fixtureRequestLog"]).write_text("", encoding="utf8")
    return cfg


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf8")


def write_world(path, opts=None):
    from ds3r1.world_file import write_spec
    return write_spec(str(path), opts=opts or {})


def read_world(path):
    if not Path(path).is_file():
        return {}
    return json.loads(Path(path).read_text(encoding="utf8"))


def run_cli(args, cwd, env_extra=None, timeout=180):
    env = dict(os.environ)
    env["PYTHONPATH"] = str(HERE)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if env_extra:
        env.update(env_extra)
    started = now()
    proc = subprocess.run([PYTHON, "-B", "-m", "ds3r1.cli"] + list(args), cwd=str(cwd),
                          env=env, capture_output=True, text=True, encoding="utf8",
                          errors="replace", timeout=timeout)
    parsed = None
    text = (proc.stdout or "").strip()
    if text:
        try:
            parsed = json.loads(text.splitlines()[-1])
        except Exception:  # noqa: BLE001 - non-JSON output is recorded as such
            parsed = None
    return {"argv": [PYTHON, "-B", "-m", "ds3r1.cli"] + list(args), "cwd": str(cwd),
            "startedAt": started, "exit": proc.returncode, "stdout": proc.stdout,
            "stderr": proc.stderr, "json": parsed}


def powershell_exe():
    for name in ("powershell", "pwsh"):
        found = shutil.which(name)
        if found:
            return found
    return None


def parse_wrapper(wrapper):
    ps = powershell_exe()
    if not ps:
        return {"available": False, "error": "no powershell executable"}
    script = (
        "$errors=$null; $tokens=$null; "
        "$ast=[System.Management.Automation.Language.Parser]::ParseFile('%s',[ref]$tokens,[ref]$errors); "
        "Write-Output (ConvertTo-Json @{ errorCount=$errors.Count; "
        "errors=@($errors | ForEach-Object { $_.Message }) } -Compress)"
    ) % str(wrapper).replace("'", "''")
    proc = subprocess.run([ps, "-NoProfile", "-Command", script], capture_output=True, text=True,
                          encoding="utf8", errors="replace", timeout=120)
    parsed = None
    for line in (proc.stdout or "").splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                parsed = json.loads(line)
            except Exception:  # noqa: BLE001
                parsed = None
    return {"available": True, "powershell": ps, "exit": proc.returncode,
            "stderr": proc.stderr, "ast": parsed}


def main(out_path):
    work = Path(tempfile.mkdtemp(prefix="ds3r2-cli-"))
    results = {}
    # ---------- 1) PAUSED then PASS across two real processes, relative config ----------
    root1 = work / "run-ok"
    cfg1 = base_config(root1)
    cfg1_path = work / "cfg-ok.json"
    write_json(cfg1_path, cfg1)
    world1 = work / "world-ok.json"
    write_world(world1)
    rel_cfg = DELIVERY / "_cli-test-relative-config.json"
    rel_config_text = "_cli-test-relative-config.json"
    if SEALED_DELIVERY:
        # A sealed delivery must not be written; prove the resolution root with a
        # missing relative config: the CLI must resolve it against the delivery root
        # and report that absolute path, from two different working directories.
        rel_cfg = None
        rel_config_text = "_r2_missing_relative_config.json"
        miss_work = run_cli(["case-a", "--config", rel_config_text, "--tag", "U",
                             "--fake-world", str(world1)], cwd=work)
        miss_delivery = run_cli(["case-a", "--config", rel_config_text, "--tag", "U",
                                 "--fake-world", str(world1)], cwd=DELIVERY)
        expected_prefix = str(DELIVERY / rel_config_text)
        missing_resolution = {
            "case": "missing-relative-config-resolution",
            "cwdWorkExit": miss_work["exit"],
            "cwdDeliveryExit": miss_delivery["exit"],
            "workError": (miss_work.get("json") or {}).get("error"),
            "deliveryError": (miss_delivery.get("json") or {}).get("error"),
            "resolvedToDeliveryRoot": (rel_config_text in (miss_work.get("json") or {}).get("error", "")
                                       and str(DELIVERY) in (miss_work.get("json") or {}).get("error", "")),
            "pass": (miss_work["exit"] == 2 and miss_delivery["exit"] == 2
                     and str(DELIVERY) in (miss_work.get("json") or {}).get("error", "")
                     and str(DELIVERY) in (miss_delivery.get("json") or {}).get("error", "")),
            "expectedPrefix": expected_prefix,
        }
    else:
        write_json(rel_cfg, cfg1)
        missing_resolution = None
    config_arg = str(cfg1_path) if SEALED_DELIVERY else rel_config_text
    first = run_cli(["case-a", "--config", config_arg, "--tag", "CLI-OK",
                     "--fake-world", str(world1)], cwd=work)
    sha = ((first.get("json") or {}).get("pendingVisual") or {}).get("sha256")
    results["paused"] = {"name": "case-a-first-process", "exit": first["exit"],
                         "status": (first.get("json") or {}).get("status"),
                         "exitCode": (first.get("json") or {}).get("exitCode"),
                         "pendingSha": sha, "cwd": "work-root",
                         "expected": {"exit": 3, "status": "PAUSED_FOR_VISUAL_REVIEW"}}
    results["paused"]["pass"] = bool(first["exit"] == 3 and sha
                                     and (first.get("json") or {}).get("status")
                                     == "PAUSED_FOR_VISUAL_REVIEW")
    second = run_cli(["case-a", "--config", config_arg,
                      "--tag", "CLI-OK", "--resume", "--approve-visual", sha,
                      "--fake-world", str(world1)], cwd=DELIVERY)
    state_after = read_world(world1).get("state") or {}
    send_taps = 0
    for x, y in state_after.get("tap_calls") or []:
        if 1150 < int(x) < 1400 and 2400 < int(y) < 2700:
            send_taps += 1
    result_json = None
    result_path = Path(cfg1["evidenceRoot"]) / "RESULT.json"
    if result_path.is_file():
        result_json = json.loads(result_path.read_text(encoding="utf8"))
    results["pass"] = {"name": "case-a-resume-process", "exit": second["exit"],
                       "status": (second.get("json") or {}).get("status"),
                       "exitCode": (second.get("json") or {}).get("exitCode"),
                       "evidenceClass": (second.get("json") or {}).get("evidenceClass"),
                       "worldSends": len(state_after.get("sends") or []),
                       "sendTaps": send_taps,
                       "resultEvidenceClass": (result_json or {}).get("evidenceClass"),
                       "cwd": "delivery-root",
                       "expected": {"exit": 0, "status": "PASS", "sendTaps": 1}}
    results["pass"]["pass"] = bool(second["exit"] == 0
                                   and (second.get("json") or {}).get("status") == "PASS"
                                   and len(state_after.get("sends") or []) == 1
                                   and send_taps == 1
                                   and (result_json or {}).get("evidenceClass") == "SIMULATED")
    if SEALED_DELIVERY:
        results["relativeConfigParity"] = {
            "pass": bool(missing_resolution and missing_resolution["pass"]
                         and first["exit"] == 3 and second["exit"] == 0),
            "mode": "sealed: missing-relative-config resolution proof (no delivery writes)",
            "detail": missing_resolution}
    else:
        results["relativeConfigParity"] = {
            "pass": first["exit"] == 3 and second["exit"] == 0,
            "mode": "unsealed: write relative config at delivery root and run from two cwds",
            "detail": {"cwd1": str(work), "cwd2": str(DELIVERY),
                       "config": "_cli-test-relative-config.json"}}
    # ---------- 2) FAILED then BLOCKED on the same state root ----------
    root2 = work / "run-fail"
    cfg2 = base_config(root2)
    cfg2_path = work / "cfg-fail.json"
    write_json(cfg2_path, cfg2)
    world2 = work / "world-fail.json"
    write_world(world2, {"missing_final": True})
    failed_first = run_cli(["case-a", "--config", str(cfg2_path), "--tag", "CLI-FAIL",
                            "--fake-world", str(world2)], cwd=work)
    failed = failed_first
    if failed_first["exit"] == 3:
        failed_sha = ((failed_first.get("json") or {}).get("pendingVisual") or {}).get("sha256")
        failed = run_cli(["case-a", "--config", str(cfg2_path), "--tag", "CLI-FAIL",
                          "--resume", "--approve-visual", failed_sha,
                          "--fake-world", str(world2)], cwd=work)
    before = read_world(world2).get("state") or {}
    blocked = run_cli(["case-a", "--config", str(cfg2_path), "--tag", "CLI-NEW-TAG",
                       "--fake-world", str(world2)], cwd=work)
    after = read_world(world2).get("state") or {}
    results["failed"] = {"name": "case-a-failed", "exit": failed["exit"],
                         "status": (failed.get("json") or {}).get("status"),
                         "expected": {"exit": 1, "status": "FAILED"}}
    results["failed"]["pass"] = bool(failed["exit"] == 1
                                     and (failed.get("json") or {}).get("status") == "FAILED")
    results["blocked"] = {"name": "case-a-cross-identity", "exit": blocked["exit"],
                          "status": (blocked.get("json") or {}).get("status"),
                          "tapsBefore": len(before.get("tap_calls") or []),
                          "tapsAfter": len(after.get("tap_calls") or []),
                          "reasons": (blocked.get("json") or {}).get("reasons"),
                          "expected": {"exit": 4, "status": "BLOCKED", "noNewTaps": True}}
    results["blocked"]["pass"] = bool(blocked["exit"] == 4
                                      and (blocked.get("json") or {}).get("status") == "BLOCKED"
                                      and len(before.get("tap_calls") or []) == len(after.get("tap_calls") or []))
    # ---------- 3) resume with no saved state -> BLOCKED ----------
    root3 = work / "run-none"
    cfg3 = base_config(root3)
    cfg3_path = work / "cfg-none.json"
    write_json(cfg3_path, cfg3)
    world3 = work / "world-none.json"
    write_world(world3)
    resume_none = run_cli(["case-a", "--config", str(cfg3_path), "--tag", "CLI-NONE",
                           "--resume", "--fake-world", str(world3)], cwd=work)
    results["resumeNoState"] = {"name": "resume-empty-state", "exit": resume_none["exit"],
                                "status": (resume_none.get("json") or {}).get("status"),
                                "expected": {"exit": 4, "status": "BLOCKED"}}
    results["resumeNoState"]["pass"] = bool(resume_none["exit"] == 4
                                            and (resume_none.get("json") or {}).get("status") == "BLOCKED")
    # ---------- 4) usage errors ----------
    usage = {}
    usage["approveWithoutResume"] = run_cli(
        ["case-a", "--config", str(cfg1_path), "--tag", "U",
         "--approve-visual", "0" * 64, "--fake-world", str(world3)], cwd=work)["exit"]
    usage["caseAVariant"] = run_cli(
        ["case-a", "--config", str(cfg3_path), "--tag", "U", "--variant", "bottom",
         "--fake-world", str(world3)], cwd=work)["exit"]
    usage["caseBFreshNoVariant"] = run_cli(
        ["case-b", "--config", str(cfg3_path), "--tag", "U", "--fake-world", str(world3)],
        cwd=work)["exit"]
    usage["negativesNoOut"] = run_cli(["negatives"], cwd=work)["exit"]
    usage["unknownCommand"] = run_cli(["frobnicate"], cwd=work)["exit"]
    usage["noArgs"] = run_cli([], cwd=work)["exit"]
    results["usage"] = {"actual": usage, "expected": 2,
                        "pass": all(v == 2 for v in usage.values())}
    # ---------- 5) sealed-output guards ----------
    existing = work / "existing.json"
    write_json(existing, {})
    guard = {}
    guard["existingPath"] = run_cli(["negatives", "--out", str(existing)], cwd=work)["exit"]
    inside = DELIVERY / "_cli-out-inside.json"
    guard["insideDelivery"] = run_cli(["negatives", "--out", str(inside)], cwd=work)["exit"]
    out_new = work / "NEGATIVES.json"
    neg = run_cli(["negatives", "--out", str(out_new)], cwd=work)
    guard["validNew"] = neg["exit"]
    guard["validNewCreated"] = out_new.is_file()
    arch_out = work / "ARCHIVED.json"
    arch = run_cli(["archived-probe", "--out", str(arch_out)], cwd=work)
    guard["archivedValid"] = arch["exit"]
    guard["archivedCreated"] = arch_out.is_file()
    results["outGuards"] = {"actual": guard,
                            "expected": {"existingPath": 2, "insideDelivery": 2,
                                         "validNew": 0, "archivedValid": 0},
                            "pass": bool(guard["existingPath"] == 2
                                         and guard["insideDelivery"] == 2
                                         and guard["validNew"] == 0 and guard["validNewCreated"]
                                         and guard["archivedValid"] == 0 and guard["archivedCreated"])}
    results["negativesRerun"] = {"pass": neg["exit"] == 0, "summary": neg.get("json") or {}}
    results["archivedRerun"] = {"pass": arch["exit"] == 0, "summary": arch.get("json") or {}}
    # ---------- 6) wrapper: AST, contract text, actual execution attempt ----------
    wrapper = HERE / "run-ds3r1-cases.ps1"
    wrapper_text = wrapper.read_text(encoding="utf8") if wrapper.is_file() else ""
    contract = {
        "exists": wrapper.is_file(),
        "outPath": "OutPath" in wrapper_text,
        "resume": "Resume" in wrapper_text,
        "approveVisual": "ApproveVisual" in wrapper_text,
        "moduleSearchPath": "PYTHONPATH" in wrapper_text,
        "cwdRestored": "Set-Location $previousLocation" in wrapper_text,
        "configAbsolute": "[IO.Path]::GetFullPath" in wrapper_text,
    }
    ast = parse_wrapper(wrapper) if wrapper.is_file() else {"available": False}
    wrapper_run = None
    ps = powershell_exe()
    if ps and wrapper.is_file():
        out_wrapper = work / "WRAPPER-NEGATIVES.json"
        env = dict(os.environ)
        env["PYTHONPATH"] = str(HERE)
        env["PATH"] = str(Path(PYTHON).parent) + os.pathsep + env.get("PATH", "")
        proc = subprocess.run([ps, "-NoProfile", "-File", str(wrapper),
                               "-Action", "negatives", "-OutPath", str(out_wrapper)],
                              cwd=str(work), env=env, capture_output=True, text=True,
                              encoding="utf8", errors="replace", timeout=300)
        wrapper_run = {"exit": proc.returncode, "stdout": (proc.stdout or "")[-2000:],
                       "stderr": (proc.stderr or "")[-2000:],
                       "created": out_wrapper.is_file(),
                       "scope": "actual PowerShell wrapper execution; no execution-policy bypass"}
    results["wrapper"] = {
        "ast": ast, "contract": contract,
        "moduleParity": {"exit": neg["exit"],
                         "sameAction": "python -B -m ds3r1.cli negatives"},
        "wrapperRun": wrapper_run,
        "pass": bool(all(contract.values())
                     and ((ast.get("ast") or {}).get("errorCount") == 0)
                     and neg["exit"] == 0)}
    # ---------- 7) exit-code matrix ----------
    matrix = {
        "PASS": {"expected": 0, "observed": second["exit"]},
        "FAILED": {"expected": 1, "observed": failed["exit"]},
        "PAUSED_FOR_VISUAL_REVIEW": {"expected": 3, "observed": first["exit"]},
        "BLOCKED": {"expected": 4, "observed": blocked["exit"]},
        "USAGE": {"expected": 2, "observed": usage.get("negativesNoOut")},
    }
    results["exitCodeMatrix"] = {"matrix": matrix,
                                 "pass": all(v["expected"] == v["observed"]
                                             for v in matrix.values())}
    if rel_cfg is not None:
        try:
            rel_cfg.unlink()
        except OSError:
            pass
    required = ["paused", "pass", "relativeConfigParity", "failed", "blocked",
                "resumeNoState", "usage", "outGuards", "negativesRerun",
                "archivedRerun", "wrapper", "exitCodeMatrix"]
    out = {"scope": "Cross-process public CLI entry checks with file-backed scripted transport; "
                    "zero device/model/paid calls; fake runs are marked SIMULATED",
           "sealedDelivery": SEALED_DELIVERY,
           "workRoot": str(work), "python": PYTHON, "deliveryRoot": str(DELIVERY),
           "results": results,
           "pass": all(results[k]["pass"] for k in required)}
    write_json(out_path, out)
    print(json.dumps({"pass": out["pass"],
                      "failed": [k for k in required if not results[k]["pass"]]},
                     ensure_ascii=False))
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))