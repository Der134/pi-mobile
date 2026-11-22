"""Read the App's own session JSONL through adb run-as (READ-ONLY).

Current-session identity rule (DS3-R2): listing by newest file is forbidden.
A session file becomes *bound* to this run only when a send changes exactly one
file relative to an exact pre-send snapshot (bytes appended, or one new file
appearing), or when the run already holds a binding and that exact path is
re-read.  The active branch is the parent chain from the last entry in the file
(pi SessionManager._loadEntries sets leafId to the last entry), so a
model_change on another branch can never feed the current model.

Session file shape (archived, C3-R4/final-v2/phone-interrupt/session-0.jsonl):
  {"type":"session", version, id, timestamp, cwd}
  {"type":"model_change", id, parentId, timestamp, provider, modelId}
  {"type":"thinking_level_change", id, parentId, timestamp, thinkingLevel}
  {"type":"message", id, parentId, timestamp, message:{role,...}}
User message timestamps are integer epoch milliseconds inside message.timestamp
(the leader fix is preserved: int is accepted, bool is rejected, ISO still works).
Any additional shape is rejected, never guessed.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import re

SESSION_ROOT = "files/pihome/sessions"
CAT_CMD = ["exec-out", "run-as", "{pkg}", "cat", "{path}"]
SAFE_PATH = re.compile(r"^files/pihome/sessions/[A-Za-z0-9._/%-]+\.jsonl$")


class SessionProbeError(RuntimeError):
    pass


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(
        timespec="milliseconds")


def parse_focus_package(text: str):
    """Deprecated shim kept for callers that imported it from here; see layout.parse_current_focus."""
    from .layout import parse_current_focus
    return parse_current_focus(text)


class SessionProbe:
    def __init__(self, run_adb, package: str):
        self.run_adb = run_adb  # (name, argv_tail, timeout) -> RunResult
        self.package = package
        self.history = []

    # ------------------------------------------------------------------ plumbing
    def _run(self, name, tail, timeout=60):
        argv = [str(part).replace("{pkg}", self.package) for part in tail]
        res = self.run_adb(name, argv, timeout)
        return res

    @staticmethod
    def _ts_ms(value):
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        if not isinstance(value, str) or not value:
            return None
        try:
            if value.endswith("Z"):
                dt = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
            else:
                dt = datetime.datetime.fromisoformat(value)
            return int(dt.timestamp() * 1000)
        except Exception:  # noqa: BLE001 - unparsable timestamp is reported as None
            return None

    # ------------------------------------------------------------------ file access
    @staticmethod
    def assert_safe_path(path):
        path = str(path or "")
        if ".." in path.split("/") or not SAFE_PATH.match(path):
            raise SessionProbeError("refusing unsafe session path: %r" % path)
        return path

    def read(self, path) -> bytes:
        self.assert_safe_path(path)
        tail = [str(part).replace("{pkg}", self.package).replace("{path}", path)
                for part in CAT_CMD]
        res = self._run("session-cat", tail)
        if res.exit != 0:
            raise SessionProbeError("session cat failed for %s: exit=%s" % (path, res.exit))
        return res.stdout

    def current_state(self, nonce: str) -> dict:
        """Read a response to this run's debug-only local /probe-state command."""
        result = self._run("current-state", ["exec-out", "run-as", "{pkg}", "cat",
                                             "files/ds6-current-state.json"])
        if result.exit != 0:
            raise SessionProbeError("current-state response is not available")
        try:
            state = json.loads(result.stdout)
        except (ValueError, TypeError):
            raise SessionProbeError("current-state response is not JSON")
        if not isinstance(state, dict) or type(state.get("schemaVersion")) is not int or state["schemaVersion"] != 1:
            raise SessionProbeError("current-state schema is unsupported")
        if state.get("requestNonce") != nonce:
            raise SessionProbeError("current-state response belongs to another request")
        if state.get("ok") is not True:
            raise SessionProbeError("App could not confirm current engine state")
        for key in ("completedAtMs", "enginePid", "generationId"):
            if type(state.get(key)) is not int or state[key] <= 0:
                raise SessionProbeError("current-state %s must be a positive integer" % key)
        if type(state.get("stopIntent")) is not int or state["stopIntent"] < 0:
            raise SessionProbeError("current-state stopIntent is invalid")
        for key in ("isStreaming", "isCompacting"):
            if state.get(key) is not False:
                raise SessionProbeError("current-state %s is busy or unknown" % key)
        if not isinstance(state.get("sessionId"), str) or not state["sessionId"]:
            raise SessionProbeError("current-state sessionId is missing")
        if "leafId" not in state:
            raise SessionProbeError("current-state leafId is missing")
        if state.get("leafId") is not None and (not isinstance(state["leafId"], str) or not state["leafId"]):
            raise SessionProbeError("current-state leafId is invalid")
        model = state.get("model")
        if not isinstance(model, dict) or any(not isinstance(model.get(key), str) or not model[key]
                                               for key in ("provider", "id")):
            raise SessionProbeError("current-state model identity is missing")
        absolute = state.get("sessionFile")
        path = None
        if isinstance(absolute, str):
            for prefix in ("/data/user/0/" + self.package + "/", "/data/data/" + self.package + "/"):
                if absolute.startswith(prefix):
                    path = absolute[len(prefix):]
                    break
        self.assert_safe_path(path)
        allowed = ("schemaVersion", "requestNonce", "ok", "completedAtMs", "enginePid",
                   "generationId", "stopIntent", "sessionFile", "sessionId", "model",
                   "isStreaming", "isCompacting", "leafId")
        projected = {key: state.get(key) for key in allowed}
        projected["model"] = {key: model[key] for key in ("provider", "id")}
        projected["path"] = path
        return projected

    def current_snapshot(self, current: dict, bound=None) -> dict:
        """Read only the App-confirmed current file, never enumerate user history."""
        path = current["path"]
        self.assert_safe_path(path)
        command = "if test -e %s; then cat %s; else exit 44; fi" % (path, path)
        result = self._run("current-session", ["exec-out", "run-as", "{pkg}", "sh", "-c", command])
        if result.exit == 44:
            if bound:
                raise SessionProbeError("bound current session disappeared")
            files, state = {}, None
        elif result.exit == 0:
            raw = result.stdout
            state = self.parse(raw, leaf_id=current["leafId"], explicit_leaf=True)
            if state["header"].get("id") != current["sessionId"]:
                raise SessionProbeError("current session file/header id differs from App state")
            if not bound and any(isinstance(row, dict) and row.get("type") == "message"
                                 and isinstance(row.get("message"), dict) and row["message"].get("role") == "user"
                                 for row in self._rows(raw)):
                raise SessionProbeError("new test run requires a dedicated empty session")
            if bound:
                if path != bound.get("path") or current["sessionId"] != bound.get("sessionId"):
                    raise SessionProbeError("App selected a different session")
                self.verify_binding(bound, current["model"]["provider"], current["model"]["id"], current=current)
            files = {path: {"sha256": _sha(raw), "bytes": len(raw)}}
        else:
            raise SessionProbeError("cannot read confirmed current session (exit=%s)" % result.exit)
        return {"method": "confirmed-current-file", "files": files, "at": _now(),
                "fileCount": len(files), "snapshotSha256": _sha(json.dumps(files, sort_keys=True).encode("utf8")),
                "current": current, "baselineUserCount": len(state["users"]) if state else 0}

    # ------------------------------------------------------------------ parsing
    @staticmethod
    def _rows(raw: bytes, allow_empty=False):
        text = raw.decode("utf8", "replace")
        if not text.strip():
            if allow_empty:
                return []
            raise SessionProbeError("session file is empty")
        rows = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception as exc:  # noqa: BLE001
                raise SessionProbeError("session line is not JSON: %s" % exc)
        return rows

    @staticmethod
    def _message_text(content):
        if isinstance(content, str):
            return content
        if not isinstance(content, list):
            return ""
        texts = []
        for part in content:
            if isinstance(part, dict) and part.get("type") == "text" and part.get("text"):
                texts.append(part["text"])
        return "\n".join(texts)

    def parse(self, raw: bytes, leaf_id=None, explicit_leaf=False) -> dict:
        rows = self._rows(raw)
        if not rows or not isinstance(rows[0], dict) or rows[0].get("type") != "session":
            raise SessionProbeError("session file does not start with a session header")
        header = rows[0]
        entries = [(idx, row) for idx, row in enumerate(rows[1:], start=1)
                   if isinstance(row, dict) and row.get("type") and row.get("id")]
        if not entries:
            return {"header": header, "leafId": None, "provider": None, "modelId": None,
                    "thinkingLevel": None, "users": [], "toolCalls": [], "toolResults": [],
                    "assistantTexts": [], "chainIds": [], "rowCount": len(rows),
                    "sha256": _sha(raw), "bytes": len(raw)}
        by_id = {row["id"]: (idx, row) for idx, row in entries}
        if explicit_leaf and leaf_id is None:
            return {"header": header, "leafId": None, "provider": None, "modelId": None,
                    "thinkingLevel": None, "users": [], "toolCalls": [], "toolResults": [],
                    "assistantTexts": [], "chainIds": [], "rowCount": len(rows),
                    "sha256": _sha(raw), "bytes": len(raw)}
        if explicit_leaf and leaf_id not in by_id:
            raise SessionProbeError("App active leaf is absent from the current session file")
        leaf = by_id[leaf_id][1] if explicit_leaf else entries[-1][1]
        chain = []
        seen = set()
        current = leaf
        while current is not None:
            if current["id"] in seen:
                raise SessionProbeError("session parent chain contains a cycle at %r" % current["id"])
            seen.add(current["id"])
            chain.append(current)
            parent = current.get("parentId")
            if parent is None:
                break
            if parent not in by_id:
                raise SessionProbeError("session parent %r of %r is missing"
                                        % (parent, current["id"]))
            current = by_id[parent][1]
        chain.reverse()
        state = {"header": header, "leafId": leaf["id"], "provider": None, "modelId": None,
                 "thinkingLevel": None, "users": [], "toolCalls": [], "toolResults": [],
                 "assistantTexts": [], "chainIds": [row["id"] for row in chain],
                 "rowCount": len(rows), "sha256": _sha(raw), "bytes": len(raw)}
        for row in chain:
            kind = row.get("type")
            if kind == "model_change":
                state["provider"] = row.get("provider")
                state["modelId"] = row.get("modelId")
            elif kind == "thinking_level_change":
                state["thinkingLevel"] = row.get("thinkingLevel")
            elif kind == "message":
                msg = row.get("message")
                if not isinstance(msg, dict):
                    continue
                role = msg.get("role")
                ts = msg.get("timestamp")
                if ts is None:
                    ts = row.get("timestamp")
                ts_ms = self._ts_ms(ts)
                if role == "user":
                    state["users"].append({
                        "entryId": row["id"], "index": len(state["users"]),
                        "text": self._message_text(msg.get("content")),
                        "timestampMs": ts_ms, "rawTimestamp": ts})
                elif role == "assistant":
                    content = msg.get("content")
                    if not isinstance(content, list):
                        continue
                    user_index = len(state["users"]) - 1
                    for part in content:
                        if not isinstance(part, dict):
                            continue
                        if part.get("type") == "toolCall":
                            state["toolCalls"].append({
                                "entryId": row["id"], "id": part.get("id"),
                                "name": part.get("name"), "arguments": part.get("arguments"),
                                "userIndex": user_index})
                        elif part.get("type") == "text" and part.get("text"):
                            state["assistantTexts"].append({
                                "entryId": row["id"], "text": part["text"],
                                "userIndex": user_index})
                elif role == "toolResult":
                    # Archived real sessions (C3-R3 phone traces) carry one toolResult
                    # message per toolCallId: text/image parts only.  Only derived
                    # metadata is kept; image bytes never enter evidence.
                    content = msg.get("content")
                    if not isinstance(content, list):
                        continue
                    user_index = len(state["users"]) - 1
                    texts, images, image_bytes = [], 0, 0
                    for part in content:
                        if not isinstance(part, dict):
                            continue
                        if part.get("type") == "text" and part.get("text"):
                            texts.append(part["text"])
                        elif part.get("type") == "image":
                            images += 1
                            data = part.get("data")
                            if isinstance(data, str):
                                image_bytes += len(data) * 3 // 4
                    state["toolResults"].append({
                        "entryId": row["id"], "toolCallId": msg.get("toolCallId"),
                        "toolName": msg.get("toolName"), "texts": texts,
                        "imageCount": images, "imageBytesApprox": image_bytes,
                        "userIndex": user_index})
        return state

    # ------------------------------------------------------------------ binding
    def bind_send(self, pre_snapshot: dict, prompt: str, sent_ms: int, provider: str,
                  model: str, bound_path=None, baseline_user_count=None,
                  skew_ms: int = 5000) -> dict:
        """Bind the exact session file that this send appended to, and its active branch."""
        current = (pre_snapshot or {}).get("current")
        if not current:
            raise SessionProbeError("send requires an App-confirmed current session")
        path = current["path"]
        raw = self.read(path)
        files = {path: {"sha256": _sha(raw), "bytes": len(raw)}}
        after = {"method": "confirmed-current-file", "files": files}
        pre_files = (pre_snapshot or {}).get("files") or {}
        after_files = after["files"]
        changed = sorted(path for path in after_files
                         if path not in pre_files
                         or pre_files[path].get("sha256") != after_files[path].get("sha256"))
        removed = sorted(path for path in pre_files if path not in after_files)
        if removed:
            raise SessionProbeError("session files disappeared during send: %r" % removed)
        if len(changed) != 1:
            raise SessionProbeError(
                "expected exactly one session file to change during this send; changed=%r"
                % (changed,))
        path = changed[0]
        if current and path != current["path"]:
            raise SessionProbeError("send changed a different session than App confirmed")
        if bound_path and path != bound_path:
            raise SessionProbeError("send changed session %r but the run is bound to %r"
                                    % (path, bound_path))
        raw_after = self.read(path)
        if len(raw_after) != after_files[path].get("bytes"):
            raise SessionProbeError("session %r changed again while binding (%d != %d bytes)"
                                    % (path, len(raw_after), after_files[path].get("bytes")))
        is_new_file = path not in pre_files
        if not is_new_file:
            pre = pre_files[path]
            pre_bytes = int(pre.get("bytes") or 0)
            if len(raw_after) < pre_bytes:
                raise SessionProbeError("bound session %r shrank during send" % path)
            if _sha(raw_after[:pre_bytes]) != pre.get("sha256"):
                raise SessionProbeError("bound session %r was rewritten (prefix hash changed) during send"
                                        % path)
            appended = raw_after[pre_bytes:]
        else:
            appended = raw_after
        if not appended.endswith(b"\n"):
            raise SessionProbeError("session %r has an incomplete appended line" % path)
        appended_rows = self._rows(appended)
        new_users = [row for row in appended_rows
                     if isinstance(row, dict) and row.get("type") == "message"
                     and isinstance(row.get("message"), dict)
                     and row["message"].get("role") == "user"]
        if len(new_users) != 1:
            raise SessionProbeError("expected exactly one new user message in the changed session %r, got %d"
                                    % (path, len(new_users)))
        new_user = new_users[0]
        if current and new_user.get("parentId") != current["leafId"]:
            raise SessionProbeError("new user is not a child of the App-confirmed active leaf")
        text = self._message_text(new_user["message"].get("content"))
        if text != prompt:
            raise SessionProbeError("new user message text %r != exact prompt %r" % (text, prompt))
        ts = new_user["message"].get("timestamp") or new_user.get("timestamp")
        ts_ms = self._ts_ms(ts)
        if ts_ms is None:
            raise SessionProbeError("new user message has no integer/ISO timestamp")
        if ts_ms < sent_ms - skew_ms:
            raise SessionProbeError("new user message timestamp %r is older than this send (%r)"
                                    % (ts_ms, sent_ms))
        state = self.parse(raw_after)
        if state["provider"] != provider:
            raise SessionProbeError("active branch provider %r != expected %r"
                                    % (state["provider"], provider))
        if state["modelId"] != model:
            raise SessionProbeError("active branch model %r != expected %r"
                                    % (state["modelId"], model))
        if new_user["id"] not in state["chainIds"]:
            raise SessionProbeError("new user entry %r is not on the active branch" % new_user["id"])
        if not state["users"] or state["users"][-1]["entryId"] != new_user["id"]:
            raise SessionProbeError("new user entry is not the newest user message on the active branch")
        if baseline_user_count is not None:
            if len(state["users"]) != baseline_user_count + 1:
                raise SessionProbeError(
                    "active branch user count %d != recorded baseline %d + 1"
                    % (len(state["users"]), baseline_user_count))
        elif is_new_file and len(state["users"]) != 1:
            raise SessionProbeError("new session file has %d user messages, expected 1"
                                    % len(state["users"]))
        if not is_new_file and baseline_user_count is None:
            raise SessionProbeError("cannot bind an existing session file without a recorded baseline")
        payload = {
            "path": path, "sessionId": state["header"].get("id"),
            "sha256": state["sha256"], "bytes": state["bytes"],
            "leafId": state["leafId"], "provider": state["provider"],
            "modelId": state["modelId"], "userCount": len(state["users"]),
            "userEntryId": new_user["id"], "chainIds": state["chainIds"],
            "boundAt": _now(), "newFile": is_new_file,
            "appendedBytes": len(appended), "snapshotMethod": after["method"],
            "promptSha256": _sha(prompt.encode("utf8")),
        }
        self.history.append({"event": "bind_send", "path": path, "sha256": payload["sha256"]})
        return payload

    def bind_round(self, binding: dict, prompt: str, sent_ms: int, provider: str,
                   model: str) -> dict:
        """Re-read exactly the bound path; associate exactly one new user + its tool calls."""
        path = (binding or {}).get("path")
        if not path:
            raise SessionProbeError("no bound session path for this round")
        raw = self.read(path)
        if len(raw) < int(binding.get("bytes") or 0):
            raise SessionProbeError("bound session %r shrank after the send" % path)
        if _sha(raw[:int(binding["bytes"])]) != binding.get("sha256"):
            raise SessionProbeError("bound session %r prefix changed after the send" % path)
        state = self.parse(raw)
        if state["provider"] != provider:
            raise SessionProbeError("active branch provider %r != expected %r"
                                    % (state["provider"], provider))
        if state["modelId"] != model:
            raise SessionProbeError("active branch model %r != expected %r"
                                    % (state["modelId"], model))
        user_entry = binding.get("userEntryId")
        if user_entry not in state["chainIds"]:
            raise SessionProbeError("bound user entry %r is no longer on the active branch" % user_entry)
        users = [u for u in state["users"] if u["entryId"] == user_entry]
        if len(users) != 1:
            raise SessionProbeError("bound user entry %r not found exactly once" % user_entry)
        if len(state["users"]) != int(binding.get("userCount")):
            raise SessionProbeError("active branch gained/lost user messages since the send (%d != %d)"
                                    % (len(state["users"]), int(binding.get("userCount"))))
        if prompt and users[0]["text"] != prompt:
            raise SessionProbeError("bound user text %r != prompt %r" % (users[0]["text"], prompt))
        user_index = state["users"].index(users[0])
        tool_calls = [t for t in state["toolCalls"] if t["userIndex"] == user_index]
        tool_results = [t for t in state["toolResults"] if t["userIndex"] == user_index]
        texts = [t["text"] for t in state["assistantTexts"] if t["userIndex"] == user_index]
        return {"sessionPath": path, "sessionSha256": state["sha256"],
                "provider": state["provider"], "modelId": state["modelId"],
                "toolCalls": tool_calls, "toolResults": tool_results,
                "assistantTexts": texts,
                "userCount": len(state["users"]), "userEntryId": user_entry,
                "leafId": state["leafId"], "branchIds": state["chainIds"]}

    def check_binding_prefix(self, binding: dict):
        path = (binding or {}).get("path")
        if not path:
            raise SessionProbeError("no bound session path")
        raw = self.read(path)
        size = int(binding.get("bytes") or 0)
        if len(raw) < size or _sha(raw[:size]) != binding.get("sha256"):
            raise SessionProbeError("bound session prefix was changed")

    def verify_binding(self, binding: dict, provider: str, model: str, current=None) -> dict:
        """Re-read the bound path without choosing any other file (used before sends/resume)."""
        path = (binding or {}).get("path")
        if not path:
            raise SessionProbeError("no bound session path")
        raw = self.read(path)
        if len(raw) < int(binding.get("bytes") or 0):
            raise SessionProbeError("bound session %r shrank" % path)
        if _sha(raw[:int(binding["bytes"])]) != binding.get("sha256"):
            raise SessionProbeError("bound session %r was rewritten (prefix hash changed)" % path)
        if current and (path != current["path"] or binding.get("sessionId") != current["sessionId"]):
            raise SessionProbeError("App current session identity differs from binding")
        state = self.parse(raw, leaf_id=current["leafId"] if current else None,
                           explicit_leaf=current is not None)
        if state["provider"] != provider:
            raise SessionProbeError("active branch provider %r != expected %r"
                                    % (state["provider"], provider))
        if state["modelId"] != model:
            raise SessionProbeError("active branch model %r != expected %r"
                                    % (state["modelId"], model))
        if binding.get("userEntryId") and binding["userEntryId"] not in state["chainIds"]:
            raise SessionProbeError("bound user entry is no longer on the active branch")
        if len(state["users"]) != int(binding.get("userCount") or 0):
            raise SessionProbeError("bound session user count changed (%d != %d)"
                                    % (len(state["users"]), int(binding.get("userCount") or 0)))
        updated = dict(binding)
        updated.update({"sha256": state["sha256"], "bytes": state["bytes"],
                        "leafId": state["leafId"], "userCount": len(state["users"]),
                        "provider": state["provider"], "modelId": state["modelId"],
                        "chainIds": state["chainIds"], "verifiedAt": _now()})
        return updated
