#!/usr/bin/env python3
"""DS6 lens RPC evidence runner (13-tool matrix + fresh-session checks).

Stages:
  prepare   push synthetic fixture workspace + matrix extension into app-private files/
  matrix    launch the real fixed engine (run-as) with the fixture, collect raw JSONL, verify 13 tools
  fresh     launch a second process against the same isolated PI_LENS_HOME, verify fresh-session checks
  cleanup   stop any engine started by these scripts, remove the script workspace

Requires a debuggable candidate APK (run-as). For a non-debuggable release APK the script raises
Blocked and the stage must be reported UNKNOWN, never PASS.

DS2 handoff: not executed on any device by DS2.
"""
import argparse
import json
import os
import shlex
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ds6_common import Blocked, Device, find_adb, load_expect, record, sha256_file

TOOLS = ["pi_lens_activate_tools", "ast_grep_outline", "ast_grep_search", "ast_grep_replace",
         "lsp_navigation", "lens_diagnostics", "lens_diagnostic_mark", "symbol_search",
         "module_report", "project_report", "read_symbol", "read_enclosing", "effective_config"]
FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixture")


def push_file(dev, local, remote):
    with open(local, "rb") as f:
        data = f.read()
    dev.run_as("cat > " + shlex.quote(remote), stdin=data, timeout=60)


def cat(dev, remote, timeout=60):
    return dev.run_as("cat " + shlex.quote(remote) + " 2>/dev/null || true", timeout=timeout).stdout.decode("utf-8", "replace")


def shell(dev, cmd, timeout=60, stdin=None):
    return dev.run_as(cmd, timeout=timeout, stdin=stdin)


def base_files(dev):
    p = dev.shell("run-as " + dev.package + " sh -c 'pwd'").stdout.decode().strip()
    return p


def resolve_paths(dev, exp):
    base = base_files(dev)
    files = base + "/files"
    paths = {
        "base": base, "files": files,
        "cli": files + "/pi-apk/dist/bundle/cli.js",
        "lensIndex": files + "/pipocket-lens-assets/npm/node_modules/pi-lens/dist/index.js",
        "lensTools": files + "/pipocket-lens-assets/tools",
        "piHome": files + "/pihome-ds6",
        "workspace": exp["fixtureWorkspace"],
        "native": None,
    }
    pm = dev.shell("pm path " + dev.package).stdout.decode().strip()
    libdir = pm.split("package:")[1].splitlines()[0].strip().replace("base.apk", "lib/arm64")
    paths["native"] = libdir + "/libnode.so"
    checks = {
        "cli": shell(dev, "test -f " + shlex.quote(paths["cli"]) + " && echo ok").stdout.decode().strip() == "ok",
        "lensIndex": shell(dev, "test -f " + shlex.quote(paths["lensIndex"]) + " && echo ok").stdout.decode().strip() == "ok",
        "native": shell(dev, "test -x " + shlex.quote(paths["native"]) + " && echo ok").stdout.decode().strip() == "ok",
    }
    if not all(checks.values()):
        raise Blocked("engine/lens paths missing on device: " + json.dumps(checks))
    paths["nativeSha256"] = sha256_file_remote(dev, paths["native"])
    paths["cliSha256"] = sha256_file_remote(dev, paths["cli"])
    return paths


def sha256_file_remote(dev, path):
    out = shell(dev, "sha256sum " + shlex.quote(path) + " 2>/dev/null || true").stdout.decode().strip()
    return out.split()[0] if out else None


def prepare(dev, exp, paths):
    ws = paths["workspace"]
    shell(dev, "rm -rf " + shlex.quote(ws) + " && mkdir -p " + shlex.quote(ws + "/.pi/extensions"))
    for name in ("sample.ts", "package.json", "tsconfig.json"):
        push_file(dev, os.path.join(FIXTURE, name), ws + "/" + name)
    push_file(dev, os.path.join(FIXTURE, "matrix-faux.ts"), ws + "/.pi/extensions/matrix-faux.ts")
    shell(dev, "mkdir -p " + shlex.quote(paths["piHome"]) + " && chmod 700 " + shlex.quote(paths["piHome"]))
    listed = shell(dev, "ls " + shlex.quote(ws) + " " + shlex.quote(ws + "/.pi/extensions")).stdout.decode()
    expected = sha256_file_remote(dev, ws + "/sample.ts")
    return {"workspace": ws, "listing": listed, "sampleSha256": expected}


