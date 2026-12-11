"""Shared plumbing for verified-workflow hook gates.

All gates are fail-open: any crash is audited and the session continues
(exit 0, no output). stdout must carry exactly one JSON object when the
gate wants to speak; silence means "no opinion".
"""
import json
import os
import sys
import time

HOOKS_DIR = os.path.dirname(os.path.abspath(__file__))


def read_event():
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    if not raw.strip():
        return {}
    return json.loads(raw)


def emit(obj):
    # Windows pipes default to the legacy codepage (GBK); JSON must reach the
    # host as UTF-8 or non-ASCII signatures turn into mojibake.
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.stdout.flush()


def audit(action, gate, **fields):
    # Best-effort single O_APPEND write; never raises into the caller.
    try:
        entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "gate": gate, "action": action}
        entry.update(fields)
        with open(os.path.join(HOOKS_DIR, "audit_log.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass


def run_gate(gate, handler):
    """fail-open entry point for every gate script."""
    try:
        handler(read_event())
    except SystemExit:
        raise
    except Exception as e:  # malformed stdin, unexpected payload, bug
        audit("crash", gate, error=repr(e))
