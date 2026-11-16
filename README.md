![Agent Harness](docs/banner.svg)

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

## Works with free accounts — no paid plan required

Design rule: the harness must be usable end to end on **free**
accounts. The working free routes, all stdio MCP:

| Route | Account needed | Cost |
|---|---|---|
| Gemini CLI | personal Google account | free tier, generous quota, no card |
| Claude desktop app | free plan | $0 — local MCP servers work on the free plan |
| Local model via Ollama | none at all | $0 forever, fully offline |

Ready-made configs for each route are in `examples/`.

**The honest limit:** the free *web chat* pages (the free tiers of the
big chat sites) offer no plug for local tools — a web page cannot
attach to a program on the computer, on any vendor. The free routes
that genuinely connect are the desktop apps and CLIs above, plus
local models. No route in this table needs a paid API key.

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
