"""Read the App's own session JSONL through adb run-as (read-only).

Why: the archived real UI only shows the model in the empty-session hint, which
disappears after the first reply.  The session file carries an authoritative
model_change record and the round's toolCall ids, so model/provider binding and
round association come from real App state instead of a transient hint.

Session file shape (archived, C3-R4/final-v2/phone-interrupt/session-0.jsonl):
  {"type":"session", ...}
  {"type":"model_change","provider":"probe-c1-r2","modelId":"c1-r2",...}
  {"type":"message","message":{"role":"user","content":[{"type":"text","text":"..."}]}}
  {"type":"message","message":{"role":"assistant","content":[{"type":"toolCall","id":"c1-r2-1-A","name":"c1_multi","arguments":{"label":"A","mode":"abort"}}]}}
Any additional shape is rejected, never guessed.
"""
from __future__ import annotations

import datetime
import json
import os

SESSION_LIST_CMD = ["exec-out", "run-as", "{pkg}", "sh", "-c",
                    "ls -t files/pihome/sessions/*/*.jsonl 2>/dev/null | head -n 20"]
SESSION_CAT_CMD = ["exec-out", "run-as", "{pkg}", "cat", "{path}"]


class SessionProbe:
    def __init__(self, run_adb, package: str):
        self.run_adb = run_adb  # (name, argv_tail, timeout) -> RunResult
        self.package = package

    def _run(self, name, tail, timeout=30):
        res = self.run_adb(name, [part.format(pkg=self.package) for part in tail], timeout)
        return res

    def list_sessions(self):
        res = self._run("session-list", SESSION_LIST_CMD)
        if res.exit != 0:
            raise RuntimeError("session list failed: exit=%s stderr=%s" % (res.exit, res.stderr[:200]))
        paths = [p.strip() for p in res.text().splitlines() if p.strip()]
        return paths

    def read_session(self, path):
        res = self._run("session-cat", [p.format(pkg=self.package, path=path) for p in SESSION_CAT_CMD], timeout=60)
        if res.exit != 0:
            raise RuntimeError("session cat failed: exit=%s" % res.exit)
        return res.stdout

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
        except Exception:  # noqa: BLE001
            return None

    def parse(self, raw: bytes) -> dict:
        text = raw.decode("utf8", "replace")
        rows = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception as exc:  # noqa: BLE001
                raise RuntimeError("session line is not JSON: %s" % exc)
        state = {"provider": None, "modelId": None, "users": [], "toolCalls": [], "assistantTexts": [],
                 "thinkingLevel": None}
        for idx, row in enumerate(rows):
            kind = row.get("type")
            if kind == "model_change":
                state["provider"] = row.get("provider")
                state["modelId"] = row.get("modelId")
            elif kind == "thinking_level_change":
                state["thinkingLevel"] = row.get("thinkingLevel")
            elif kind == "message":
                msg = row.get("message") or {}
                role = msg.get("role")
                content = msg.get("content")
                if not isinstance(content, list):
                    continue
                if role == "user":
                    texts = [p.get("text", "") for p in content
                             if isinstance(p, dict) and p.get("type") == "text"]
                    state["users"].append({"index": idx, "text": "\n".join(texts),
                                           "timestampMs": self._ts_ms(msg.get("timestamp") or row.get("timestamp"))})
                elif role == "assistant":
                    for part in content:
                        if not isinstance(part, dict):
                            continue
                        if part.get("type") == "toolCall":
                            state["toolCalls"].append({"index": idx, "id": part.get("id"),
                                                       "name": part.get("name"),
                                                       "arguments": part.get("arguments")})
                        elif part.get("type") == "text" and part.get("text"):
                            state["assistantTexts"].append({"index": idx, "text": part.get("text")})
        return state

    def latest(self) -> dict:
        """Return newest session state plus its path/sha (never guesses a path)."""
        paths = self.list_sessions()
        if not paths:
            raise RuntimeError("no session files under files/pihome/sessions")
        path = paths[0]
        raw = self.read_session(path)
        import hashlib
        state = self.parse(raw)
        state["path"] = path
        state["sha256"] = hashlib.sha256(raw).hexdigest()
        return state

    def bind_round(self, prompt_text: str, sent_epoch_ms: int, baseline_user_count: int, skew_ms: int = 5000):
        """Associate this send with exactly one new user message and its tool calls.

        Fails closed when the exact prompt is not found as a new message, so old
        cards/tool ids can never pad this round.
        """
        state = self.latest()
        matches = [(i, u) for i, u in enumerate(state["users"])
                   if u["text"] == prompt_text and (u["timestampMs"] or 0) >= sent_epoch_ms - skew_ms]
        if len(matches) != 1:
            raise RuntimeError("round binding failed: %d new user messages for prompt (baseline=%d)"
                               % (len(matches), baseline_user_count))
        user_index_in_list, user = matches[0]
        if len(state["users"]) != baseline_user_count + 1:
            raise RuntimeError("round binding failed: user message count %d != baseline %d + 1"
                               % (len(state["users"]), baseline_user_count))
        floor = user["index"]
        tool_calls = [t for t in state["toolCalls"] if t["index"] >= floor]
        texts = [t for t in state["assistantTexts"] if t["index"] >= floor]
        return {"sessionPath": state["path"], "sessionSha256": state["sha256"],
                "provider": state["provider"], "modelId": state["modelId"],
                "toolCalls": tool_calls, "assistantTexts": [t["text"] for t in texts],
                "userCount": len(state["users"])}
