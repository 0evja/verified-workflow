"""Gate 1: Bash truth gate.

Wired to PostToolUse(Bash) and PostToolUseFailure(Bash). The command has
already run; this gate scans its real output for failure signatures.

- hard signature -> {"decision":"block","reason": action instruction}
  (PostToolUse cannot un-run the tool; "block" here is strong feedback
  attached to the tool result)
- soft signature -> hookSpecificOutput.additionalContext (non-blocking note)
- the command itself quoting a signature (e.g. `grep "Traceback" log`)
  -> that signature is ignored, so viewing/testing with error text
  does not self-trigger
- view commands (cat/head/tail/type/git diff/git show) -> hard downgrades
  to soft: reading a file that contains errors is not a failure
- anything unexpected -> exit 0, pass (fail-open)
"""
import re

import common

HARD = [
    "Traceback (most recent call last)",
    "command not found",
    "is not recognized as an internal or external command",
    "不是内部或外部命令",
    "ModuleNotFoundError:",
    "SyntaxError:",
    "AssertionError",
]

SOFT = [
    "No such file or directory",
    "The system cannot find the file specified",
    "系统找不到指定的文件",
    "Permission denied",
    "ImportError:",
    "npm error",   # npm v10+
    "npm ERR!",    # npm < v10
]

VIEW_PREFIXES = ("cat ", "head ", "tail ", "type ", "git diff", "git show")

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def _flatten(text, limit=200):
    flat = " ".join(text.split())
    return flat if len(flat) <= limit else flat[: limit - 3] + "..."


def _strings_of(value, parts):
    if isinstance(value, str):
        parts.append(value)
    elif isinstance(value, dict):
        for v in value.values():
            _strings_of(v, parts)


def _output_text(event):
    parts = []
    _strings_of(event.get("tool_response"), parts)
    _strings_of(event.get("error"), parts)  # PostToolUseFailure carries `error`
    return ANSI_RE.sub("", "\n".join(parts))


def _matched(sigs, output, command):
    hits = []
    for sig in sigs:
        if sig in command:
            continue  # the command quotes the signature itself
        for line in output.splitlines():
            if sig in line:
                hits.append((sig, line))
                break  # first matching line per signature
    return hits


def handle(event):
    command = ""
    tool_input = event.get("tool_input")
    if isinstance(tool_input, dict):
        command = str(tool_input.get("command") or "")

    output = _output_text(event)
    if not output:
        common.emit({})
        return

    hard = _matched(HARD, output, command)
    soft = _matched(SOFT, output, command)

    if hard and command.strip().startswith(VIEW_PREFIXES):
        soft = hard + soft  # viewing a file that contains errors is not a failure
        hard = []

    event_name = event.get("hook_event_name", "PostToolUse")

    if hard:
        sigs = ", ".join(sorted({s for s, _ in hard}))
        line = hard[0][1]
        reason = (
            "The last command's output contains failure signature(s): {sigs}. "
            'Matched line: "{line}" (command: `{cmd}`). '
            "Read it, fix the cause, and rerun — "
            "or briefly explain why it is expected before moving on."
        ).format(sigs=sigs, line=_flatten(line), cmd=_flatten(command, 80))
        common.audit("block", "bash_truth", signatures=sigs,
                     command_head=_flatten(command, 120))
        common.emit({"decision": "block", "reason": reason})
        return

    if soft:
        sigs = ", ".join(sorted({s for s, _ in soft}))
        line = soft[0][1]
        note = (
            "verified-workflow note (non-blocking): the last command's output "
            'contains "{line}" ({sigs}). '
            "If this is an expected part of the output, ignore this note."
        ).format(line=_flatten(line), sigs=sigs)
        common.audit("soft", "bash_truth", signatures=sigs,
                     command_head=_flatten(command, 120))
        common.emit({"hookSpecificOutput": {
            "hookEventName": event_name,
            "additionalContext": note,
        }})
        return

    common.emit({})


if __name__ == "__main__":
    common.run_gate("bash_truth", handle)
