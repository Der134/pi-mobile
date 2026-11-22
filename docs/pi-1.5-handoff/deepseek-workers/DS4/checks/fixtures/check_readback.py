import json, os, shutil, hashlib

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
CHK = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4\checks"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

fixtures = os.path.join(T, "fixtures")
saved = os.path.join(fixtures, "fixture-1793863755860027", "pihome", "models.json")
cleared = os.path.join(fixtures, "fixture-1793863757473211", "pihome", "models.json")
settings = os.path.join(fixtures, "widget-support", "pihome", "settings.json")
seed = os.path.join(fixtures, "models.seed.json")
res = {"classification": "FACT", "provenance": "leftover fixture state of the accepted runtime widget tests (P5b) on the rebuilt 602-file source",
       "artifacts": {}, "checks": {}}
for label, p in (("seed", seed), ("saved", saved), ("cleared", cleared), ("settings", settings)):
    if os.path.exists(p):
        dst = os.path.join(CHK, "raw", f"widget-fixture-{label}.json")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(p, dst)
        res["artifacts"][label] = {"path": dst, "sha256": sha(dst), "bytes": os.path.getsize(dst)}
sd = json.load(open(seed, encoding="utf-8"))
sv = json.load(open(saved, encoding="utf-8"))
cl = json.load(open(cleared, encoding="utf-8"))
st = json.load(open(settings, encoding="utf-8"))
def prov(d):
    return (d.get("providers") or {}).get("openai") or {}
res["modelConfig"] = {
    "seedKeys": list(sd.keys()),
    "savedBaseUrl": prov(sv).get("baseUrl"),
    "clearedHasBaseUrl": "baseUrl" in prov(cl),
    "savedModelsIds": [m.get("id") for m in (prov(sv).get("models") or [])],
    "clearedModelsIds": [m.get("id") for m in (prov(cl).get("models") or [])],
    "savedOverrideNames": list((prov(sv).get("modelOverrides") or {}).keys()),
    "clearedOverrideNames": list((prov(cl).get("modelOverrides") or {}).keys()),
    "savedSchema": sv.get("$schema"), "clearedSchema": cl.get("$schema"),
    "savedSentinel": sv.get("probeC4R2Sentinel"), "clearedSentinel": cl.get("probeC4R2Sentinel"),
}
res["settings"] = {"defaultProvider": st.get("defaultProvider"), "defaultModel": st.get("defaultModel"),
                   "keys": list(st.keys())}
expectUrl = "http://127.0.0.1:1/c4-r2-ui"
res["checks"] = {
    "savedHasExpectedBaseUrl": prov(sv).get("baseUrl") == expectUrl,
    "clearedDroppedBaseUrl": "baseUrl" not in prov(cl),
    "modelsPreservedSaved": [m.get("id") for m in (prov(sv).get("models") or [])] == ["probe-c4-r2-model"],
    "modelsPreservedCleared": [m.get("id") for m in (prov(cl).get("models") or [])] == ["probe-c4-r2-model"],
    "overridesPreservedSaved": "gpt-4o-mini" in (prov(sv).get("modelOverrides") or {}),
    "overridesPreservedCleared": "gpt-4o-mini" in (prov(cl).get("modelOverrides") or {}),
    "schemaPreserved": sv.get("$schema") == cl.get("$schema") is not None,
    "sentinelPreserved": sv.get("probeC4R2Sentinel") == cl.get("probeC4R2Sentinel") is not None,
    "modelPickerWroteDefaults": st.get("defaultProvider") == "openai" and st.get("defaultModel") == "probe-c4-r2-model",
}
res["pass"] = all(res["checks"].values())
res["failedChecks"] = [k for k, v in res["checks"].items() if not v]
json.dump(res, open(os.path.join(CHK, "P5c-disk-readback.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "failed": res["failedChecks"], "checks": res["checks"]}, ensure_ascii=False))
