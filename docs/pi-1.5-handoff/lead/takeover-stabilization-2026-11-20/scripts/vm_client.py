import argparse
import hashlib
import ipaddress
import json
import time
import traceback
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import websocket

PKG = "com.pipocket.pipoc.debug"
FILES = f"/data/user/0/{PKG}/files"
ENGINE_ARGS = f"{FILES}/engine_args.json"
PROBE_TS = f"{FILES}/pihome/extensions/probe-ui-dialogs.ts"
PROBE_LOG = f"{FILES}/probe-ui-dialogs.log"
CANARY = f"{FILES}/probe-vm-canary"
STATUS_NAMES = ["stopped", "starting", "running", "stopping", "crashed"]


def dart_string(value):
    return json.dumps(value, ensure_ascii=False).replace("$", "\\$")


def dart_list(values):
    return "[" + ", ".join(dart_string(v) for v in values) + "]"


def dart_nullable(value):
    return "null" if value is None else dart_string(value)


class RawRpcLog:
    def __init__(self, path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, direction, raw):
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"at": time.time(), "direction": direction, "raw": raw}, ensure_ascii=False) + "\n")


class VM:
    def __init__(self, uri_file, log_path):
        self.raw = RawRpcLog(log_path)
        self.counter = 0
        uri = self.read_loopback_uri(Path(uri_file))
        self.uri = uri
        self.ws = websocket.create_connection(uri, timeout=30)
        self.isolate = None
        self.engine_lib = None
        self.settings_lib = None
        self.service = None
        self.isolates = {}
        self.identity = self.locate()

    @staticmethod
    def read_loopback_uri(path):
        text = path.read_text(encoding="utf-8-sig").strip()
        try:
            decoded = json.loads(text)
            if isinstance(decoded, dict):
                text = decoded.get("uri") or decoded.get("vmServiceUri") or text
        except json.JSONDecodeError:
            pass
        uri = text.splitlines()[-1].strip()
        parts = urlsplit(uri)
        if parts.scheme not in ("http", "ws"):
            raise RuntimeError(f"VM URI scheme rejected: {parts.scheme}")
        if parts.username or parts.password:
            raise RuntimeError("VM URI credentials rejected")
        host = parts.hostname
        if host != "localhost":
            try:
                if not ipaddress.ip_address(host).is_loopback:
                    raise RuntimeError(f"VM URI host rejected: {host}")
            except ValueError:
                raise RuntimeError(f"VM URI host rejected: {host}")
        if parts.port is None:
            raise RuntimeError("VM URI port missing")
        ws_path = parts.path.rstrip("/") + "/ws"
        return urlunsplit(("ws", parts.netloc, ws_path, parts.query, ""))

    def rpc(self, method, params=None):
        self.counter += 1
        request = {"jsonrpc": "2.0", "id": self.counter, "method": method, "params": params or {}}
        raw_request = json.dumps(request, ensure_ascii=False)
        self.raw.write("send", raw_request)
        self.ws.send(raw_request)
        while True:
            raw_response = self.ws.recv()
            self.raw.write("recv", raw_response)
            response = json.loads(raw_response)
            if response.get("id") != self.counter:
                continue
            if "error" in response:
                raise RuntimeError(f"{method}: {json.dumps(response['error'], ensure_ascii=False)}")
            return response["result"]

    def get(self, object_id):
        return self.rpc("getObject", {"isolateId": self.isolate, "objectId": object_id})

    def fields(self, object_id):
        obj = self.get(object_id)
        return {field["decl"]["name"].split("@")[0]: field["value"] for field in obj.get("fields", [])}

    def locate(self):
        vm = self.rpc("getVM")
        matches = []
        for isolate_ref in vm.get("isolates", []):
            isolate_id = isolate_ref["id"]
            isolate = self.rpc("getIsolate", {"isolateId": isolate_id})
            self.isolates[isolate_id] = isolate
            for lib in isolate.get("libraries", []):
                if lib.get("uri") == "package:pipocket/engine_service.dart":
                    matches.append((isolate_id, isolate_ref.get("name"), lib))
        if len(matches) != 1:
            raise RuntimeError(f"current package engine_service isolate count={len(matches)}")
        self.isolate, isolate_name, engine = matches[0]
        self.engine_lib = engine["id"]
        for lib in self.isolates[self.isolate].get("libraries", []):
            if lib.get("uri") == "package:pipocket/settings_manager.dart":
                self.settings_lib = lib["id"]
        if not self.settings_lib:
            raise RuntimeError("settings_manager.dart library not found in target isolate")
        library = self.get(self.engine_lib)
        classes = [c for c in library.get("classes", []) if c.get("name") == "EngineService"]
        if len(classes) != 1:
            raise RuntimeError(f"EngineService class count={len(classes)}")
        instance = self.rpc("invoke", {"isolateId": self.isolate, "targetId": classes[0]["id"],
                                      "selector": "get:instance", "argumentIds": []})
        self.service = self.require_id(instance, "EngineService.instance")
        return {"uri": self.uri, "isolateId": self.isolate, "isolateName": isolate_name,
                "engineLibrary": engine["uri"], "engineLibraryId": self.engine_lib,
                "settingsLibraryId": self.settings_lib, "serviceId": self.service}

    @staticmethod
    def require_id(ref, label):
        if not isinstance(ref, dict) or not ref.get("id"):
            raise RuntimeError(f"{label} did not return an object id: {json.dumps(ref, ensure_ascii=False)}")
        if ref.get("kind") == "Error":
            raise RuntimeError(f"{label}: {json.dumps(ref, ensure_ascii=False)}")
        return ref["id"]

    def evaluate(self, expression, target=None):
        result = self.rpc("evaluate", {"isolateId": self.isolate, "targetId": target or self.engine_lib,
                                      "expression": expression, "disableBreakpoints": True})
        if result.get("kind") == "Error" or result.get("type") in ("Error", "@Error"):
            raise RuntimeError(f"evaluate failed: {json.dumps(result, ensure_ascii=False)}")
        return result

    def invoke_service(self, selector):
        result = self.rpc("invoke", {"isolateId": self.isolate, "targetId": self.service,
                                    "selector": selector, "argumentIds": []})
        if result.get("kind") == "Error" or result.get("type") in ("Error", "@Error"):
            raise RuntimeError(f"{selector} failed: {json.dumps(result, ensure_ascii=False)}")
        return result

    def scalar(self, ref):
        if ref is None:
            return None
        kind = ref.get("kind")
        if kind == "Null":
            return None
        if kind == "Bool":
            return ref.get("valueAsString") == "true"
        if kind == "Int":
            value = ref.get("valueAsString")
            return int(value) if value is not None else None
        if kind == "String":
            return ref.get("valueAsString")
        class_name = (ref.get("class") or {}).get("name")
        if class_name == "EngineStatus":
            fields = self.fields(ref["id"])
            index = fields.get("index") or fields.get("_index")
            raw = index.get("valueAsString") if index else None
            if raw is None:
                return "?"
            number = int(raw)
            return STATUS_NAMES[number] if 0 <= number < len(STATUS_NAMES) else f"?{number}"
        return class_name or kind

    @staticmethod
    def length(ref):
        value = ref.get("length")
        if value is None and ref.get("id"):
            value = ref.get("valueAsString")
        return int(value or 0)

    def notifier_value(self, ref):
        return self.scalar(self.fields(ref["id"])["_value"])

    def state(self):
        fields = self.fields(self.service)
        current_ref = fields["_current"]
        current = None
        if current_ref.get("kind") != "Null":
            generation = self.fields(current_ref["id"])
            current = {}
            for key in ("exitSeen", "exitCode", "cleanupRunning", "cleanupFailed", "acceptingRpc", "generationId"):
                if key in generation:
                    current[key] = self.scalar(generation[key])
        return {
            "status": self.notifier_value(fields["status"]),
            "cleanupError": self.notifier_value(fields["cleanupError"]),
            "lastError": self.notifier_value(fields["lastError"]),
            "foregroundError": self.notifier_value(fields["foregroundError"]),
            "markerError": self.notifier_value(fields["markerError"]),
            "current": current,
            "preparations": self.length(fields["_preparations"]),
            "spawns": self.length(fields["_spawns"]),
            "orphans": self.length(fields["_orphans"]),
            "stoppingActive": fields["_stopping"].get("kind") != "Null",
            "attemptActive": fields["_attempt"].get("kind") != "Null",
            "canStart": self.scalar(self.invoke_service("get:canStart")),
        }

    @staticmethod
    def clean_stopped(state):
        return (state["status"] == "stopped" and state["cleanupError"] is None and
                state["current"] is None and state["preparations"] == 0 and
                state["spawns"] == 0 and state["orphans"] == 0 and state["canStart"] is True)

    def wait_for(self, predicate, timeout=15, interval=0.05):
        samples = []
        deadline = time.monotonic() + timeout
        while True:
            state = self.state()
            samples.append({"at": time.time(), "state": state})
            if predicate(state):
                return state, samples
            if state.get("cleanupError") is not None:
                raise RuntimeError("cleanupError while waiting: " + json.dumps(state, ensure_ascii=False))
            if time.monotonic() >= deadline:
                raise TimeoutError("state wait timeout: " + json.dumps(state, ensure_ascii=False))
            time.sleep(interval)

    def start_and_wait(self, timeout=20):
        invoked = self.invoke_service("start")
        state, samples = self.wait_for(lambda s: s["status"] == "running", timeout=timeout)
        return {"invoke": invoked, "running": state, "samples": samples}

    def stop_and_wait(self, timeout=8):
        invoked = self.invoke_service("stop")
        state, samples = self.wait_for(self.clean_stopped, timeout=timeout)
        return {"invoke": invoked, "final": state, "samples": samples}

    def config_expression(self):
        return f"""(() {{
  final f = File({dart_string(ENGINE_ARGS)});
  final j = f.existsSync() ? (jsonDecode(f.readAsStringSync()) as Map<String, dynamic>) : <String, dynamic>{{}};
  final env = (j['env'] as Map?) ?? const {{}};
  final extensions = ((j['extensions'] as List?) ?? const []).map((e) => e.toString()).toList();
  return jsonEncode({{
    'extensions': extensions,
    'probeLogPresent': env.containsKey('PROBE_LOG'),
    'probeLog': env['PROBE_LOG'],
    'probeTsExists': File({dart_string(PROBE_TS)}).existsSync(),
    'probeLogFileExists': File({dart_string(PROBE_LOG)}).existsSync(),
    'canaryExists': File({dart_string(CANARY)}).existsSync()
  }});
}})()"""

    def read_config(self):
        raw = self.scalar(self.evaluate(self.config_expression()))
        return json.loads(raw)

    def wait_config(self, predicate, timeout=5):
        deadline = time.monotonic() + timeout
        latest = None
        while time.monotonic() < deadline:
            latest = self.read_config()
            if predicate(latest):
                return latest
            time.sleep(0.05)
        raise TimeoutError("config wait timeout: " + json.dumps(latest, ensure_ascii=False))

    def set_extensions(self, paths):
        result = self.evaluate(f"SettingsManager.instance.setEngineExtensions({dart_list(paths)})", self.settings_lib)
        verified = self.wait_config(lambda c: c["extensions"] == paths)
        return {"invoke": result, "verified": verified}

    def set_probe_env(self, value):
        result = self.evaluate(f"SettingsManager.instance.setEngineEnv('PROBE_LOG', {dart_nullable(value)})", self.settings_lib)
        def matches(c):
            if value is None:
                return not c["probeLogPresent"]
            return c["probeLogPresent"] and c["probeLog"] == value
        verified = self.wait_config(matches)
        return {"invoke": result, "verified": verified}

    def read_probe_log(self):
        expression = f"(File({dart_string(PROBE_LOG)}).existsSync() ? File({dart_string(PROBE_LOG)}).readAsStringSync() : null)"
        return self.scalar(self.evaluate(expression))

    def close(self):
        self.ws.close()


