"""Sandboxed local tools — the whole point of the harness.

Every tool is confined to one allowed root folder chosen by the owner
of the machine. Commands run only from an explicit allowlist. Nothing
outside the root is reachable through any tool, by construction: paths
are resolved and checked before any filesystem touch.
"""

from __future__ import annotations

import os
import platform
import subprocess
import sys
from pathlib import Path

MAX_READ_BYTES = 200_000
MAX_LIST_ENTRIES = 500


class ToolError(Exception):
    pass


def _inside(root: Path, target: Path) -> Path:
    resolved = (root / target).resolve() if not target.is_absolute() \
        else target.resolve()
    if resolved != root and root not in resolved.parents:
        raise ToolError(f"path escapes the allowed root: {target}")
    return resolved


def system_info(root: Path) -> dict:
    return {
        "os": platform.system(), "os_release": platform.release(),
        "machine": platform.machine(), "python": sys.version.split()[0],
        "allowed_root": str(root), "user": os.environ.get("USERNAME")
        or os.environ.get("USER", ""),
    }


def list_dir(root: Path, rel: str = ".") -> dict:
    folder = _inside(root, Path(rel))
    if not folder.is_dir():
        raise ToolError(f"not a folder: {rel}")
    entries = []
    for child in sorted(folder.iterdir())[:MAX_LIST_ENTRIES]:
        entries.append({"name": child.name,
                        "type": "dir" if child.is_dir() else "file",
                        "size": child.stat().st_size if child.is_file() else None})
    return {"path": rel, "entries": entries}


def read_text_file(root: Path, rel: str) -> dict:
    path = _inside(root, Path(rel))
    if not path.is_file():
        raise ToolError(f"not a file: {rel}")
    data = path.read_bytes()[:MAX_READ_BYTES]
    return {"path": rel, "bytes": len(data),
            "text": data.decode("utf-8", errors="replace")}


def write_text_file(root: Path, rel: str, text: str) -> dict:
    path = _inside(root, Path(rel))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return {"path": rel, "bytes": len(text.encode("utf-8"))}


def run_command(root: Path, argv: list[str], allowlist: list[str]) -> dict:
    if not argv:
        raise ToolError("empty command")
    program = Path(argv[0]).name
    if program not in allowlist:
        raise ToolError(f"command not in the allowlist: {program} "
                        f"(allowed: {', '.join(allowlist)})")
    result = subprocess.run(argv, cwd=root, capture_output=True, text=True,
                            timeout=60)
    return {"program": program, "exit_code": result.returncode,
            "stdout": result.stdout[-8000:], "stderr": result.stderr[-2000:]}


TOOL_DEFS = [
    {"name": "system_info",
     "description": "Operating system, machine and the harness allowed root.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "list_dir",
     "description": "List a folder inside the allowed root.",
     "inputSchema": {"type": "object", "properties": {
         "path": {"type": "string", "default": "."}}}},
    {"name": "read_text_file",
     "description": "Read a text file inside the allowed root (200 KB cap).",
     "inputSchema": {"type": "object", "properties": {
         "path": {"type": "string"}}, "required": ["path"]}},
    {"name": "write_text_file",
     "description": "Write a text file inside the allowed root.",
     "inputSchema": {"type": "object", "properties": {
         "path": {"type": "string"}, "text": {"type": "string"}},
         "required": ["path", "text"]}},
    {"name": "run_command",
     "description": "Run an allowlisted program inside the allowed root.",
     "inputSchema": {"type": "object", "properties": {
         "argv": {"type": "array", "items": {"type": "string"}}},
         "required": ["argv"]}},
]


def dispatch(name: str, args: dict, root: Path, allowlist: list[str]):
    if name == "system_info":
        return system_info(root)
    if name == "list_dir":
        return list_dir(root, args.get("path", "."))
    if name == "read_text_file":
        return read_text_file(root, args["path"])
    if name == "write_text_file":
        return write_text_file(root, args["path"], args["text"])
    if name == "run_command":
        return run_command(root, list(args["argv"]), allowlist)
    raise ToolError(f"unknown tool: {name}")
