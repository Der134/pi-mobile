"""DS3-R1: device automation and acceptance criteria, fail-closed by design.

No module here operates a device by itself; the caller supplies a transport.
Tests use ScriptedTransport and assert zero real-device calls.
"""
__all__ = ["transport", "state", "layout", "session_probe", "device", "expectations", "cases"]
