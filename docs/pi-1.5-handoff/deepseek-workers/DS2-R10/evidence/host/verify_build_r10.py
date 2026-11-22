import hashlib, json, zipfile
from pathlib import Path
root = Path(r"D:\PiAndroidTemp\workspaces\DS2-r10-20261109-ba2775")
apk = root / "work/rebuild/app/build/app/outputs/flutter-apk/app-debug.apk"
expected = {
    "engine_manifest.json": "8ae9c58d70dc4ae1b480cf51576edd08a2aa5320cb4a963461d6a6e1f658cc6b",
    "pi.tgz": "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505",
    "npm.tgz": "1bdedaeac87f0a36ca7760ab87a14c3fe10ad8ada0e9c534d2413ac73ca6e100",
    "lens-assets.tgz": "8f2a2fd9e1a9c0b7e09c68b8ab491281248cbd58d17f99e0d0c5129a9ab55275",
    "lens-assets-manifest.json": "7c8b7470c7e78a94b45b3efd53f5891f46072ab1b8c74ddea2bf9c2af47cdc55",
}
sha = hashlib.sha256(apk.read_bytes()).hexdigest()
with zipfile.ZipFile(apk) as z:
    bad = z.testzip()
    assets = {n: hashlib.sha256(z.read("assets/flutter_assets/assets/engine/" + n)).hexdigest() for n in expected}
record = {
    "apk": {"path": str(apk), "bytes": apk.stat().st_size, "sha256": sha, "zipTest": bad},
    "assets": assets, "assetsMatch": assets == expected,
    "engineServiceSha256": hashlib.sha256((root/"work/rebuild/app/lib/engine_service.dart").read_bytes()).hexdigest(),
    "r9BaselineEngineServiceSha256": "6fbca24543a10187d5900fd787ee2b15369e0fae661007d5bd9a6918e46cfb79",
    "r8BaselineEngineServiceSha256": "317c5bdbac3b09acdf6e4af37de182104978108c6561a47aa06963178cdca381",
    "debugApplicationId": "com.pipocket.pipoc.leadrecheck.debug",
}
(root/"evidence"/"BUILD-RESULT-R10.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(record, indent=2, ensure_ascii=False))
