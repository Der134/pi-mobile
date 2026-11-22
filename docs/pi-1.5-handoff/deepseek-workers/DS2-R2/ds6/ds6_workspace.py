"""DS6-R1 workspace guard.

The workspace is created only by these functions, only under the app-owned
ds6-probe/<run-id>/ directory. External workspace paths are never accepted, and
prepare and cleanup run the same validation before any listing or rm command.

Pure validation is importable without a device so negative tests can prove that a
dangerous path is rejected before any destructive command is generated.
"""
import json
import posixpath
import shlex

from ds6_common import Blocked, InputRejected, save_json

FORBIDDEN_EXACT = {
    "/",
    "/data",
    "/data/user",
    "/data/user/0",
    "/sdcard",
    "/sdcard/Android",
    "/storage",
    "/storage/emulated",
    "/storage/emulated/0",
    "/mnt",
    "/system",
}


def expected_workspace(files_root, run_id):
    if not isinstance(files_root, str) or not files_root.startswith("/"):
        raise InputRejected("app files root must be an absolute device path, got %r" % (files_root,))
    return posixpath.join(files_root, "ds6-probe", run_id, "workspace")


def validate_workspace_path(path, *, files_root, package, run_id):
    """Reject anything that is not exactly this run's app-owned probe workspace."""
    if not isinstance(path, str) or not path:
        raise InputRejected("workspace path is empty")
    if not path.startswith("/"):
        raise InputRejected("workspace path must be absolute: %r" % (path,))
    if posixpath.normpath(path) != path:
        raise InputRejected("workspace path must be normalized: %r" % (path,))
    if path in FORBIDDEN_EXACT:
        raise InputRejected("workspace path %r is a forbidden root" % (path,))
    parts = path.split("/")
    if ".." in parts or "." in parts or "" in parts[1:]:
        raise InputRejected("workspace path must not contain . or .. segments: %r" % (path,))
    expected = expected_workspace(files_root, run_id)
    if path != expected:
        raise InputRejected(
            "workspace must be exactly this run's app-owned probe workspace %r (got %r)"
            % (expected, path)
        )
    lowered = path.lower()
    if package.lower() not in lowered:
        raise InputRejected(
            "workspace path %r is not under package %r run chain" % (path, package)
        )
    if "pihome" in parts or "sessions" in parts or "pi-apk" in parts or "npm" in parts:
        raise InputRejected("workspace path %r overlaps a reserved app directory" % (path,))
    return path


def create_workspace(dev, files_root, run):
    workspace = expected_workspace(files_root, run["run_id"])
    validate_workspace_path(
        workspace, files_root=files_root, package=run["packageName"], run_id=run["run_id"]
    )
    parent = posixpath.dirname(workspace)
    probe_root = posixpath.dirname(parent)
    probe_root_real = dev.run_as(
        "mkdir -p %s && readlink -f %s" % (shlex.quote(probe_root), shlex.quote(probe_root))
    ).stdout.decode("utf-8", "replace").strip()
    if probe_root_real != probe_root:
        raise Blocked(
            "probe root resolves elsewhere (symlink/escape): %r -> %r"
            % (probe_root, probe_root_real)
        )
    dev.run_as(
        "mkdir -p %s && chmod 700 %s" % (shlex.quote(workspace), shlex.quote(workspace))
    )
    owner = {
        "run_id": run["run_id"],
        "nonce": run["nonce"],
        "package": run["packageName"],
        "serial": run["serial"],
        "stage": run["stage"],
    }
    payload = (json.dumps(owner, sort_keys=True) + "\n").encode("utf-8")
    dev.run_as("cat > %s/.ds6-owner.json" % shlex.quote(workspace), stdin=payload)
    readback = dev.run_as("cat %s/.ds6-owner.json" % shlex.quote(workspace)).stdout
    if json.loads(readback or b"{}") != owner:
        raise Blocked("workspace ownership nonce readback mismatch")
    return workspace


def verify_workspace(dev, workspace, files_root, run):
    validate_workspace_path(
        workspace, files_root=files_root, package=run["packageName"], run_id=run["run_id"]
    )
    real = dev.run_as("readlink -f %s" % shlex.quote(workspace)).stdout.decode(
        "utf-8", "replace"
    ).strip()
    if real != workspace:
        raise Blocked("workspace path resolves elsewhere (symlink): %r -> %r" % (workspace, real))
    raw = dev.run_as("cat %s/.ds6-owner.json" % shlex.quote(workspace)).stdout
    try:
        owner = json.loads(raw or b"{}")
    except ValueError:
        raise InputRejected("workspace ownership marker unreadable")
    if owner.get("run_id") != run["run_id"] or owner.get("nonce") != run["nonce"]:
        raise InputRejected(
            "workspace ownership marker belongs to another run (got run_id=%r)"
            % (owner.get("run_id"),)
        )
    return workspace


def cleanup_workspace(dev, workspace, files_root, run):
    verify_workspace(dev, workspace, files_root, run)
    dev.run_as("rm -rf %s" % shlex.quote(workspace))
    gone = dev.run_as("test ! -e %s && echo gone" % shlex.quote(workspace)).stdout.decode(
        "utf-8", "replace"
    ).strip()
    if gone != "gone":
        raise Blocked("workspace cleanup was not confirmed (path still exists)")
    return {"removed": workspace, "confirmedGone": True}
