#!/usr/bin/env python
"""P3-3: apply the minimal SgRunner managed-tools patch to the candidate lens tree.

Upstream fact used (pi-lens 4.4.8 dist/index.js):
  * line 37511: TOOLS_DIR = android && PIPOCKET_LENS_TOOLS_DIR ? env : global(pi-lens)/tools
  * line 52020: discoverManagedTool(toolId) -> ensureTool(allowInstall:false) -> getToolPath
  * line 35520/35543: getToolPath checks TOOLS_DIR/node_modules/.bin/<binaryName> and
    verifies it by running --version
  * SgRunner.doEnsureAvailable only probes PATH/global/platform/brew + auto-install, so a
    managed ast-grep is never consulted; the R3 patch probed the env dir before the trust
    filter without absolute/realpath ownership checks.

Patch: after `trustedProject` is computed, probe the existing managed resolver, accepting
only an ABSOLUTE path whose realpath is NOT inside the project cwd; then validate with the
existing probeCommand (which requires ast-grep's --version output). The PATH/npx/global
tiers and their trust gating stay untouched.

Writes checks/P3-js-patch.json and work/lens-source/.../dist/index.js (candidate copy).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "work", "lens-source", "package", "npm", "node_modules", "pi-lens", "dist")
INDEX = os.path.join(DIST, "index.js")
OUT = os.path.join(ROOT, "checks", "P3-js-patch.json")
CHECK_MJS = os.path.join(ROOT, "work", "dist-check.mjs")

ANCHOR = b'        const trustedProject = getProjectTrustState() === "trusted";\n        const pathCommand = await this.probeCommandCandidates(['
INSERTION = b'''        const trustedProject = getProjectTrustState() === "trusted";
        // PiPocket Android: the App ships ast-grep as a native library and exports the
        // managed tools dir through PIPOCKET_LENS_TOOLS_DIR (see TOOLS_DIR above). A bare
        // argv[0] cannot resolve its own realpath on Android, so ask the existing managed
        // resolver for its ABSOLUTE path. Only absolute paths whose realpath is outside the
        // project cwd are accepted; relative or project-controlled paths stay rejected so
        // they cannot bypass the project-trust gate that guards the PATH/npx tiers below.
        if (process.platform === "android" && process.env.PIPOCKET_LENS_TOOLS_DIR) {
          const managedCandidate = await discoverManagedTool("ast-grep");
          if (managedCandidate) {
            try {
              if (path71.isAbsolute(managedCandidate)) {
                const realManaged = fs58.realpathSync(managedCandidate);
                const relManaged = path71.relative(process.cwd(), realManaged);
                const projectControlled = relManaged === "" || (!relManaged.startsWith("..") && !path71.isAbsolute(relManaged));
                if (!projectControlled && await this.probeCommand(realManaged, [])) {
                  this.sgPath = realManaged;
                  this.sgArgsPrefix = [];
                  this.sgSpawnOptions = void 0;
                  this.noteAvailable(startedAt, `ast-grep found in managed tools dir: ${realManaged}`);
                  return true;
                }
              }
            } catch {
            }
          }
        }
        const pathCommand = await this.probeCommandCandidates(['''


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def find_node():
    for p in (r"D:\Programs\nodejs\node.exe", r"C:\Program Files\nodejs\node.exe"):
        if os.path.isfile(p):
            return p
    w = shutil.which("node")
    return w


def main():
    with open(INDEX, "rb") as f:
        original = f.read()
    before_sha = hashlib.sha256(original).hexdigest()
    anchor_count = original.count(ANCHOR)
    if anchor_count != 1:
        print(json.dumps({"error": "anchor count %d != 1" % anchor_count}))
        sys.exit(1)
    already = b"managed tools dir" in original and b"discoverManagedTool(\"ast-grep\")" in original
    if already:
        patched = original
        applied = False
    else:
        patched = original.replace(ANCHOR, INSERTION, 1)
        applied = True
        with open(INDEX, "wb") as f:
            f.write(patched)
    after_sha = hashlib.sha256(patched).hexdigest()
    node = find_node()
    check = {"node": node, "ran": False}
    if node:
        with open(CHECK_MJS, "wb") as f:
            f.write(patched)
        cp = subprocess.run([node, "--check", CHECK_MJS], capture_output=True,
                            text=True, encoding="utf-8", errors="replace", timeout=120)
        check = {"node": node, "ran": True, "exit": cp.returncode,
                 "stdout": cp.stdout[-2000:], "stderr": cp.stderr[-2000:]}
        cp2 = subprocess.run([node, "--version"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=60)
        check["nodeVersion"] = cp2.stdout.strip()
    diff = ""
    try:
        import difflib
        a = original.decode("utf-8", "replace").splitlines(keepends=True)
        b = patched.decode("utf-8", "replace").splitlines(keepends=True)
        diff = "".join(difflib.unified_diff(a, b, fromfile="a/dist/index.js",
                                            tofile="b/dist/index.js", n=3))
    except Exception:  # noqa: BLE001
        diff = "(diff unavailable)"
    out = {
        "file": os.path.relpath(INDEX, ROOT),
        "engine": "pi-lens 4.4.8 dist/index.js",
        "sourceAnchors": {
            "TOOLS_DIR": "dist/index.js:37511",
            "discoverManagedTool": "dist/index.js:52020",
            "getToolPathLocalBin": "dist/index.js:35520,35543",
            "doEnsureAvailable": "dist/index.js:52937-52960",
            "probeCommandVersionCheck": "dist/index.js:53163-53199",
        },
        "beforeSha256": before_sha,
        "beforeBytes": len(original),
        "afterSha256": after_sha,
        "afterBytes": len(patched),
        "appliedNow": applied,
        "anchorCount": anchor_count,
        "insertedBytes": len(patched) - len(original),
        "nodeSyntaxCheck": check,
        "diff": diff,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "beforeSha256": before_sha,
        "afterSha256": after_sha,
        "appliedNow": applied,
        "insertedBytes": out["insertedBytes"],
        "nodeSyntaxCheck": check,
        "diffLines": len(diff.splitlines()),
        "diff": diff[:4000],
    }, ensure_ascii=False, indent=2))
    if check.get("exit") not in (0, None):
        sys.exit(1)


if __name__ == "__main__":
    main()
