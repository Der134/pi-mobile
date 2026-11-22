"""Create a narrow recovery-plan correction without changing the sealed delivery."""
import difflib
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parents[1] / "deepseek-workers" / "DS5-after-lead16"


def main():
    assert Path(os.environ["TEMP"]).resolve() == Path("D:/PiAndroidTemp/temp").resolve()
    old = (SOURCE / "scripts/recovery_skeleton.py").read_bytes()
    text = old.decode("utf-8").replace("\r\n", "\n")
    changes = [
        ('    apks = sorted(RELEASES.glob("pipocket-v*-arm64-release.apk"))\n    latest = apks[-1] if apks else None',
         '    latest = RELEASES / "pipocket-v1.4.4-reviewed-arm64-release.apk"\n    if not latest.is_file():\n        latest = None'),
        ('        info = badging(latest, "current-release")',
         '        if sha_file(latest) != "ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7":\n            raise ValueError("pinned release APK hash mismatch")\n        info = badging(latest, "current-release")'),
        ('        if info.get("packageName") != "com.pipocket.pipoc":',
         '        if info["exit"] != 0 or sig["verifyExit"] != 0 or not sig["certSha256"]:\n            problems.append("release identity/signature query failed")\n        if info.get("packageName") != "com.pipocket.pipoc":'),
        ('        keyprops["contentNotRead"] = True',
         '        keyprops["hashedOnlyNotParsedPrintedOrCopied"] = True'),
        ('"note": "existence/hash only; passwords and key material not read or printed"',
         '"note": "existence/hash only; bytes read for SHA256; contents not parsed, printed or copied"'),
        ('        "installedBaselineEngineAssetVersion": 16,',
         '        "sourceBaselineEngineAssetVersion": 16,\n        "installedDeviceEngineAssetVersion": None,\n        "installedDeviceEvidence": "UNKNOWN: DS6 must read the actual target package identity and marker",'),
        ('            "rollbackPair": "current release APK with same certificate and lower versionCode",',
         '            "recoveryPair": "same package and certificate; recovery versionCode > candidate versionCode; recovery assetVersion > candidate assetVersion; approved known-good code/assets rebuilt with fresh version identities; never uninstall",'),
        ('"> %d for in-place upgrade" % mapping["currentReleaseVersionCode"]',
         '"> max(%d reference artifact, actual installed versionCode); allocate after device snapshot" % mapping["currentReleaseVersionCode"]'),
        ('            "failure swap: uninstall candidate, reinstall current release APK, relaunch, assert canary intact",',
         '            "failure recovery: install the approved higher-version same-certificate recovery APK in place, without uninstalling or clearing data",\n            "relaunch via the actual App entry; verify restored approved engine bytes plus unchanged synthetic config/session hashes and actual consumption",'),
        ('("sourcePubspec", "installedBaselineEngineAssetVersion", "provisionalPrecheckEngineAssetVersion")',
         '("sourcePubspec", "sourceBaselineEngineAssetVersion", "installedDeviceEngineAssetVersion", "provisionalPrecheckEngineAssetVersion")'),
    ]
    for before, after in changes:
        assert text.count(before) == 1, before
        text = text.replace(before, after)
    compile(text, "recovery_skeleton.py", "exec")
    target = ROOT / "files/scripts/recovery_skeleton.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    eol = "\r\n" if b"\r\n" in old else "\n"
    target.write_bytes(text.replace("\n", eol).encode("utf-8"))
    (target.parent / "ops.py").write_bytes((SOURCE / "scripts/ops.py").read_bytes())
    patch = "".join(difflib.unified_diff(old.decode("utf-8").splitlines(True), target.read_text(encoding="utf-8", newline="") .splitlines(True), fromfile="a/scripts/recovery_skeleton.py", tofile="b/scripts/recovery_skeleton.py"))
    patch_path = ROOT / "patches/recovery-plan.patch"
    patch_path.parent.mkdir(parents=True, exist_ok=True)
    patch_path.write_bytes(patch.encode("utf-8"))
    record = {"source": str(SOURCE / "scripts/recovery_skeleton.py"), "beforeSha256": hashlib.sha256(old).hexdigest(), "afterSha256": hashlib.sha256(target.read_bytes()).hexdigest(), "patchSha256": hashlib.sha256(patch_path.read_bytes()).hexdigest(), "scope": "host recovery plan only; no product bytes or device execution"}
    (ROOT / "CORRECTION-IDENTITIES.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