def scenario_r10(vm, delay, out_dir):
    label = f"r10-{str(delay).replace('.', '_')}"
    data = {"delaySeconds": delay, "before": vm.state()}
    path = out_dir / f"{label}-scenario.json"
    try:
        if not vm.clean_stopped(data["before"]):
            raise RuntimeError("scenario baseline not clean: " + json.dumps(data["before"], ensure_ascii=False))
        started = time.monotonic()
        data["startInvoke"] = vm.invoke_service("start")
        samples = []
        while True:
            state = vm.state()
            elapsed = time.monotonic() - started
            samples.append({"elapsedSeconds": elapsed, "state": state})
            if elapsed >= delay:
                break
            time.sleep(min(0.02, max(0, delay - elapsed)))
        data["samplesBeforeStop"] = samples
        data["preStop"] = samples[-1]["state"]
        data["startingObserved"] = any(s["state"]["status"] == "starting" for s in samples)
        data["preparationsObserved"] = any(s["state"]["preparations"] > 0 for s in samples)
        data["stop"] = vm.stop_and_wait()
        data["raceObserved"] = data["preStop"]["status"] == "starting" and data["preStop"]["preparations"] > 0
        data["success"] = vm.clean_stopped(data["stop"]["final"])
        return data
    finally:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def cmd_canary(vm, args, out_dir):
    steps = []
    exists_before = vm.evaluate(f"File({dart_string(CANARY)}).existsSync()")
    steps.append({"op": "existsBefore", "raw": exists_before})
    if vm.scalar(exists_before) is not False:
        raise RuntimeError("canary already exists; refusing to overwrite")
    steps.append({"op": "write", "raw": vm.evaluate(f"File({dart_string(CANARY)}).writeAsStringSync('probe-vm-canary')")})
    read = vm.evaluate(f"File({dart_string(CANARY)}).readAsStringSync()")
    steps.append({"op": "read", "raw": read})
    if vm.scalar(read) != "probe-vm-canary":
        raise RuntimeError("canary readback mismatch")
    steps.append({"op": "delete", "raw": vm.evaluate(f"File({dart_string(CANARY)}).deleteSync()")})
    exists_after = vm.evaluate(f"File({dart_string(CANARY)}).existsSync()")
    steps.append({"op": "existsAfter", "raw": exists_after})
    if vm.scalar(exists_after) is not False:
        raise RuntimeError("canary still exists")
    return {"success": True, "identity": vm.identity, "path": CANARY, "steps": steps}


