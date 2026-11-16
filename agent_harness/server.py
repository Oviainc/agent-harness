"""MCP server over stdio — pure stdlib JSON-RPC 2.0.

Implements the MCP handshake (initialize), tools/list and tools/call,
plus ping. Any MCP-speaking client (desktop apps, agent runtimes, the
test client in tests/) can drive it. Every tool call is appended to a
JSONL audit log before its result returns — the log is the product's
memory of everything an agent touched on this machine.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .tools import TOOL_DEFS, ToolError, dispatch

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "agent-harness", "version": "0.1.0"}
DEFAULT_ALLOWLIST = ["echo", "dir", "ls", "python", "python3", "git"]


class Harness:
    def __init__(self, root: Path, allowlist: list[str] | None = None,
                 audit_path: Path | None = None):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.allowlist = allowlist or DEFAULT_ALLOWLIST
        self.audit_path = audit_path or (self.root / "harness-audit.jsonl")

    def _audit(self, tool: str, args: dict, ok: bool, detail: str = ""):
        entry = {"ts": datetime.now(timezone.utc).isoformat(),
                 "tool": tool, "args": args, "ok": ok, "detail": detail[:300]}
        with open(self.audit_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def handle(self, message: dict) -> dict | None:
        method = message.get("method", "")
        msg_id = message.get("id")
        params = message.get("params") or {}

        if method == "initialize":
            return self._reply(msg_id, {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO})
        if method == "notifications/initialized":
            return None
        if method == "ping":
            return self._reply(msg_id, {})
        if method == "tools/list":
            return self._reply(msg_id, {"tools": TOOL_DEFS})
        if method == "tools/call":
            name = params.get("name", "")
            args = params.get("arguments") or {}
            try:
                result = dispatch(name, args, self.root, self.allowlist)
                self._audit(name, args, True)
                return self._reply(msg_id, {"content": [{
                    "type": "text",
                    "text": json.dumps(result, ensure_ascii=False)}]})
            except (ToolError, KeyError, OSError) as exc:
                self._audit(name, args, False, str(exc))
                return self._reply(msg_id, {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True})
        if msg_id is not None:
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32601,
                              "message": f"method not found: {method}"}}
        return None

    @staticmethod
    def _reply(msg_id, result: dict) -> dict:
        return {"jsonrpc": "2.0", "id": msg_id, "result": result}

    def serve_stdio(self, instream=None, outstream=None) -> None:
        instream = instream or sys.stdin
        outstream = outstream or sys.stdout
        for line in instream:
            line = line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            response = self.handle(message)
            if response is not None:
                outstream.write(json.dumps(response, ensure_ascii=False) + "\n")
                outstream.flush()
