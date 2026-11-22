
import json, os
p = r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510\checks\inputs-verify.json"
d = json.load(open(p, encoding="utf-8"))
print("CANDIDATE", d["candidate"])
z = d["zip"]
print("ZIP", {k: z[k] for k in ("memberCount", "fileMemberCount", "dirMemberCount", "testzipBadMember", "unsafeCount")})
print("NAMES", json.dumps(z["namesSample"][:8], ensure_ascii=False))
print("INTERNAL", json.dumps(z["internal"], ensure_ascii=False))
print("MANIFEST", z.get("engineManifestContent"))
for repo, r in d["repos"].items():
    print("REPO", repo, "exists=", r.get("exists"), "head=", r.get("head"), "branch=", r.get("branch"), "statusLines=", len(r.get("statusPorcelain") or []))
print("DELIVERY", json.dumps({"parent": d["deliveryParent"], "target": d["deliveryTarget"]}, ensure_ascii=False))
