#!/usr/bin/env python3
"""Build one complete host-suite experiment root (all 9 original host files can run).

Mirrors the leader's FINAL16 layout (fixtures/pristine + fixtures/cases/<6 cases> +
legacy-repro/case/support + c1-support/c1-evidence) so the ORIGINAL case judgements are
reproduced unchanged. Big trees are materialised as hardlinks to one extracted copy to keep
the C: budget usable; nothing in the shared handoff or another worker's directory is touched.
argv: <tempRoot> <name> <nodeExe>
"""
import json, os, shutil, subprocess, sys

TEMP = os.path.normpath(sys.argv[1]); NAME = sys.argv[2]; NODE = sys.argv[3]
SRC = os.path.join(TEMP, "fixtures")            # prepared pristine trees live here
EXP = os.path.normpath(os.path.join(TEMP, NAME))
PI_REQUIRED = ["dist/bundle/cli.js", "dist/core/agent-session.js",
               "dist/modes/rpc/rpc-mode.js", "package.json",
               "node_modules/jiti/package.json"]

assert os.path.dirname(EXP) == TEMP, EXP
assert not os.path.exists(EXP), "experiment root must not exist: " + EXP
assert os.path.isdir(os.path.join(SRC, "pristine", "pi-apk")), "pristine pi-apk missing"


def junction(link, target):
    subprocess.run(["cmd", "/c", "mklink", "/J", link, target], check=True, capture_output=True)


def link_tree(src, dst):
    """Copy a tree, using hardlinks for files (same content, one physical copy)."""
    for base, dirs, files in os.walk(src):
        rel = os.path.relpath(base, src)
        target_dir = os.path.normpath(os.path.join(dst, rel))
        os.makedirs(target_dir, exist_ok=True)
        for f in files:
            s = os.path.join(base, f)
            d = os.path.join(target_dir, f)
            try:
                os.link(s, d)
            except OSError:
                shutil.copyfile(s, d)


os.makedirs(os.path.join(EXP, "fixtures"))
junction(os.path.join(EXP, "repo"), os.path.join(TEMP, "repo"))
shutil.copyfile(os.path.join(SRC, "holder.mjs"), os.path.join(EXP, "fixtures", "holder.mjs"))
os.makedirs(os.path.join(EXP, "fixtures", "native"))
shutil.copyfile(NODE, os.path.join(EXP, "fixtures", "native", "libnode.so"))
link_tree(os.path.join(SRC, "pristine"), os.path.join(EXP, "fixtures", "pristine"))

src_cfg = json.load(open(os.path.join(SRC, "cases.json"), encoding="utf-8"))
cases_out = []
for c in src_cfg["cases"]:
    e = dict(c)
    for key in ["dir", "support", "settings"]:
        rel = os.path.relpath(c[key], os.path.join(SRC, "cases")).replace("\\", "/")
        e[key] = os.path.normpath(os.path.join(EXP, "fixtures", "cases", rel))
    kind = c["kind"]
    if kind == "held":
        link_tree(os.path.join(SRC, "pristine", "pi-apk"), os.path.join(e["support"], "pi-apk"))
        link_tree(os.path.join(SRC, "pristine", "npm"), os.path.join(e["support"], "npm"))
        if c.get("repair") != "marker-missing":
            shutil.copyfile(os.path.join(SRC, "pristine", "marker-valid.json"),
                            os.path.join(e["support"], ".engine-assets-active.json"))
        if c.get("repair") == "jiti":
            src_jiti = os.path.join(e["support"], "pi-apk", "node_modules", "jiti", "package.json")
            shutil.copyfile(src_jiti, os.path.join(e["dir"], "jiti-restore.json")) if False else None
            os.makedirs(e["dir"], exist_ok=True)
            shutil.copyfile(src_jiti, os.path.join(e["dir"], "jiti-restore.json"))
            os.unlink(src_jiti)
    os.makedirs(os.path.dirname(e["settings"]), exist_ok=True)
    with open(e["settings"], "w", encoding="utf-8") as f:
        f.write('{"sentinel":42}')
    cases_out.append(e)

cfg = dict(src_cfg)
cfg["root"] = os.path.join(EXP, "fixtures")
cfg["cases"] = cases_out
with open(os.path.join(EXP, "fixtures", "cases.json"), "w", encoding="utf-8") as f:
    f.write(json.dumps(cfg, indent=2, ensure_ascii=False))

# legacy leader repro input (leader_exception_classification_test.dart)
legacy = os.path.join(EXP, "legacy-repro", "case", "support")
os.makedirs(legacy, exist_ok=True)
link_tree(os.path.join(SRC, "pristine", "pi-apk"), os.path.join(legacy, "pi-apk"))
link_tree(os.path.join(SRC, "pristine", "npm"), os.path.join(legacy, "npm"))
for d in ["c1-support", "c1-evidence", "test-temp", "engine"]:
    os.makedirs(os.path.join(EXP, d), exist_ok=True)
link_tree(os.path.join(SRC, "pristine", "pi-apk"), os.path.join(EXP, "engine", "pi-apk"))
# the leader's layout also exposes the unpacked pi tree as engine-module/pi-apk, which the
# auth-first-create and engine-first-create host cases import their module paths from
link_tree(os.path.join(SRC, "pristine", "pi-apk"), os.path.join(EXP, "engine-module", "pi-apk"))

print(json.dumps({"exp": EXP, "cases": [c["name"] for c in cases_out],
                  "piApkFiles": sum(len(f) for _b, _d, f in os.walk(os.path.join(EXP, "fixtures", "pristine", "pi-apk"))),
                  "legacyPiApkFiles": sum(len(f) for _b, _d, f in os.walk(os.path.join(legacy, "pi-apk"))),
                  "hardlinked": True}, ensure_ascii=False))
