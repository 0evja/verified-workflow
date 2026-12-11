"""Fault-seeded self-test for bash_truth_gate.py (faultseed method).

Plants known failure outputs and asserts the gate fires exactly as designed.
Run:  python hooks/selftest.py   ->  exits 0 when all cases pass.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.join(HERE, "bash_truth_gate.py")
PY = sys.executable

PASS = 0
FAIL = 0


def run_case(name, stdin_raw, check):
    global PASS, FAIL
    p = subprocess.run([PY, GATE], input=stdin_raw.encode("utf-8"),
                       capture_output=True, timeout=30)
    out = p.stdout.decode("utf-8", errors="replace").strip()
    try:
        obj = json.loads(out) if out else {}
    except Exception:
        obj = {"_unparsed": out}
    ok, detail = check(obj, p.returncode)
    if ok:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL += 1
        print("FAIL  %s  -> %s | rc=%d | out=%s" % (name, detail, p.returncode, out[:300]))


def ev(command, response, event="PostToolUse", error=None):
    e = {"hook_event_name": event, "session_id": "selftest",
         "tool_name": "Bash", "tool_input": {"command": command},
         "tool_response": response}
    if error is not None:
        e["error"] = error
    return json.dumps(e)


def block_with(sig):
    def check(obj, rc):
        if rc != 0:
            return False, "rc=%d" % rc
        if obj.get("decision") != "block":
            return False, "no block decision"
        reason = obj.get("reason", "")
        if sig not in reason:
            return False, "reason missing signature"
        if "briefly explain why it is expected" not in reason:
            return False, "escape hatch wording missing"
        return True, ""
    return check


def soft_with(sig):
    def check(obj, rc):
        if rc != 0:
            return False, "rc=%d" % rc
        if obj.get("decision"):
            return False, "soft must not block"
        hso = obj.get("hookSpecificOutput") or {}
        note = hso.get("additionalContext", "")
        if sig not in note:
            return False, "note missing signature"
        if hso.get("hookEventName") not in ("PostToolUse", "PostToolUseFailure"):
            return False, "hookEventName not passed through"
        return True, ""
    return check


def plain_pass(obj, rc):
    if rc != 0:
        return False, "rc=%d" % rc
    if obj.get("decision"):
        return False, "should not act"
    return True, ""


def main():
    # 1. clean output -> pass
    run_case("clean output passes", ev("python ok.py", "all good\n3 rows\n"), plain_pass)

    # 2. Python traceback (dict tool_response, stderr channel) -> block
    run_case("python traceback blocks",
             ev("python app.py", {"stdout": "", "stderr": "Traceback (most recent call last):\n  File \"app.py\", line 1\nZeroDivisionError"}),
             block_with("Traceback (most recent call last)"))

    # 3. bash command not found (string tool_response) -> block
    run_case("command not found blocks",
             ev("./run.sh", "bash: foo: command not found"),
             block_with("command not found"))

    # 4. Windows EN not-recognized -> block
    run_case("windows EN not recognized blocks",
             ev("foo.exe", "'foo' is not recognized as an internal or external command,"),
             block_with("is not recognized as an internal or external command"))

    # 5. Windows ZH not-recognized (hard) -> block
    run_case("windows ZH not recognized blocks",
             ev("foo", "'foo' 不是内部或外部命令，也不是可运行的程序"),
             block_with("不是内部或外部命令"))

    # 6. No such file or directory -> soft (downgraded per design)
    run_case("no such file is soft",
             ev("cp a b", "cp: cannot stat 'a': No such file or directory"),
             soft_with("No such file or directory"))

    # 7. Windows ZH file-not-found -> soft
    run_case("windows ZH file not found is soft",
             ev("del x.txt", "系统找不到指定的文件。"),
             soft_with("系统找不到指定的文件"))

    # 8. npm v10+ error -> soft
    run_case("npm error is soft",
             ev("npm install missing-pkg", "npm error code E404\nnpm error 404 Not Found"),
             soft_with("npm error"))

    # 9. command quotes the signature (grep) -> pass
    run_case("grep signature exempts itself",
             ev('grep "Traceback (most recent call last)" app.log',
                "app.log:12:Traceback (most recent call last):"),
             plain_pass)

    # 10. view command cat -> hard downgrades to soft
    run_case("cat a file containing errors is soft",
             ev("cat bash_truth_gate.py",
                "output = 'Traceback (most recent call last)'  # docstring line\n"),
             soft_with("Traceback (most recent call last)"))

    # 11. git diff -> hard downgrades to soft
    run_case("git diff containing errors is soft",
             ev("git diff HEAD~1", "+Traceback (most recent call last):\n+ZeroDivisionError"),
             soft_with("Traceback (most recent call last)"))

    # 12. PostToolUseFailure payload: no tool_response, error field only -> block
    run_case("PostToolUseFailure error field blocks",
             ev("x", None, event="PostToolUseFailure",
                error="Traceback (most recent call last):\nModuleNotFoundError: No module named 'foo'"),
             block_with("Traceback (most recent call last)"))

    # 13. malformed stdin -> exit 0, no output (fail-open)
    run_case("malformed stdin passes silently", "not json{{{",
             lambda obj, rc: (rc == 0 and not obj.get("decision"), "should exit 0 silently"))

    # 14. long matched line -> excerpt flattened and truncated
    long_line = "AssertionError " + "x" * 500
    def trunc_check(obj, rc):
        if obj.get("decision") != "block":
            return False, "no block"
        quotes = re.findall(r'"([^"]*)"', obj.get("reason", ""))
        if not quotes:
            return False, "no quoted excerpt"
        if len(quotes[0]) > 203:
            return False, "excerpt too long: %d" % len(quotes[0])
        return True, ""
    run_case("long line excerpt truncated", ev("pytest t.py", long_line), trunc_check)

    # 15. ANSI-colored traceback -> still detected
    run_case("ansi colored traceback detected",
             ev("pytest -q", {"stdout": "", "stderr": "\x1b[31mTraceback (most recent call last)\x1b[0m:\nassert False"}),
             block_with("Traceback (most recent call last)"))

    print("\n%d passed, %d failed" % (PASS, FAIL))
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
