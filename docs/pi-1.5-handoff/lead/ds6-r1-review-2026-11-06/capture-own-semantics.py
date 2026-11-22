"""Read this new debug App's Dart semantics through one owned, temporary forward."""
import json
import os
import re
import subprocess
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

pkg = "com.pipocket.pipoc.leadinspect973396fcfbcb.debug"
adb = "D:/Android/sdk/platform-tools/adb.exe"
serial = "02888C1205441540"
folder = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]) / ("lead-semantics-" + uuid.uuid4().hex)
folder.mkdir()
records = []


def run(name, args):
    argv = [adb, "-s", serial, *args]
    result = subprocess.run(argv, capture_output=True, timeout=30)
    (folder / (name + ".stdout.txt")).write_bytes(result.stdout)
    (folder / (name + ".stderr.txt")).write_bytes(result.stderr)
    records.append({"name": name, "argv": argv, "exit": result.returncode})
    assert result.returncode == 0, (name, result.returncode)
    return result.stdout.decode("utf-8", errors="replace")


pid = run("pid", ["shell", "pidof", pkg]).strip()
assert re.fullmatch(r"\d+", pid)
log = run("own-log", ["logcat", "--pid=" + pid, "-d", "-t", "300"])
urls = re.findall(r"Dart VM service is listening on (http://127\.0\.0\.1:(\d+)/([^\s]+))", log)
assert urls, "no VM service URL found in this own PID's log"
_, remote_port, token = urls[-1]
local_port = run("create-own-forward", ["forward", "tcp:0", "tcp:" + remote_port]).strip()
assert local_port.isdigit()
record = {"package": pkg, "pid": pid, "folder": str(folder), "commands": records,
          "forward": {"local": "tcp:" + local_port, "remote": "tcp:" + remote_port},
          "scope": "debug semantics only; no VM business invocation"}
try:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def rpc(method, params=None):
        url = "http://127.0.0.1:" + local_port + "/" + token.rstrip("/") + "/" + method
        if params:
            url += "?" + urllib.parse.urlencode(params)
        with opener.open(url, timeout=15) as response:
            data = response.read()
        (folder / (method.replace("/", "_") + ".json")).write_bytes(data)
        payload = json.loads(data)
        assert "error" not in payload, payload
        return payload.get("result", payload)

    vm = rpc("getVM")
    isolates = [value for value in vm["isolates"] if value.get("name") == "main"]
    assert len(isolates) == 1
    isolate_id = isolates[0]["id"]
    isolate = rpc("getIsolate", {"isolateId": isolate_id})
    extension = "ext.flutter.debugDumpSemanticsTreeInTraversalOrder"
    assert extension in isolate.get("extensionRPCs", [])
    result = rpc(extension, {"isolateId": isolate_id})
    record["semantics"] = result
    record["pass"] = isinstance(result.get("data"), str) and "SemanticsNode" in result["data"]
finally:
    run("remove-own-forward", ["forward", "--remove", "tcp:" + local_port])
    record["forwardRemoved"] = True
    (folder / "RESULT.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"folder": str(folder), "semanticsCaptured": record.get("pass"), "chars": len(record.get("semantics", {}).get("data", "")), "forwardRemoved": True}))