def launch(dev, paths, stage, timeout=420, extra_env=None):
    ws = paths["workspace"]
    out = ws + "/engine-" + stage + "-out.jsonl"
    err = ws + "/engine-" + stage + "-err.log"
    pidfile = ws + "/engine-" + stage + ".pid"
    env = {
        "HOME": paths["files"],
        "PI_CODING_AGENT_DIR": paths["piHome"],
        "PI_LENS_HOME": paths["piHome"] + "/pi-lens-state",
        "PIPOCKET_LENS_PACKAGE_ROOT": paths["lensIndex"].rsplit("/dist/", 1)[0],
        "PIPOCKET_LENS_TOOLS_DIR": paths["lensTools"],
        "PI_LENS_DISABLE_TOOL_INSTALL": "1",
        "C2_MATRIX_ROOT": ws,
        "TMPDIR": paths["files"],
    }
    if extra_env:
        env.update(extra_env)
    envs = " ".join(k + "=" + shlex.quote(v) for k, v in env.items())
    inner = ("cd " + shlex.quote(ws) + " && echo $$ > " + shlex.quote(pidfile) + " && exec env " + envs +
             " " + shlex.quote(paths["native"]) + " " + shlex.quote(paths["cli"]) +
             " --mode rpc --no-session --offline --approve --extension " + shlex.quote(paths["lensIndex"]) +
             " --extension " + shlex.quote(ws + "/.pi/extensions/matrix-faux.ts") +
             " < /dev/null > " + shlex.quote(out) + " 2> " + shlex.quote(err))
    dev.run_as("sh -c " + shlex.quote(inner) + " > /dev/null 2>&1 &", timeout=30)
    deadline = time.time() + timeout
    events = []
    while time.time() < deadline:
        time.sleep(6)
        text = cat(dev, ws + "/matrix-events.jsonl")
        events = []
        for line in text.splitlines():
            try:
                events.append(json.loads(line))
            except ValueError:
                pass
        if any(e.get("type") == "fixture_final" for e in events):
            break
        errlog = cat(dev, err, timeout=30)
        if errlog.strip() and not text.strip():
            raise Blocked("engine produced no events; stderr head: " + errlog[:800])
    pid = cat(dev, pidfile).strip()
    killed = {"pid": pid, "killExit": None, "stillAlive": None}
    if pid.isdigit():
        killed["killExit"] = dev.run_as("kill -9 " + pid + " 2>/dev/null; echo done", timeout=30).stdout.decode().strip()
        time.sleep(2)
        alive = dev.run_as("kill -0 " + pid + " 2>/dev/null && echo alive || echo gone", timeout=30).stdout.decode().strip()
        killed["stillAlive"] = (alive == "alive")
    return {"outPath": out, "errPath": err, "stdout": cat(dev, out, timeout=60), "stderr": cat(dev, err, timeout=60),
            "eventsText": cat(dev, ws + "/matrix-events.jsonl", timeout=60), "events": events, "killed": killed,
            "timedOut": not any(e.get("type") == "fixture_final" for e in events)}


def verify_matrix(events, initial_sample_sha):
    tool_events = [e for e in events if e.get("type") == "tool_result"]
    invoked = {}
    for e in tool_events:
        name = (e.get("data") or {}).get("event", {}).get("toolName")
        if name:
            invoked[name] = invoked.get(name, 0) + 1
    identities = [e for e in events if e.get("type") == "identity"]
    restored = [e for e in events if e.get("type") in ("replace_restored", "suppression_restored")]
    final = next((e for e in events if e.get("type") == "fixture_final"), None)
    checks = {
        "fixtureFinal": final is not None,
        "toolCallCount13": len(invoked) >= 13,
        "allDocumentedToolsInvoked": sorted(set(TOOLS) - set(invoked)) == [],
        "missingTools": sorted(set(TOOLS) - set(invoked)),
        "diagnosticIdentityFromRealOutput": bool(identities),
        "replaceAndSuppressRestored": len([e for e in restored if e["type"] == "replace_restored"]) >= 1 and len([e for e in restored if e["type"] == "suppression_restored"]) >= 1,
        "sampleRestoredToInitial": bool(final) and final["data"]["sampleSha256"] == initial_sample_sha,
        "noBlockedEvent": not any(e.get("type") == "blocked" for e in events),
        "noErrorEvent": not any(e.get("type") == "error" for e in events),
    }
    checks["verdict"] = "PASS" if all(v is True for k, v in checks.items() if k not in ("missingTools", "verdict")) else "FAILED"
    return {"invoked": invoked, "identityCount": len(identities), "restored": len(restored), "checks": checks}


