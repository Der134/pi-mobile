#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P2 (DS4-after-lead16): per-package load+registration attribution on asset16
pi 1.5.0 CLI, bundled six-package tree at npm/pipocket-extensions/node_modules.
Each package loads alone in its own isolated agent dir; diff against a
no-extension baseline. No network, no credentials, no real model call."""
import hashlib, json, os, subprocess, sys, time

T = 'C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-ds4-lead-review-20261106-w87iz23t'
ROOT = os.path.join(T, "root")
NODE = r"D:\Programs\nodejs\node.exe"
CLI = os.path.join(ROOT, "runtime", "pi-apk", "dist", "bundle", "cli.js")
NM = os.path.join(ROOT, r"runtime\npm\pipocket-extensions\node_modules")
DEL = 'F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\lead\\ds4-after-lead16-review-2026-11-06'
OUT = os.path.join(DEL, "checks")
PROBE = os.path.join(T, "tools", "six-probe.ts")
os.makedirs(OUT, exist_ok=True)

PKGS = ["pi-web-access", "@juicesharp/rpiv-ask-user-question", "@juicesharp/rpiv-todo",
        "pi-lens", "pi-powerline-footer", "pi-subagents"]
EXT_FILES = {
    "pi-web-access": "dist/index.js",
    "@juicesharp/rpiv-ask-user-question": "index.ts",
    "@juicesharp/rpiv-todo": "index.ts",
    "pi-lens": "dist/index.js",
    "pi-powerline-footer": "index.ts",
    "pi-subagents": "bundle/index.js",
}
WANT = {"pi-web-access": "0.46.0", "@juicesharp/rpiv-ask-user-question": "2.15.0",
        "@juicesharp/rpiv-todo": "2.15.0", "pi-lens": "4.4.8",
        "pi-powerline-footer": "0.22.0", "pi-subagents": "0.84.0"}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

def run_case(label, ext_paths):
    case = os.path.join(ROOT, "loadcase-" + label)
    for d in ("agent", "home", "cwd", "logs"):
        os.makedirs(os.path.join(case, d), exist_ok=True)
    json.dump({"packages": [], "extensions": ext_paths},
              open(os.path.join(case, "agent", "settings.json"), "w", encoding="utf-8"))
    probe_out = os.path.join(case, "logs", "registry.json")
    env = dict(os.environ, PI_CODING_AGENT_DIR=os.path.join(case, "agent"),
               HOME=os.path.join(case, "home"), USERPROFILE=os.path.join(case, "home"),
               SIX_PROBE_OUT=probe_out)
    for k in list(env):
        if any(x in k.upper() for x in ("API_KEY", "TOKEN", "SECRET")):
            env.pop(k, None)
    argv = [NODE, CLI, "--mode", "rpc", "--no-session", "--offline", "-e", PROBE]
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    p = subprocess.run(argv, cwd=os.path.join(case, "cwd"), env=env, capture_output=True,
                       text=True, timeout=600, input='{"id":"p2","type":"get_commands"}\n')
    open(os.path.join(case, "logs", "stdout.txt"), "w", encoding="utf-8").write(p.stdout)
    open(os.path.join(case, "logs", "stderr.txt"), "w", encoding="utf-8").write(p.stderr)
    reg = load(probe_out) if os.path.exists(probe_out) else {}
    return {"label": label, "case": case, "startedUtc": started, "exitCode": p.returncode,
            "stderr": p.stderr[-4000:], "registry": reg,
            "tools": [t["name"] for t in reg.get("tools", [])],
            "commands": [c["name"] for c in reg.get("commands", [])],
            "toolMeta": reg.get("tools", []), "commandMeta": reg.get("commands", [])}

runs = {"baseline": run_case("baseline", [])}
for name in PKGS:
    entry = os.path.join(NM, name.replace("/", os.sep), EXT_FILES[name])
    if not os.path.isfile(entry):
        print("MISSING_ENTRY", name, entry, flush=True)
    runs[name] = run_case("one-" + name.replace("/", "_"), [entry])
runs["all-six"] = run_case("all-six", [os.path.join(NM, n.replace("/", os.sep), EXT_FILES[n]) for n in PKGS])

base_t, base_c = set(runs["baseline"]["tools"]), set(runs["baseline"]["commands"])
meta = {}
for name in PKGS:
    base = os.path.join(NM, name.replace("/", os.sep))
    pj = load(os.path.join(base, "package.json"))
    meta[name] = {"version": pj.get("version"), "piField": pj.get("pi"),
                  "entryRelative": EXT_FILES[name],
                  "entrySha256": sha(os.path.join(base, EXT_FILES[name])),
                  "packageJsonSha256": sha(os.path.join(base, "package.json")),
                  "engines": pj.get("engines"),
                  "peerDependencies": pj.get("peerDependencies"),
                  "optionalDependencies": pj.get("optionalDependencies"),
                  "dependenciesCount": len(pj.get("dependencies") or {})}
added = {}
for name in PKGS:
    a_t = sorted(set(runs[name]["tools"]) - base_t)
    a_c = sorted(set(runs[name]["commands"]) - base_c)
    removed = sorted(base_t - set(runs[name]["tools"]))
    added[name] = {"tools": a_t, "commands": a_c, "baselineToolsRemoved": removed,
                   "exitCode": runs[name]["exitCode"],
                   "loadsWithoutError": runs[name]["exitCode"] == 0,
                   "stderrEmpty": runs[name]["stderr"].strip() == ""}
allsm = runs["all-six"]
union_t = set(base_t).union(*(set(added[n]["tools"]) for n in PKGS))
union_c = set(base_c).union(*(set(added[n]["commands"]) for n in PKGS))
lockp = os.path.join(NM, "..", "package-lock.json")
lock = {}
if os.path.exists(lockp):
    lk = load(lockp)
    for name in PKGS:
        e = (lk.get("packages") or {}).get("node_modules/" + name)
        if e:
            lock[name] = {"version": e.get("version"), "integrity": e.get("integrity")}
res = {
    "classification": "FACT",
    "isolatedRuns": {k: {kk: vv for kk, vv in v.items() if kk not in ("registry", "toolMeta", "commandMeta")}
                     for k, v in runs.items()},
    "engine": {"cli": CLI, "cliSha256": sha(CLI), "node": NODE,
               "piVersion": load(os.path.join(ROOT, r"runtime\pi-apk\package.json")).get("version"),
               "piTgzInputSha256": "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505",
               "npmTgzInputSha256": "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866",
               "bundledPackagesRoot": NM,
               "lockUsed": lockp, "lockfileVersion": lk.get("lockfileVersion") if os.path.exists(lockp) else None},
    "baseline": {"tools": sorted(base_t), "commands": sorted(base_c)},
    "packages": meta, "lockIntegrity": lock, "perPackageAdded": added,
    "allSix": {"exitCode": allsm["exitCode"], "stderrEmpty": allsm["stderr"].strip() == "",
               "toolCount": len(allsm["tools"]), "commandCount": len(allsm["commands"]),
               "tools": allsm["tools"], "commands": allsm["commands"],
               "toolMeta": allsm["toolMeta"], "commandMeta": allsm["commandMeta"]},
}
res["checks"] = {
    "allRunsExit0": all(v["exitCode"] == 0 for v in runs.values()),
    "allRunsStderrEmpty": all(v["stderr"].strip() == "" for v in runs.values()),
    "versionsFixed": all(meta[n]["version"] == WANT[n] for n in PKGS),
    "lockIntegrityForAllSix": len(lock) == 6,
    "allSixToolCount": len(allsm["tools"]) == sum(len(added[n]["tools"]) for n in PKGS) + len(base_t),
    "allSixCommandCount": len(allsm["commands"]) == sum(len(added[n]["commands"]) for n in PKGS) + len(base_c),
    "unionEqualsAllSixTools": union_t == set(allsm["tools"]),
    "unionEqualsAllSixCommands": union_c == set(allsm["commands"]),
    "webAccess5Tools": len(added["pi-web-access"]["tools"]) == 5,
    "ask1Tool": added["@juicesharp/rpiv-ask-user-question"]["tools"] == ["ask_user_question"],
    "todo1Tool1Command": added["@juicesharp/rpiv-todo"]["tools"] == ["todo"] and added["@juicesharp/rpiv-todo"]["commands"] == ["todos"],
    "lens13Tools9Commands": len(added["pi-lens"]["tools"]) == 13 and len(added["pi-lens"]["commands"]) == 9,
    "powerline9Commands0Tools": len(added["pi-powerline-footer"]["commands"]) == 9 and len(added["pi-powerline-footer"]["tools"]) == 0,
    "subagents4Tools19Commands": len(added["pi-subagents"]["tools"]) == 4 and len(added["pi-subagents"]["commands"]) == 19,
    "noBaselineToolLost": all(not added[n]["baselineToolsRemoved"] for n in PKGS),
}
res["pass"] = all(res["checks"].values())
res["failedChecks"] = [k for k, v in res["checks"].items() if not v]
json.dump(res, open(os.path.join(OUT, "P2-six-load.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "failed": res["failedChecks"],
                  "added": {k: [len(v["tools"]), len(v["commands"])] for k, v in added.items()},
                  "allSix": [len(allsm["tools"]), len(allsm["commands"])],
                  "versions": {k: meta[k]["version"] for k in PKGS}}, ensure_ascii=False))
sys.exit(0 if res["pass"] else 1)
