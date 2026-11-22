"""Apply the delivered narrow patch and run its real host identity queries."""
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import uuid
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parents[1] / "deepseek-workers/DS5-after-lead16"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    task = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]) / ("lead-ds5-review-" + uuid.uuid4().hex)
    task.mkdir()
    scripts = task / "scripts"
    scripts.mkdir()
    for name in ("ops.py", "recovery_skeleton.py"):
        shutil.copyfile(SOURCE / "scripts" / name, scripts / name)
    results = {"taskRoot": str(task), "scope": "host plan correction; real APK identity queries, no device or signing-secret reads", "commands": []}
    for tail in (["apply", "--check", str(ROOT / "patches/recovery-plan.patch")], ["apply", str(ROOT / "patches/recovery-plan.patch")]):
        argv = ["git", "-c", "core.autocrlf=false", *tail]
        run = subprocess.run(argv, cwd=task, capture_output=True, text=True)
        results["commands"].append({"argv": argv, "exit": run.returncode, "stdout": run.stdout, "stderr": run.stderr})
        assert run.returncode == 0, results["commands"][-1]
    assert (scripts / "recovery_skeleton.py").read_bytes() == (ROOT / "files/scripts/recovery_skeleton.py").read_bytes()
    (task / "evidence").mkdir()
    shutil.copyfile(SOURCE / "checks/REPACK.json", task / "evidence/REPACK.json")
    app = task / "work/precheck/app"
    app.mkdir(parents=True)
    with zipfile.ZipFile(ROOT.parents[0] / "direct-closeout-2026-11-06/FINAL16/candidate-source.zip") as z:
        (app / "pubspec.yaml").write_bytes(z.read("app/pubspec.yaml"))
    sys.path.insert(0, str(scripts))
    spec = importlib.util.spec_from_file_location("corrected_recovery", scripts / "recovery_skeleton.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.PRECHECK_APK = SOURCE / "artifacts/pipocket-engine17-ds5precheck-debug.apk"
    # The plan does not require reading real signing materials to test its identity queries.
    module.RELEASE_KEYSTORE = task / "not-provided.keystore"
    module.REAL_KEYPROPS = task / "not-provided.properties"
    result_code = module.main()
    plan = json.loads((task / "evidence/RECOVERY-READINESS.json").read_text())
    mapping = plan["versionMapping"]
    assert result_code == 0 and plan["verdict"] == "READY-WITH-OPEN-ITEMS"
    assert mapping["sourceBaselineEngineAssetVersion"] == 16
    assert mapping["installedDeviceEngineAssetVersion"] is None
    assert "installedBaselineEngineAssetVersion" not in mapping
    assert "lower versionCode" not in json.dumps(plan)
    steps = plan["preservationCanary"]["plannedSwapTest"]
    assert not any("uninstall candidate" in step for step in steps)
    assert "recovery versionCode > candidate versionCode" in mapping["formalCandidateRequirement"]["recoveryPair"]
    assert "recovery assetVersion > candidate assetVersion" in mapping["formalCandidateRequirement"]["recoveryPair"]
    assert plan["preservationCanary"]["notExecuted"] is True
    assert plan["deviceOperations"].startswith("none")
    for key in ("finalFormalApkPresent", "finalRecoveryPairAssembled", "deviceSwapExecuted"):
        assert plan["readiness"][key] is False
    assert plan["currentRelease"]["signature"]["verifyExit"] == 0
    assert plan["precheckApk"]["signature"]["verifyExit"] == 0
    # A different explicitly pinned release is refused before any identity subprocess starts.
    fake_release = task / "negative-release"
    fake_release.mkdir()
    (fake_release / "pipocket-v1.4.4-reviewed-arm64-release.apk").write_bytes(b"not the pinned release")
    module.RELEASES = fake_release
    try:
        module.main()
    except ValueError as exc:
        assert str(exc) == "pinned release APK hash mismatch"
        results["wrongReleaseRejected"] = True
    else:
        raise AssertionError("changed release was accepted")
    results.update({"patchApplyAndPostImage": True, "actualPlanChecks": True, "realSigningMaterialsRead": False, "deviceCommands": 0, "productsChanged": 0})
    checks = ROOT / "checks"
    checks.mkdir(exist_ok=True)
    shutil.copyfile(task / "evidence/RECOVERY-READINESS.json", checks / "CORRECTED-RECOVERY-READINESS.json")
    shutil.copytree(task / "evidence/logs", ROOT / "logs/correction", dirs_exist_ok=True)
    shutil.copyfile(task / "OPERATIONS.jsonl", checks / "CORRECTION-OPERATIONS.jsonl")
    results["afterSha256"] = digest(scripts / "recovery_skeleton.py")
    # Remove only the absolute, newly created task path after durable evidence exists.
    assert task.resolve().parent == Path("D:/PiAndroidTemp/workspaces").resolve()
    assert not task.is_symlink()
    count = len([p for p in task.rglob("*") if p.is_file()])
    size = sum(p.stat().st_size for p in task.rglob("*") if p.is_file())
    shutil.rmtree(task)
    results["cleanup"] = {"path": str(task), "logicalFiles": count, "logicalBytes": size, "absent": not task.exists(), "method": "Python native shutil.rmtree, same shell/process, exact verified own path"}
    assert not task.exists()
    results["pass"] = True
    (checks / "SMALL-FIX-VERIFY.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False))


if __name__ == "__main__":
    main()
