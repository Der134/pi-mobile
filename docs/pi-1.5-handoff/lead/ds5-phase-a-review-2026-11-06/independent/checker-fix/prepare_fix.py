"""Create a narrow after-image and patch without changing sealed DS5 files."""
from pathlib import Path
import difflib

BASE = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16/scripts/verify_final_apk.py')
OUT = Path(__file__).resolve().parent
raw = BASE.read_bytes()
eol = '\r\n' if b'\r\n' in raw else '\n'
old = raw.decode('utf-8').replace('\r\n','\n')
new = old

def replace(before, after):
    global new
    assert new.count(before)==1, before
    new = new.replace(before, after)

replace('"""Final APK binding checker (design + executable). Verifies an APK\'s internal engine assets,\nlens assets, manifest identity, ABI, and signer certificate against a frozen source tree and\nexpected identity. Does not install or touch any device.',
        '"""Source/APK binding checker. Verifies an APK\'s engine and lens assets, key native\nlibraries, manifest identity, ABI, and signer certificate against a frozen source tree\nand expected identity. It checks two artifacts; it does not install or inspect a device.')
replace('--phase <label> --out <json> [--expect-asset-version <n>]',
        '--phase <label> --out <json> --expect-asset-version <n>')
replace('ASSET_NAMES = ["pi.tgz", "npm.tgz", "engine_manifest.json", "lens-assets.tgz"]',
        'ASSET_NAMES = ["pi.tgz", "npm.tgz", "engine_manifest.json", "lens-assets.tgz",\n               "lens-assets-manifest.json"]\nNATIVE_NAMES = ["libnode.so", "libbash.so", "libast_grep.so"]')
replace('ap.add_argument("--expect-cert-sha256", default=None)',
        'ap.add_argument("--expect-cert-sha256", required=True)')
replace('ap.add_argument("--expect-asset-version", type=int, default=None)',
        'ap.add_argument("--expect-asset-version", type=int, required=True)')
replace('badging_out = Path(badging["stdoutLog"]).read_text',
        'if badging["exit"] != 0:\n        problems.append("aapt badging failed")\n    result["badgingExit"] = badging["exit"]\n    badging_out = Path(badging["stdoutLog"]).read_text')
replace('if args.expect_cert_sha256 and args.expect_cert_sha256.lower() not in [h.lower() for h in cert_hashes]:',
        'if [h.lower() for h in cert_hashes] != [args.expect_cert_sha256.lower()]:')
replace('    asset_records = {}\n',
        '    asset_records = {}\n    native_records = {}\n')
replace('        names = z.namelist()\n',
        '        names = z.namelist()\n        if len(names) != len(set(names)):\n            problems.append("duplicate APK member names")\n')
replace('            src = (src_assets / name).read_bytes()\n',
        '            source = src_assets / name\n            if not source.is_file():\n                problems.append("missing source asset: " + name)\n                continue\n            src = source.read_bytes()\n')
replace('        result["internals"] = {"zipTest":',
        '        for name in NATIVE_NAMES:\n            member = "lib/arm64-v8a/" + name\n            if names.count(member) != 1:\n                problems.append("missing native member: " + member)\n                continue\n            source = app / "android/app/src/main/jniLibs/arm64-v8a" / name\n            if not source.is_file():\n                problems.append("missing source native: " + name)\n                continue\n            data = z.read(member)\n            src = source.read_bytes()\n            native_records[name] = {"inApkSha256": sha_bytes(data), "inApkBytes": len(data),\n                                    "sourceSha256": sha_bytes(src), "sourceBytes": len(src),\n                                    "sourceEqualsApk": data == src}\n            if data != src:\n                problems.append("native mismatch: " + name)\n        result["internals"] = {"zipTest":')
replace('"natives": natives, "assets": asset_records,',
        '"natives": natives, "assets": asset_records, "nativeBindings": native_records,')
replace('if args.expect_asset_version is not None and manifest_src.get("assetVersion") != args.expect_asset_version:',
        'if manifest_src.get("assetVersion") != args.expect_asset_version:')
replace('    result["threeWayBinding"] = {name: {"source": rec["sourceSha256"], "inApk": rec["inApkSha256"],\n                                        "equal": rec["sourceEqualsApk"]} for name, rec in asset_records.items()}',
        '    result["sourceApkBinding"] = {\n        group: {name: {"source": rec["sourceSha256"], "inApk": rec["inApkSha256"],\n                       "equal": rec["sourceEqualsApk"]} for name, rec in records.items()}\n        for group, records in (("assets", asset_records), ("nativeLibraries", native_records))\n    }')
(OUT/'verify_final_apk.py').write_bytes(new.replace('\n', eol).encode('utf-8'))
patch = ''.join(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),
                                   fromfile='a/scripts/verify_final_apk.py',tofile='b/scripts/verify_final_apk.py'))
(OUT/'verify-final-apk-bindings.patch').write_bytes(patch.encode('utf-8'))
print('prepared narrow after-image and patch')
