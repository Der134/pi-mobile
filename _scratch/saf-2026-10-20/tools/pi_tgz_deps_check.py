import json
import sys
import tarfile

TGZ = r"F:/workspace/pi-mobile/pipocket/app/assets/engine/pi.tgz"
OUT = r"F:/workspace/pi-mobile/_scratch/saf-2026-10-20/tools/pi_tgz_deps_check.txt"

lines = []
with tarfile.open(TGZ, "r:gz") as tf:
    names = tf.getnames()
    pkg_member = None
    for n in names:
        if n.endswith("pi-apk/package.json"):
            pkg_member = n
            break
    if pkg_member is None:
        print("package.json not found")
        sys.exit(1)
    pkg = json.loads(tf.extractfile(pkg_member).read().decode("utf-8"))

    top = set()
    for n in names:
        parts = n.split("/")
        if "pi-apk/node_modules" in n:
            idx = parts.index("node_modules")
            if idx + 1 < len(parts):
                seg = parts[idx + 1]
                if seg.startswith("@"):
                    if idx + 2 < len(parts):
                        top.add(seg + "/" + parts[idx + 2])
                else:
                    top.add(seg)

    lines.append("member: %s" % pkg_member)
    lines.append("name: %s version: %s" % (pkg.get("name"), pkg.get("version")))
    for sec in ("dependencies", "optionalDependencies", "peerDependencies"):
        deps = pkg.get(sec) or {}
        lines.append("")
        lines.append("[%s] count=%d" % (sec, len(deps)))
        missing = []
        for d in sorted(deps):
            ok = d in top
            lines.append("  %-40s %-12s %s" % (d, deps[d], "OK" if ok else "MISSING"))
            if not ok and sec in ("dependencies", "optionalDependencies"):
                missing.append(d)
    lines.append("")
    lines.append("total top-level node_modules packages: %d" % len(top))
    lines.append("missing (deps+optional): %s" % (", ".join(missing) if missing else "none"))

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("WROTE", OUT)
print("missing_count", len(missing))