def cmd_state(vm, args, out_dir):
    return {"success": True, "identity": vm.identity, "state": vm.state(), "config": vm.read_config()}


def cmd_r10(vm, args, out_dir):
    scenarios = [scenario_r10(vm, delay, out_dir) for delay in (0.15, 0.3, 0.6)]
    return {"success": all(s["success"] and s["raceObserved"] for s in scenarios),
            "cleanupHealthy": all(s["success"] for s in scenarios), "scenarios": scenarios}


def cmd_r9(vm, args, out_dir):
    if not vm.clean_stopped(vm.state()):
        raise RuntimeError("R9 baseline not clean")
    first_start = vm.start_and_wait()
    first_stop = vm.stop_and_wait()
    second_start = vm.start_and_wait()
    old_generation = second_start["running"]["current"]["generationId"]
    restart_invoke = vm.invoke_service("restart")
    restarted, restart_samples = vm.wait_for(
        lambda s: s["status"] == "running" and s["current"] is not None and
                  s["current"].get("generationId", old_generation) > old_generation, timeout=25)
    final_stop = vm.stop_and_wait()
    return {"success": vm.clean_stopped(final_stop["final"]),
            "firstStart": first_start, "firstStop": first_stop, "secondStart": second_start,
            "restart": {"invoke": restart_invoke, "oldGeneration": old_generation,
                        "running": restarted, "samples": restart_samples},
            "finalStop": final_stop}


