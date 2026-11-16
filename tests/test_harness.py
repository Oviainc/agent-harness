"""End-to-end tests: a real subprocess MCP session over stdio pipes."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Client:
    def __init__(self, work: Path):
        self.proc = subprocess.Popen(
            [sys.executable, "-m", "agent_harness", "--root", str(work)],
            cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True)
        self.n = 0

    def call(self, method, params=None):
        self.n += 1
        self.proc.stdin.write(json.dumps(
            {"jsonrpc": "2.0", "id": self.n, "method": method,
             "params": params or {}}) + "\n")
        self.proc.stdin.flush()
        return json.loads(self.proc.stdout.readline())

    def tool(self, name, args=None):
        r = self.call("tools/call", {"name": name, "arguments": args or {}})
        return r["result"]

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


def test_full_session(tmp_path):
    c = Client(tmp_path)
    try:
        r = c.call("initialize")
        assert r["result"]["serverInfo"]["name"] == "agent-harness"
        tools = [t["name"] for t in c.call("tools/list")["result"]["tools"]]
        assert tools == ["system_info", "list_dir", "read_text_file",
                         "write_text_file", "run_command"]
        out = c.tool("write_text_file", {"path": "a/b.txt", "text": "salut"})
        assert not out.get("isError")
        back = json.loads(c.tool("read_text_file",
                                 {"path": "a/b.txt"})["content"][0]["text"])
        assert back["text"] == "salut"
        info = json.loads(c.tool("system_info")["content"][0]["text"])
        assert info["allowed_root"] == str(tmp_path.resolve())
    finally:
        c.close()
    audit = (tmp_path / "harness-audit.jsonl").read_text(encoding="utf-8")
    assert '"ok": true' in audit


def test_sandbox_and_allowlist_refusals(tmp_path):
    c = Client(tmp_path)
    try:
        esc = c.tool("read_text_file", {"path": "../secret.txt"})
        assert esc.get("isError")
        bad = c.tool("run_command", {"argv": ["shutdown", "now"]})
        assert bad.get("isError")
        ok = c.tool("run_command", {"argv": ["echo", "fine"]})
        assert "fine" in ok["content"][0]["text"]
    finally:
        c.close()
