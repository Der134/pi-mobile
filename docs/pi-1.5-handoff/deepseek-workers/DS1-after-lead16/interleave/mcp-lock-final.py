#!/usr/bin/env python3
"""MCP interleave on the final helper bytes.

Derived from the leader's archived mcp-lock-probe-exact.py (copied read-only). Only the path
plumbing changed: the pi tree, the scratch work root and the candidate source root are all
passed explicitly instead of being read from the leader's TEMP.json.
argv: <phase> <piApkDir> <workDir> <repoDir>
"""
from pathlib import Path
import concurrent.futures, hashlib, json, os, subprocess, sys, time

out = Path(__file__).resolve().parent
phase = sys.argv[1]
engine = Path(sys.argv[2])
work = Path(sys.argv[3])
repo = Path(sys.argv[4])
assert phase in ("red", "green")
assert (engine / "dist/extensions/mcp/config.js").is_file(), engine
work.mkdir(parents=True, exist_ok=True)
base = Path(__import__("tempfile").mkdtemp(prefix="mcp-lock-" + phase + "-", dir=str(work)))
node = "D:/Programs/nodejs/node.exe"
env = {k: v for k, v in os.environ.items()
       if not any(s in k.upper() for s in ["TOKEN", "SECRET", "API_KEY", "CREDENTIAL"])}
src = (repo / "app/lib/settings_file_lock.dart").read_text(encoding="utf8")
program = src.split('const String settingsLockProgram = r"""', 1)[1].split('""";', 1)[0]
helper_code = base / "settings-helper.cjs"
helper_code.write_text(program, encoding="utf8")
actor = base / "actual-mcp-actor.mjs"
actor.write_text('''import fs from 'node:fs';
import {syncBuiltinESMExports} from 'node:module';
import {pathToFileURL} from 'node:url';
const [modulePath,target,flag] = process.argv.slice(2);
if (flag) {
  const read = fs.readFileSync;
  let paused = false;
  fs.readFileSync = function(path, ...args) {
    const result = read.call(this, path, ...args);
    if (String(path) === target && !paused) {
      paused = true;
      fs.writeFileSync(flag, 'actual-mcp-read');
      Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 2400);
    }
    return result;
  };
  syncBuiltinESMExports();
}
const {addMcpServerConfig} = await import(pathToFileURL(modulePath).href);
addMcpServerConfig(target,'probe-pi',{command:'probe-no-exec'});
''', encoding="utf8")
module = str(engine / "dist/extensions/mcp/config.js")
pool = concurrent.futures.ThreadPoolExecutor(max_workers=2)


def helper(target):
    return subprocess.Popen([node, "-e", program, str(engine / "dist/bundle/cli.js"), str(target)],
                            env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, encoding="utf8")


def read_line(p):
    line = pool.submit(p.stdout.readline).result(timeout=20)
    if not line:
        err = p.stderr.read() if p.stderr else ""
        raise RuntimeError("helper produced no frame; stderr=" + err[:400])
    return json.loads(line)


def commit(p, data):
    p.stdin.write(json.dumps({"next": json.dumps(data)}) + "\n")
    p.stdin.flush()
    rec = read_line(p)
    p.wait(timeout=20)
    assert p.returncode == 0 and rec.get("committed"), (p.returncode, rec)
    p.stdin.close(); p.stdout.close(); p.stderr.close()


def seed(name):
    d = base / name
    d.mkdir()
    p = d / "mcp.json"
    p.write_text(json.dumps({"sentinel": 42,
                             "mcpServers": {"probe-app": {"command": "probe-no-exec"}}}),
                 encoding="utf8")
    return p


results = []
target = seed("app-holds")
p = helper(target)
try:
    read = read_line(p)
    before = target.read_bytes()
    actor_run = subprocess.run([node, str(actor), module, str(target)], env=env,
                               capture_output=True, timeout=20)
    unchanged = target.read_bytes() == before
    nxt = json.loads(read["text"])
    nxt["mcpServers"]["probe-app"]["exposure"] = "tools"
    commit(p, nxt)
    retry = subprocess.run([node, str(actor), module, str(target)], env=env,
                           capture_output=True, timeout=20)
    after = json.loads(target.read_text())
    results.append({
        "case": "actual App lock program holds; actual MCP module must reject until released",
        "actorExitWhileLocked": actor_run.returncode,
        "lockErrorObserved": b"ELOCKED" in actor_run.stderr,
        "bytesUnchangedWhileAppHolds": unchanged,
        "retryExitAfterRelease": retry.returncode,
        "appFieldPreserved": after["mcpServers"]["probe-app"].get("exposure") == "tools",
        "piEntryPresent": "probe-pi" in after["mcpServers"],
        "passed": actor_run.returncode != 0 and unchanged and retry.returncode == 0
                  and after["mcpServers"]["probe-app"].get("exposure") == "tools",
    })
finally:
    if p.poll() is None:
        p.kill(); p.wait()

target = seed("pi-holds")
flag = target.parent / "read.flag"
actor_p = subprocess.Popen([node, str(actor), module, str(target), str(flag)], env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
try:
    deadline = time.monotonic() + 15
    while not flag.exists() and actor_p.poll() is None and time.monotonic() < deadline:
        time.sleep(.01)
    assert flag.exists(), "pi actor never reached its read"
    lock_observed = Path(str(target) + ".lock").exists()
    p = helper(target)
    try:
        read = read_line(p)
        nxt = json.loads(read["text"])
        nxt["mcpServers"]["probe-app"]["exposure"] = "tools"
        commit(p, nxt)
    finally:
        if p.poll() is None:
            p.kill(); p.wait()
    actor_p.communicate(timeout=20)
    after = json.loads(target.read_text())
    results.append({
        "case": "actual MCP read/edit transaction overlaps actual App lock program",
        "piLockObservedAtActualRead": lock_observed,
        "actorExit": actor_p.returncode,
        "appFieldPreserved": after["mcpServers"]["probe-app"].get("exposure") == "tools",
        "piEntryPresent": "probe-pi" in after["mcpServers"],
        "passed": lock_observed and actor_p.returncode == 0
                  and after["mcpServers"]["probe-app"].get("exposure") == "tools"
                  and "probe-pi" in after["mcpServers"],
    })
finally:
    if actor_p.poll() is None:
        actor_p.kill(); actor_p.wait()
pool.shutdown(wait=True)
report = {
    "scope": "actual archived App lock program and actual pi MCP config module on the FINAL "
             "candidate bytes, self-created mcp.json; the Node fs hook only delays the actual "
             "target read, it does not replace the implementation; zero device/network/model actions",
    "phase": phase,
    "engine": str(engine),
    "mcpModuleSha256": hashlib.sha256(Path(module).read_bytes()).hexdigest(),
    "helperProgramSha256": hashlib.sha256(program.encode()).hexdigest(),
    "helperSourceFile": str(repo / "app/lib/settings_file_lock.dart"),
    "cases": results,
    "allPass": all(r["passed"] for r in results),
}
(out / ("MCP-LOCK-exact-" + phase + ".json")).write_text(json.dumps(report, indent=2),
                                                       encoding="utf8")
print(json.dumps(report, indent=2, ensure_ascii=False))
sys.exit(0 if report["allPass"] else 1)
