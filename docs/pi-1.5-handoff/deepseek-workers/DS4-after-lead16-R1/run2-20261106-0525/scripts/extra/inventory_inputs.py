
import json, os
bases = {
 "BUNDLE_V2": r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\BUNDLE-V2",
 "FINAL16": r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\FINAL16",
 "C1R4": r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\C1-R4",
}
for name, base in bases.items():
    print("=== " + name + " EXISTS=" + str(os.path.isdir(base)))
    if not os.path.isdir(base):
        continue
    for dirpath, dirnames, filenames in os.walk(base):
        rel = os.path.relpath(dirpath, base)
        depth = 0 if rel == "." else rel.count(os.sep) + 1
        if depth > 2:
            dirnames[:] = []
            continue
        if dirnames:
            print("  [" + rel + "]/ " + ", ".join(sorted(dirnames)[:25]))
        for f in sorted(filenames):
            p = os.path.join(dirpath, f)
            print("   " + (rel + "/" if rel != "." else "") + f + "  " + str(os.path.getsize(p)))
        if depth >= 2:
            dirnames[:] = []
