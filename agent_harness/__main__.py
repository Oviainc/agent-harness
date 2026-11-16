"""Run the harness.

    python -m agent_harness --root C:\\Users\\me\\AgentFolder
    python -m agent_harness --root ~/agent-folder --selftest

--selftest runs a full in-process MCP session (initialize, list tools,
write, read, run an allowlisted command, try to escape the sandbox)
and prints PASS/FAIL per step — the fastest proof the install works.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .server import Harness


def selftest(root: Path) -> int:
    h = Harness(root)
    steps = []

    def call(method, params=None, mid=1):
        return h.handle({"jsonrpc": "2.0", "id": mid, "method": method,
                         "params": params or {}})

    r = call("initialize")
    steps.append(("initialize handshake",
                  r["result"]["serverInfo"]["name"] == "agent-harness"))
    r = call("tools/list")
    names = [t["name"] for t in r["result"]["tools"]]
    steps.append(("tools listed (5)", len(names) == 5))
    r = call("tools/call", {"name": "write_text_file", "arguments": {
        "path": "notes/hello.txt", "text": "bonjour le harnais"}})
    steps.append(("write inside root", not r["result"].get("isError")))
    r = call("tools/call", {"name": "read_text_file", "arguments": {
        "path": "notes/hello.txt"}})
    steps.append(("read back", "bonjour" in r["result"]["content"][0]["text"]))
    r = call("tools/call", {"name": "run_command", "arguments": {
        "argv": ["echo", "harness-ok"]}})
    steps.append(("allowlisted command",
                  "harness-ok" in r["result"]["content"][0]["text"]))
    r = call("tools/call", {"name": "run_command", "arguments": {
        "argv": ["rm", "-rf", "/"]}})
    steps.append(("non-allowlisted command refused",
                  r["result"].get("isError") is True))
    r = call("tools/call", {"name": "read_text_file", "arguments": {
        "path": "../outside.txt"}})
    steps.append(("sandbox escape refused",
                  r["result"].get("isError") is True))
    audit = (root / "harness-audit.jsonl").read_text(encoding="utf-8")
    steps.append(("audit log written", audit.count('"tool"') >= 5))

    ok = True
    for name, passed in steps:
        print(f"{'PASS' if passed else 'FAIL'}  {name}")
        ok = ok and passed
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(prog="agent_harness")
    ap.add_argument("--root", default="agent-folder",
                    help="the one folder the agent may touch")
    ap.add_argument("--allow", default="",
                    help="comma-separated command allowlist override")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    root = Path(args.root).expanduser()
    if args.selftest:
        return selftest(root)
    allow = [a.strip() for a in args.allow.split(",") if a.strip()] or None
    Harness(root, allowlist=allow).serve_stdio()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
