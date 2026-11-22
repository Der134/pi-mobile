"""Run identity binding for persistent run state.

A run state is written once per run and may only be continued by a run whose
identity matches exactly: case type, variant, tag, device serial, package,
expected candidate APK, config fingerprint, fixture baseline, state root and
transport kind.  A new (non --resume) invocation never loads a saved state:
another identity is rejected before any device command, and the same identity
with a terminal or unfinished state is rejected too.  --resume only continues a
non-terminal run with the same identity, and the fixture log must be an
append-only extension of the recorded baseline.

These checks are pure filesystem/config work: the caller performs them before
the first device command, so an identity rejection cannot produce device input.
"""
from __future__ import annotations

import hashlib
import json
import os

SCHEMA = 3


class RunIdentityError(RuntimeError):
    def __init__(self, reasons):
        self.reasons = list(reasons)
        super().__init__("run identity rejected: " + "; ".join(self.reasons))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _abspath(value):
    if value is None:
        return None
    return os.path.abspath(str(value))


PATH_KEYS = ("evidenceRoot", "gateStateRoot", "fixtureRequestLog")
EXEC_KEYS = ("adbPath", "androidCliPath", "sdk")


def config_identity(cfg) -> dict:
    """Canonical, JSON-safe view of every config value that can change a run's meaning."""
    ident = {}
    for key in sorted(cfg):
        if key.startswith("_") or key in ("sleep",):
            continue
        value = cfg[key]
        if callable(value):
            continue
        if key in PATH_KEYS:
            value = _abspath(value)
        ident[key] = value
    return ident


def fixture_identity(path) -> dict:
    if not path:
        return {"path": None, "exists": False, "bytes": 0, "sha256": None}
    path = _abspath(path)
    if not os.path.exists(path):
        return {"path": path, "exists": False, "bytes": 0, "sha256": None}
    data = open(path, "rb").read()
    return {"path": path, "exists": True, "bytes": len(data), "sha256": sha256_bytes(data)}


def build(case_type: str, variant, tag: str, cfg: dict, transport_kind: str) -> dict:
    fixture = fixture_identity(cfg.get("fixtureRequestLog"))
    ident = {
        "schema": SCHEMA,
        "caseType": case_type,
        "variant": variant,
        "tag": tag,
        "deviceSerial": cfg.get("deviceSerial"),
        "package": cfg.get("package"),
        "expectedApkSha256": cfg.get("apkSha256"),
        "config": config_identity(cfg),
        "configSha256": sha256_bytes(_canonical(config_identity(cfg)).encode("utf8")),
        "gateStateRoot": _abspath(cfg.get("gateStateRoot")),
        "evidenceRoot": _abspath(cfg.get("evidenceRoot")),
        "transport": transport_kind,
        "fixturePath": fixture["path"],
        "fixture": fixture,
    }
    ident["identitySha256"] = identity_sha(ident)
    return ident


def identity_sha(ident: dict) -> str:
    body = {k: v for k, v in ident.items() if k not in ("identitySha256", "fixture")}
    return sha256_bytes(_canonical(body).encode("utf8"))


COMPARE_KEYS = ("schema", "caseType", "variant", "tag", "deviceSerial", "package",
                "expectedApkSha256", "configSha256", "transport", "gateStateRoot",
                "evidenceRoot", "fixturePath")


def differences(saved: dict, current: dict) -> list:
    out = []
    for key in COMPARE_KEYS:
        if saved.get(key) != current.get(key):
            out.append("%s: saved=%r current=%r" % (key, saved.get(key), current.get(key)))
    if not out and saved.get("identitySha256") != current.get("identitySha256"):
        out.append("identitySha256 differs (saved=%r current=%r)"
                   % (saved.get("identitySha256"), current.get("identitySha256")))
    return out


def verify_fixture_append_only(saved_fixture: dict, cfg) -> list:
    """The fixture request log may only have grown; a changed prefix is a different run."""
    reasons = []
    current = fixture_identity(cfg.get("fixtureRequestLog"))
    saved = saved_fixture or {}
    if saved.get("path") != current.get("path"):
        reasons.append("fixture path changed: saved=%r current=%r" % (saved.get("path"), current.get("path")))
        return reasons
    if not saved.get("exists"):
        if current.get("exists"):
            reasons.append("fixture log appeared after the run started: %r" % current.get("path"))
        return reasons
    if not current.get("exists"):
        reasons.append("fixture log disappeared: %r" % current.get("path"))
        return reasons
    if current["bytes"] < saved["bytes"]:
        reasons.append("fixture log shrank (%d < recorded %d)" % (current["bytes"], saved["bytes"]))
        return reasons
    prefix = open(current["path"], "rb").read(saved["bytes"])
    if sha256_bytes(prefix) != saved.get("sha256"):
        reasons.append("fixture log prefix changed: recorded sha %r != current prefix sha %r"
                       % (saved.get("sha256"), sha256_bytes(prefix)))
    return reasons


def describe(ident: dict) -> dict:
    return {k: ident.get(k) for k in ("caseType", "variant", "tag", "deviceSerial", "package",
                                      "expectedApkSha256", "configSha256", "identitySha256",
                                      "transport", "gateStateRoot", "fixturePath")}