def cmd_r12_configure(vm, args, out_dir):
    baseline = vm.state()
    if not vm.clean_stopped(baseline):
        raise RuntimeError("R12 baseline is not cleanly stopped")
    original = vm.read_config()
    if original["probeTsExists"] or original["probeLogFileExists"]:
        raise RuntimeError("probe files already exist; refusing to overwrite: " + json.dumps(original))
    if original["probeLogPresent"] and not isinstance(original["probeLog"], str):
        raise RuntimeError("existing PROBE_LOG is not a restorable string")
    if PROBE_TS in original["extensions"]:
        raise RuntimeError("probe extension is already registered")
    snapshot = out_dir / "r12-original-config.json"
    snapshot.write_text(json.dumps(original, ensure_ascii=False, indent=2), encoding="utf-8")
    source = Path(args.ts).read_text(encoding="utf-8")
    deployed = vm.evaluate(f"""(() {{
  Directory({dart_string(PROBE_TS.rsplit('/', 1)[0])}).createSync(recursive: true);
  File({dart_string(PROBE_TS)}).writeAsStringSync({dart_string(source)});
  return File({dart_string(PROBE_TS)}).readAsStringSync();
}})()""")
    if vm.scalar(deployed) != source:
        raise RuntimeError("probe TS readback mismatch")
    expected_extensions = [*original["extensions"], PROBE_TS]
    extensions = vm.set_extensions(expected_extensions)
    env = vm.set_probe_env(PROBE_LOG)
    configured = vm.read_config()
    started = vm.start_and_wait(timeout=25)
    deadline = time.monotonic() + 20
    probe_text = None
    while time.monotonic() < deadline:
        probe_text = vm.read_probe_log()
        if probe_text and '"ev":"loaded"' in probe_text:
            break
        if vm.state()["status"] != "running":
            raise RuntimeError("engine left running while waiting for probe load")
        time.sleep(0.1)
    if not probe_text or '"ev":"loaded"' not in probe_text:
        raise RuntimeError("probe loaded event not observed")
    (out_dir / "r12-probe-loaded.log").write_text(probe_text, encoding="utf-8")
    return {"success": True, "originalConfig": str(snapshot), "expectedExtensions": expected_extensions,
            "sourceSha256": hashlib.sha256(source.encode()).hexdigest(), "deployed": deployed,
            "extensions": extensions, "env": env, "configured": configured,
            "started": started, "probeLoadedLog": str(out_dir / "r12-probe-loaded.log")}


