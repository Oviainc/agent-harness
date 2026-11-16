# Agent Harness — le harnais local

A small program installed on a Windows, Mac or Linux computer that
lets an AI agent work **on that machine** — inside one folder the owner
chooses, with every action written to an audit log.

The harness speaks **MCP** (Model Context Protocol) over stdio, so any
MCP-speaking client or agent runtime can drive it. The model behind
the client can be any frontier LLM — the harness knows tools, not
vendors.

## The safety shape

- **One allowed root.** Every file tool resolves its path and refuses
  anything outside the folder the owner picked. Escapes are refused by
  construction, not by policy text.
- **Command allowlist.** Programs run only if the owner listed them.
  Default: `echo, dir, ls, python, python3, git`.
- **Audit log.** Every tool call — success or refusal — is appended to
  `harness-audit.jsonl` in the root folder before the result returns.
- **Local only.** No network listener, no account, no telemetry.

## Tools (v1)

| Tool | What it does |
|---|---|
| `system_info` | OS, machine, Python, allowed root |
| `list_dir` | List a folder inside the root |
| `read_text_file` | Read a text file (200 KB cap) |
| `write_text_file` | Write a text file inside the root |
| `run_command` | Run an allowlisted program, cwd = root |

## Install and prove it works

Needs Python 3.11+ — nothing else, the server is pure stdlib.

```bash
git clone https://github.com/Oviainc/agent-harness
cd agent-harness

# 60-second proof, no client needed:
python -m agent_harness --root ./agent-folder --selftest
# PASS initialize handshake / tools listed / write / read /
# allowlisted command / refusals / audit log -> SELFTEST PASS

# run it for a real MCP client:
python -m agent_harness --root ./agent-folder
```

Client configuration example: `examples/config.json`.

## Tests

```bash
python -m pytest tests/ -q
```

The end-to-end test spawns the real server as a subprocess and drives
a full MCP session over stdio pipes — handshake, tool calls, sandbox
escape refusal, allowlist refusal, audit-log verification.

## Roadmap

- v2: outbound relay with per-machine pairing code (no stdio needed),
  per-tool approval prompts in a small local dashboard
- v3: packaged installers (Windows .exe, macOS .dmg, Linux AppImage)

## Status

Working prototype v0.1, verified end to end. Part of the OVIA managed
AI operations line: the harness installed at a client is the front
door; the managed service is the upgrade.

Licensed under the Apache License 2.0.
