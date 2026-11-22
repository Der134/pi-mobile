"""On-disk state: command log, failure latch, send records, pause state.

The latch is deliberately separate from the command log: a later read-only
success (focus/dumpsys) cannot clear it.  Only a complete, valid preparation
chain (fresh layout + target window + foreground + anchors) calls clear().
"""
from __future__ import annotations

import hashlib
import json
import os

from .transport import now_iso


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class StateStore:
    def __init__(self, root):
        self.root = str(root)
        os.makedirs(self.root, exist_ok=True)
        self.commands_path = os.path.join(self.root, "commands.jsonl")
        self.sends_path = os.path.join(self.root, "sends.json")
        self.latch_path = os.path.join(self.root, "preparation-latch.json")
        self.pending_visual_path = os.path.join(self.root, "pending-visual.json")
        self.run_state_path = os.path.join(self.root, "run-state.json")
        self.identity_path = os.path.join(self.root, "run-identity.json")
        self.apk_path = os.path.join(self.root, "installed-apk.json")

    # ---- commands ----
    def append_command(self, record: dict) -> dict:
        record = dict(record)
        record.setdefault("at", now_iso())
        with open(self.commands_path, "a", encoding="utf8", newline="\n") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def last_command(self):
        if not os.path.exists(self.commands_path):
            return None
        last = None
        with open(self.commands_path, encoding="utf8") as f:
            for line in f:
                line = line.strip()
                if line:
                    last = json.loads(line)
        return last

    def commands_for(self, name_prefix: str, since_run_id: str | None = None):
        rows = []
        if not os.path.exists(self.commands_path):
            return rows
        with open(self.commands_path, encoding="utf8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                if row.get("name", "").startswith(name_prefix):
                    if since_run_id is None or row.get("runId") == since_run_id:
                        rows.append(row)
        return rows

    # ---- sends ----
    def load_sends(self) -> dict:
        if not os.path.exists(self.sends_path):
            return {}
        with open(self.sends_path, encoding="utf8") as f:
            return json.load(f)

    def record_send(self, case_id: str, entry: dict) -> None:
        sends = self.load_sends()
        if case_id in sends:
            raise RuntimeError("case-id already sent: %s" % case_id)
        sends[case_id] = entry
        with open(self.sends_path, "w", encoding="utf8", newline="\n") as f:
            json.dump(sends, f, indent=1, ensure_ascii=False)

    # ---- latch ----
    def load_latch(self) -> dict:
        if not os.path.exists(self.latch_path):
            return {"failed": False, "reasons": [], "failureCount": 0}
        with open(self.latch_path, encoding="utf8") as f:
            return json.load(f)

    def save_latch(self, latch: dict) -> None:
        with open(self.latch_path, "w", encoding="utf8", newline="\n") as f:
            json.dump(latch, f, indent=1, ensure_ascii=False)

    def latch_fail(self, reasons) -> dict:
        latch = self.load_latch()
        latch["failed"] = True
        latch["failureCount"] = int(latch.get("failureCount", 0)) + 1
        latch["reasons"] = list(latch.get("reasons", [])) + list(reasons)
        latch["failedAt"] = now_iso()
        latch["clearedAt"] = None
        latch["clearedBy"] = None
        self.save_latch(latch)
        return latch

    def latch_clear(self, prepare_id: str) -> dict:
        latch = {"failed": False, "reasons": [], "failureCount": 0,
                 "clearedAt": now_iso(), "clearedBy": prepare_id}
        self.save_latch(latch)
        return latch

    # ---- visual review pause ----
    def write_pending_visual(self, entry: dict) -> None:
        with open(self.pending_visual_path, "w", encoding="utf8", newline="\n") as f:
            json.dump(entry, f, indent=1, ensure_ascii=False)

    def load_pending_visual(self):
        if not os.path.exists(self.pending_visual_path):
            return None
        with open(self.pending_visual_path, encoding="utf8") as f:
            return json.load(f)

    def clear_pending_visual(self) -> None:
        if os.path.exists(self.pending_visual_path):
            os.remove(self.pending_visual_path)

    # ---- installed apk (survives a process restart so resume does not re-pull) ----
    def save_apk(self, record: dict) -> None:
        with open(self.apk_path, "w", encoding="utf8", newline="\n") as f:
            json.dump(record, f, indent=1, ensure_ascii=False)

    def load_apk(self):
        if not os.path.exists(self.apk_path):
            return None
        with open(self.apk_path, encoding="utf8") as f:
            return json.load(f)

    # ---- run state ----
    def load_run_state(self):
        if not os.path.exists(self.run_state_path):
            return None
        with open(self.run_state_path, encoding="utf8") as f:
            return json.load(f)

    def save_run_state(self, state: dict) -> None:
        with open(self.run_state_path, "w", encoding="utf8", newline="\n") as f:
            json.dump(state, f, indent=1, ensure_ascii=False)

    # ---- run identity (separate copy for audit; the gate uses run-state.identity) ----
    def save_identity(self, identity: dict) -> None:
        with open(self.identity_path, "w", encoding="utf8", newline="\n") as f:
            json.dump(identity, f, indent=1, ensure_ascii=False)

    def load_identity(self):
        if not os.path.exists(self.identity_path):
            return None
        with open(self.identity_path, encoding="utf8") as f:
            return json.load(f)