def cmd_probe_log(vm, args, out_dir):
    text = vm.read_probe_log()
    if text is None:
        raise RuntimeError("probe log does not exist")
    path = out_dir / f"{args.label}-probe-ui-dialogs.log"
    path.write_text(text, encoding="utf-8")
    records = [json.loads(line) for line in text.splitlines() if line.strip()]
    return {"success": True, "path": str(path), "records": records, "state": vm.state()}


def cmd_start(vm, args, out_dir):
    started = vm.start_and_wait(timeout=25)
    return {"success": True, "started": started}


def cmd_stop(vm, args, out_dir):
    stopped = vm.stop_and_wait()
    return {"success": True, "stopped": stopped}


def cmd_cleanup(vm, args, out_dir):
    snapshot_path = out_dir / "r12-original-config.json"
    if not snapshot_path.exists():
        raise RuntimeError("R12 original config snapshot missing")
    original = json.loads(snapshot_path.read_text(encoding="utf-8"))
    errors = []
    before = vm.state()
    stopped = None
    try:
        stopped = vm.stop_and_wait()
    except Exception as error:
        errors.append({"stage": "stop", "error": str(error), "traceback": traceback.format_exc()})
    probe_text = vm.read_probe_log()
    if probe_text is not None:
        (out_dir / "r12-final-probe-ui-dialogs.log").write_text(probe_text, encoding="utf-8")
    restored_extensions = None
    restored_env = None
    try:
        restored_extensions = vm.set_extensions(original["extensions"])
    except Exception as error:
        errors.append({"stage": "restoreExtensions", "error": str(error), "traceback": traceback.format_exc()})
    try:
        restored_env = vm.set_probe_env(original["probeLog"] if original["probeLogPresent"] else None)
    except Exception as error:
        errors.append({"stage": "restoreEnv", "error": str(error), "traceback": traceback.format_exc()})
    deleted = vm.evaluate(f"""(() {{
  for (final path in [{dart_list([PROBE_TS, PROBE_LOG, CANARY])[1:-1]}]) {{
    final f = File(path);
    if (f.existsSync()) f.deleteSync();
  }}
  return jsonEncode({{
    'probeTsExists': File({dart_string(PROBE_TS)}).existsSync(),
    'probeLogFileExists': File({dart_string(PROBE_LOG)}).existsSync(),
    'canaryExists': File({dart_string(CANARY)}).existsSync()
  }});
}})()""")
    deleted_state = json.loads(vm.scalar(deleted))
    final_config = vm.read_config()
    final_state = vm.state()
    config_ok = (final_config["extensions"] == original["extensions"] and
                 final_config["probeLogPresent"] == original["probeLogPresent"] and
                 final_config["probeLog"] == original["probeLog"] and
                 PROBE_TS not in final_config["extensions"])
    files_ok = not any(deleted_state.values()) and not final_config["probeTsExists"] and not final_config["probeLogFileExists"] and not final_config["canaryExists"]
    success = not errors and config_ok and files_ok and vm.clean_stopped(final_state)
    return {"success": success, "before": before, "stopped": stopped,
            "restoredExtensions": restored_extensions, "restoredEnv": restored_env,
            "deletedRaw": deleted, "deletedState": deleted_state,
            "finalConfig": final_config, "originalConfig": original,
            "configOk": config_ok, "filesOk": files_ok, "finalState": final_state,
            "errors": errors}


COMMANDS = {
    "canary": cmd_canary,
    "state": cmd_state,
    "r10": cmd_r10,
    "r9": cmd_r9,
    "r12-configure": cmd_r12_configure,
    "probe-log": cmd_probe_log,
    "start": cmd_start,
    "stop": cmd_stop,
    "cleanup": cmd_cleanup,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=sorted(COMMANDS))
    parser.add_argument("--uri-file", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--ts")
    args = parser.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    result_path = out_dir / f"{args.label}-result.json"
    error_path = out_dir / f"{args.label}-error.json"
    vm = None
    try:
        vm = VM(args.uri_file, out_dir / f"{args.label}-rpc.jsonl")
        result = COMMANDS[args.command](vm, args, out_dir)
        result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if result.get("success") is False:
            raise SystemExit(2)
    except SystemExit:
        raise
    except Exception as error:
        error_path.write_text(json.dumps({"command": args.command, "error": str(error),
                                          "traceback": traceback.format_exc()}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"error": str(error), "traceback": traceback.format_exc()}, ensure_ascii=False, indent=2))
        raise
    finally:
        if vm is not None:
            vm.close()


if __name__ == "__main__":
    main()
