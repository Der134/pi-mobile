"""DS3 correlation runner: real Node CLI -> stdout frames -> EngineService ->
SessionManager -> ChatReducer, with layer timestamps and tool joins.

Derived from lead/C3-R4-latest-review/pipeline/run_pipeline.py (read-only source);
paths and outputs are this worker's own.  No device, no user credentials, no paid calls.
"""
import hashlib, json, os, subprocess, sys, time, tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
DELIV = OUT.parent
PROJECT = Path(r"F:/workspace/pi-mobile")
HANDOFF = PROJECT / "docs/pi-1.5-handoff"
WORK_ROOT = Path(sys.argv[1])
WORK = Path(tempfile.mkdtemp(prefix="corr-", dir=str(WORK_ROOT)))
APP = WORK_ROOT / "src/app"
CLI = WORK_ROOT / "engine/pi-apk/dist/cli.js"
FIXTURE = HANDOFF / "C3-R4/final/device-fixture/faux-server.mjs"
PROBE = HANDOFF / "C3-R3/c1-device-fixture-slow/probe-c1-r2.ts"
IMAGE = PROBE.parent / "image.png"
NODE = "D:/Programs/nodejs/node.exe"
FLUTTER = "F:/flutter-sdk/bin/flutter.bat"
RESULT = DELIV / "checks/correlation/CORRELATION-RESULT.json"

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def save(name, obj):
    (DELIV / "checks/correlation").mkdir(parents=True, exist_ok=True)
    (DELIV / "checks/correlation" / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")

def main():
    for path in [APP / "lib/engine_service.dart", APP / "lib/session_manager.dart", APP / "lib/chat_reducer.dart",
                 FIXTURE, PROBE, IMAGE, CLI]:
        assert path.is_file(), str(path)
    expected = {
        "lib/engine_service.dart": "2a6bb92d408d1debe894705a12fe651643655287fdd7b17c703ffb3710dd2317",
        "lib/session_manager.dart": "95ea1aae2375d8fe847ed9774141b3235b4aee7a6ec51ff6394aa8d6688b5723",
        "lib/chat_reducer.dart": "c0c09b1ffd3c8eceb65fa876311297aa0b3bce5791703598eaec788ce1ed59fa",
    }
    source_hashes = {name: sha(APP / name) for name in expected}
    assert source_hashes == expected, source_hashes
    save("SOURCE-STABILITY.json", {"sourceHashes": source_hashes, "expected": expected, "match": True})

    env = {k: v for k, v in os.environ.items() if not any(s in k.upper() for s in ["API_KEY", "TOKEN", "SECRET", "CREDENTIAL"])}
    server_report = DELIV / "checks/correlation/SERVER-METADATA.json"
    logdir = WORK / "server-log"
    server = subprocess.Popen([NODE, str(OUT / "safe_fixture_server.mjs"), str(FIXTURE), str(logdir), str(server_report)],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    try:
        ready = json.loads(server.stdout.readline().decode("utf8"))
        assert ready["ready"]
        port = ready["port"]
        extension = WORK / "probe-c1-r2.ts"
        text = PROBE.read_text(encoding="utf8")
        assert text.count("127.0.0.1:18765") == 1
        extension.write_text(text.replace("127.0.0.1:18765", "127.0.0.1:%d" % port), encoding="utf8")
        test = WORK / "correlation_test.dart"
        template = (OUT / "correlation_test.template.dart").read_text(encoding="utf8")
        test.write_text(template.replace("__APP_URI__", APP.as_uri()), encoding="utf8")
        config = {"node": NODE, "cli": str(CLI), "extension": str(extension), "image": str(IMAGE),
                  "support": str(WORK / "support"), "workspace": str(WORK / "workspace"),
                  "result": str(RESULT), "sourceHashes": source_hashes}
        config_path = WORK / "config.json"
        config_path.write_text(json.dumps(config), encoding="utf8")
        env["C3_PIPELINE_CONFIG"] = str(config_path)
        RESULT.parent.mkdir(parents=True, exist_ok=True)
        started = time.monotonic()
        args = [FLUTTER, "test", "--no-pub", str(test), "--reporter", "expanded"]
        result = subprocess.run(args, cwd=str(APP), env=env, capture_output=True, timeout=300)
        (DELIV / "checks/correlation").mkdir(parents=True, exist_ok=True)
        (DELIV / "checks/correlation/test.stdout.log").write_bytes(result.stdout)
        (DELIV / "checks/correlation/test.stderr.log").write_bytes(result.stderr)
        save("COMMAND.json", {"argv": args, "cwd": str(APP), "exit": result.returncode,
                              "elapsedSeconds": round(time.monotonic() - started, 3)})
        print("flutter correlation exit=%s" % result.returncode)
        if result.returncode:
            print(result.stdout.decode("utf8", "replace")[-4000:])
            return 1
    finally:
        if server.poll() is None:
            server.stdin.write(b"stop\n")
            server.stdin.flush()
        stdout, stderr = server.communicate(timeout=20)
        (DELIV / "checks/correlation/server.stdout.log").write_bytes(stdout)
        (DELIV / "checks/correlation/server.stderr.log").write_bytes(stderr)
    metadata = json.loads(server_report.read_text(encoding="utf8"))
    report = json.loads(RESULT.read_text(encoding="utf8"))
    checks = {
        "serverRequests2": len(metadata["requests"]) == 2,
        "serverFollowupSequence": [r["followup"] for r in metadata["requests"]] == [False, True],
        "c1ToolDeclared": all(r["c1ToolDeclared"] for r in metadata["requests"]),
        "followupToolIds3": len(metadata["requests"][-1]["toolIds"]) == 3,
        "settledReached": report.get("settledReached") is True,
        "toolJoin3": len(report.get("toolJoin", [])) == 3,
        "stdoutFramesPositive": report["wire"]["frames"] > 0,
        "engineToolEndsOrdered": [r["recvUs"] for r in report.get("engineEventRows", []) if r["type"] == "tool_execution_end"]
                                  == sorted(r["recvUs"] for r in report.get("engineEventRows", []) if r["type"] == "tool_execution_end"),
        "reducerFinalCards": all(c["finalMarkerPresent"] and not c["running"] for c in report.get("cards", [])),
        "consumerErrorsEmpty": report.get("consumerErrors") == [],
    }
    summary = {"serverMetadata": metadata, "checks": checks, "allChecksPass": all(checks.values()),
               "correlationResult": str(RESULT)}
    save("CORRELATION-SUMMARY.json", summary)
    print(json.dumps({"allChecksPass": summary["allChecksPass"], "checks": checks,
                      "wire": report["wire"], "elapsedMs": report.get("elapsedMilliseconds"),
                      "toolJoin": [{"id": j["toolCallId"],
                                    "frame": j["rpcStdoutFrame"]["frame"] if j["rpcStdoutFrame"] else None,
                                    "frameTUs": j["rpcStdoutFrame"]["tUs"] if j["rpcStdoutFrame"] else None,
                                    "engineRecvUs": j["engineToolEnd"]["recvUs"] if j["engineToolEnd"] else None,
                                    "reduceUs": j["engineToolEnd"]["reduceUs"] if j["engineToolEnd"] else None} for j in report.get("toolJoin", [])]},
                     ensure_ascii=False))
    return 0 if summary["allChecksPass"] else 1

if __name__ == "__main__":
    sys.exit(main())