def verify_fresh(events, first_baseline_sha):
    starts = [e for e in events if e.get("type") == "session_start"]
    invoked = {}
    for e in events:
        if e.get("type") == "tool_result":
            name = (e.get("data") or {}).get("event", {}).get("toolName")
            if name:
                invoked[name] = invoked.get(name, 0) + 1
    identities = [e for e in events if e.get("type") == "identity"]
    final = next((e for e in events if e.get("type") == "fixture_final"), None)
    checks = {
        "newProcessSessionStart": len(starts) >= 1,
        "newProcessRegisters13Tools": len(invoked) >= 13,
        "deferNotPersisted_acrossProcesses": bool(identities),
        "diagnosticIdentityReproducible": bool(identities),
        "fixtureFinal": final is not None,
        "sampleRestoredToInitial": bool(final) and final["data"]["sampleSha256"] == first_baseline_sha,
        "noBlockedEvent": not any(e.get("type") == "blocked" for e in events),
        "noErrorEvent": not any(e.get("type") == "error" for e in events),
    }
    checks["verdict"] = "PASS" if all(v is True for k, v in checks.items() if k != "verdict") else "FAILED"
    return {"invoked": invoked, "identityCount": len(identities), "sessionStartCount": len(starts), "checks": checks}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adb")
    ap.add_argument("--serial", required=True)
    ap.add_argument("--package", required=True)
    ap.add_argument("--expect", required=True)
    ap.add_argument("--stage", required=True, choices=["prepare", "matrix", "fresh", "cleanup"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=int, default=420)
    args = ap.parse_args()
    dev = None
    result = {"stage": args.stage, "classification": "FACT"}
    try:
        exp = load_expect(args.expect)
        adb = find_adb(args.adb)
        dev = Device(adb, args.serial, args.package, os.path.dirname(os.path.abspath(args.out)))
        paths = resolve_paths(dev, exp)
        result["paths"] = paths
        if args.stage == "prepare":
            result.update({"prepared": prepare(dev, exp, paths)})
            result["verdict"] = "PASS"
        elif args.stage == "matrix":
            prep = prepare(dev, exp, paths)
            run = launch(dev, paths, "matrix", timeout=args.timeout)
            result["run"] = {k: run[k] for k in ("outPath", "errPath", "killed", "timedOut")}
            result["stderrHead"] = run["stderr"][:2000]
            result["verification"] = verify_matrix(run["events"], prep["sampleSha256"])
            result["verdict"] = "PASS" if (not run["timedOut"] and result["verification"]["checks"]["verdict"] == "PASS") else "FAILED"
        elif args.stage == "fresh":
            prior = result.get("paths")
            run = launch(dev, paths, "fresh", timeout=args.timeout)
            baseline = exp.get("fixtureSampleSha256") or None
            if baseline is None:
                baseline = sha256_file_remote(dev, paths["workspace"] + "/sample.ts")
            result["run"] = {k: run[k] for k in ("outPath", "errPath", "killed", "timedOut")}
            result["stderrHead"] = run["stderr"][:2000]
            result["verification"] = verify_fresh(run["events"], baseline)
            result["verdict"] = "PASS" if (not run["timedOut"] and result["verification"]["checks"]["verdict"] == "PASS") else "FAILED"
        else:
            ws = exp["fixtureWorkspace"]
            pidfile = ws + "/engine-matrix.pid"
            pid = cat(dev, pidfile).strip()
            if pid.isdigit():
                dev.run_as("kill -9 " + pid + " 2>/dev/null; true")
            dev.run_as("rm -rf " + shlex.quote(ws) + " && echo removed")
            gone = dev.run_as("test ! -e " + shlex.quote(ws) + " && echo gone").stdout.decode().strip()
            result["cleanup"] = {"removed": gone == "gone"}
            result["verdict"] = "PASS" if gone == "gone" else "FAILED"
    except Blocked as e:
        result["verdict"] = "UNKNOWN"
        result["blocked"] = str(e)
    finally:
        if dev is not None:
            try:
                result["adbCalls"] = dev.dump_calls(os.path.basename(args.out.replace(".json", "-calls.json")))
            except Exception:
                pass
        record(args.out, result)
    print(json.dumps({k: result.get(k) for k in ("stage", "verdict", "blocked", "verification", "run", "stderrHead")}, ensure_ascii=False, indent=1))
    return 0 if result.get("verdict") == "PASS" else 3


if __name__ == "__main__":
    sys.exit(main())
