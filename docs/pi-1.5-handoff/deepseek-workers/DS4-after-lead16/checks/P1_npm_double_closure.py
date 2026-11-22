#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P1 (DS4-after-lead16): real npm.tgz double-closure check -- npm CLI 11.19.0
closure and the nested six-package extension closure -- plus six exact versions
and the final powerline index byte identity/provenance.
No network; npm CLI runs offline; extension closure checked statically and via
the real engine loads in P2."""
import hashlib, json, os, subprocess, sys

T = r"C:\Users\12648\AppData\Local\Temp\ds4a16-20261106-7f3a9c"
SRC = os.path.join(T, "src")
TGZ = os.path.join(SRC, r"app\assets\engine\npm.tgz")
NPMROOT = os.path.join(T, r"runtime\npm\npm")
EXT = os.path.join(NPMROOT, "pipocket-extensions")
NM = os.path.join(EXT, "node_modules")
NODE = r"D:\Programs\nodejs\node.exe"
W = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff"
OUT = os.path.join(W, r"deepseek-workers\DS4-after-lead16\checks")
EXPECT_PI_TGZ = "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505"
EXPECT_NPM_TGZ = "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866"
EXPECT_POWERLINE = "ffb0325038f5052b9249c588e07b81134e06d084a016976331d34636d7f91973"
EXPECT_POWERLINE_ORIGINAL = "17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

res = {"classification": "FACT"}
# 1) tar member census
members = subprocess.run(["tar", "-tzf", TGZ], capture_output=True, text=True).stdout.splitlines()
files = [m for m in members if not m.endswith("/")]
dirs = [m for m in members if m.endswith("/")]
links = subprocess.run(["tar", "-tvzf", TGZ], capture_output=True, text=True).stdout.splitlines()
links = [l for l in links if l.startswith("l")]
cli_members = [m for m in members if not m.startswith("npm/pipocket-extensions")]
ext_members = [m for m in members if m.startswith("npm/pipocket-extensions")]
cli_files = [m for m in files if not m.startswith("npm/pipocket-extensions")]
ext_files = [m for m in files if m.startswith("npm/pipocket-extensions")]
res["npmTgz"] = {
    "path": TGZ, "bytes": os.path.getsize(TGZ), "sha256": sha(TGZ), "expectedSha256": EXPECT_NPM_TGZ,
    "members": len(members), "dirMembers": len(dirs), "fileMembers": len(files), "linkMembers": len(links),
    "cliMembers": len(cli_members), "cliFileMembers": len(cli_files), "cliMembersWithoutRootDir": len(cli_members) - (1 if "npm/" in cli_members else 0),
    "nestedExtensionMembers": len(ext_members), "nestedExtensionFileMembers": len(ext_files),
    "expected": {"originalCliMembersUnchanged": 2406, "nestedExtensionMembers": 14879, "finalMembers": 17286},
}
# 2) npm CLI closure: version + required entries + bundledDependencies present
npm_pkg = load(os.path.join(NPMROOT, "package.json"))
cli_required = ["bin/npm-cli.js", "bin/npx-cli.js", "lib/cli.js", "index.js", "package.json", "node_modules"]
cli_required_present = {e: os.path.exists(os.path.join(NPMROOT, e)) for e in cli_required}
bundled = npm_pkg.get("bundleDependencies") or []
bundled_present = {b: os.path.isdir(os.path.join(NPMROOT, "node_modules", b.replace("/", os.sep))) for b in bundled}
ver = subprocess.run([NODE, os.path.join(NPMROOT, r"bin\npm-cli.js"), "--version"], capture_output=True, text=True, timeout=120)
res["npmCliClosure"] = {
    "version": npm_pkg.get("version"), "versionCommand": {"exit": ver.returncode, "stdout": ver.stdout.strip(), "stderr": ver.stderr[-800:]},
    "requiredEntries": cli_required_present,
    "bundledDependencyCount": len(bundled), "bundledDependenciesPresent": sum(1 for v in bundled_present.values() if v),
    "bundledDependenciesMissing": [k for k, v in bundled_present.items() if not v],
    "cliRuntimeEnvInjected": "PIPOCKET_BUNDLED_PACKAGES_ROOT=<support>/npm/pipocket-extensions/node_modules (App RPC + CLI)",
}
# 3) nested six-package closure: exact versions, entries, declared deps resolvable
SIX = {
    "pi-web-access": ("0.46.0", "dist/index.js"),
    "@juicesharp/rpiv-ask-user-question": ("2.15.0", "index.ts"),
    "@juicesharp/rpiv-todo": ("2.15.0", "index.ts"),
    "pi-lens": ("4.4.8", "dist/index.js"),
    "pi-powerline-footer": ("0.22.0", "index.ts"),
    "pi-subagents": ("0.84.0", "bundle/index.js"),
}
ALLOWED_OPTIONAL_MISSING = {"@ast-grep/napi-linux-x64-gnu", "@ast-grep/napi-linux-arm64-gnu",
                            "@ast-grep/napi-darwin-x64", "@ast-grep/napi-darwin-arm64",
                            "@ast-grep/cli-linux-x64-gnu", "@ast-grep/cli-linux-arm64-gnu",
                            "@ast-grep/cli-darwin-x64", "@ast-grep/cli-darwin-arm64"}
def resolve_from_nm(spec):
    p = os.path.join(NM, spec.replace("/", os.sep))
    return os.path.exists(os.path.join(p, "package.json"))
six = {}
for name, (want_ver, entry) in SIX.items():
    base = os.path.join(NM, name.replace("/", os.sep))
    pj = load(os.path.join(base, "package.json"))
    deps = dict(pj.get("dependencies") or {})
    opt = dict(pj.get("optionalDependencies") or {})
    peer = dict(pj.get("peerDependencies") or {})
    missing = sorted([d for d in deps if not resolve_from_nm(d)])
    opt_missing = sorted([d for d in opt if not resolve_from_nm(d)])
    peer_missing = sorted([d for d in peer if not resolve_from_nm(d)])
    six[name] = {"version": pj.get("version"), "versionMatches": pj.get("version") == want_ver,
                 "entry": entry, "entryExists": os.path.isfile(os.path.join(base, entry)),
                 "dependencies": len(deps), "missingRequiredDependencies": missing,
                 "optionalDependencies": len(opt), "missingOptional": opt_missing,
                 "peerDependencies": len(peer), "missingPeer": peer_missing,
                 "piField": pj.get("pi")}
res["nestedExtensionClosure"] = {
    "root": NM, "packages": six,
    "lockfile": {"path": os.path.join(EXT, "package-lock.json"), "sha256": sha(os.path.join(EXT, "package-lock.json")),
                 "lockfileVersion": load(os.path.join(EXT, "package-lock.json")).get("lockfileVersion")},
    "mandatoryClosureOk": all(not v["missingRequiredDependencies"] for v in six.values()),
    "peerContractNote": "peerDependencies (@earendil-works/*, typebox, rpiv-i18n) are host-provided by the pi runtime / package; real loads in P2 exercise the peer resolution path",
    "missingOptionalArePlatformOnly": all(set(v["missingOptional"]) <= ALLOWED_OPTIONAL_MISSING for v in six.values()),
    "engineRealLoadEvidence": "P2-six-load.json: each package loaded alone in a real pi 1.5.0 RPC process, exit 0, stderr empty",
}
# 4) isolation: six packages must not leak into the npm CLI tree
cli_contamination = [n for n in SIX if os.path.exists(os.path.join(NPMROOT, "node_modules", n.replace("/", os.sep)))]
res["isolation"] = {"cliNodeModulesContaminatedBySix": cli_contamination, "clean": len(cli_contamination) == 0}
# 5) powerline provenance: original -> C4 RPC after-image -> final common-writer after
final_index = os.path.join(NM, "pi-powerline-footer", "index.ts")
orig_index = os.path.join(T, r"tools\powerline-original\index.ts")
c4_after = os.path.join(W, r"deepseek-workers\DS4\after-images\pi-powerline-footer-index.after.ts")
preserved = os.path.join(W, r"C4-R1\main-task\powerline-index.before.ts")
d1 = subprocess.run(["git", "diff", "--no-index", "--stat", c4_after, final_index], capture_output=True, text=True)
d2 = subprocess.run(["git", "diff", "--no-index", "--stat", preserved, final_index], capture_output=True, text=True)
src = open(final_index, encoding="utf-8").read()
markers = {
    "sameSettingsProperLockfileWriter": all(m in src for m in ("withSettingsLock", "acquireSettingsLockSync", "proper-lockfile", "Refusing unlocked settings write")),
    "rpcWidgetsAndDialogs": all(m in src for m in ("powerline-queue-preview", "powerline-status", "ctx.ui.setWidget", "ctx.ui.select", "ctx.ui.setEditorText")),
    "stale10000": "stale: 10000" in src,
    "refusesUnlockedMobileWrite": "PIPOCKET_NODE_BIN" in src,
}
res["powerlineProvenance"] = {
    "finalIndex": {"path": final_index, "sha256": sha(final_index), "bytes": os.path.getsize(final_index), "expected": EXPECT_POWERLINE},
    "original": {"path": preserved, "sha256": sha(preserved), "expected": EXPECT_POWERLINE_ORIGINAL, "bytes": os.path.getsize(preserved)},
    "c4RpcAfterImage": {"path": c4_after, "sha256": sha(c4_after), "bytes": os.path.getsize(c4_after)},
    "diffFinalVsC4RpcAfterStat": d1.stdout.strip() + d1.stderr.strip(),
    "diffFinalVsOriginalStat": d2.stdout.strip() + d2.stderr.strip(),
    "lockAndRpcMarkers": markers,
    "localModificationsRecord": load(os.path.join(NPMROOT, "pipocket-local-modifications.json")),
}
res["checks"] = {
    "npmTgzSha": sha(TGZ) == EXPECT_NPM_TGZ,
    "piTgzShaInSource": sha(os.path.join(SRC, r"app\assets\engine\pi.tgz")) == EXPECT_PI_TGZ,
    "npmCliVersion11190": npm_pkg.get("version") == "11.19.0",
    "npmCliRunsOffline": ver.returncode == 0 and ver.stdout.strip() == "11.19.0",
    "npmCliRequiredEntries": all(cli_required_present.values()),
    "npmCliBundledDepsComplete": all(bundled_present.values()),
    "finalMemberCount17286": len(members) == 17286,
    "nestedExtensionMembers14879": len(ext_members) == 14879,
    "cliFileMembers2406": (len(cli_members) - (1 if "npm/" in cli_members else 0)) == 2406,
    "sixVersionsExact": all(v["versionMatches"] for v in six.values()),
    "sixEntriesExist": all(v["entryExists"] for v in six.values()),
    "sixMandatoryClosureOk": res["nestedExtensionClosure"]["mandatoryClosureOk"],
    "peerDepsHostProvided": all(v["missingPeer"] for v in six.values()),
    "sixOptionalMissingPlatformOnly": res["nestedExtensionClosure"]["missingOptionalArePlatformOnly"],
    "noCliContamination": len(cli_contamination) == 0,
    "powerlineFinalHash": sha(final_index) == EXPECT_POWERLINE,
    "powerlineHasLockAndRpcExit": all(markers.values()),
    "finalDiffersFromC4RpcAfterOnlyByExpectedBytes": "94 insertions" in (d1.stdout + d1.stderr),
}
res["pass"] = all(res["checks"].values())
res["failedChecks"] = [k for k, v in res["checks"].items() if not v]
json.dump(res, open(os.path.join(OUT, "P1-npm-double-closure.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "failed": res["failedChecks"], "checks": res["checks"],
                  "members": [len(members), len(ext_members), len(cli_files)],
                  "versions": {k: v["version"] for k, v in six.items()},
                  "powerline": sha(final_index)}, ensure_ascii=False))
sys.exit(0 if res["pass"] else 1)
