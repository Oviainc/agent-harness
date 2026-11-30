![Ovia Inc — Agent Harness banner](docs/banner.svg)

> OVIA original: this repository is designed and built by OVIA, not a fork. The code, the documentation and the safety shape are ours, published in the open under the Apache License 2.0.

# Agent Harness, an OVIA original

## OVIA Inc Studio Lab

OVIA is a studio and a lab that designs, builds and runs technology for anyone, in any domain: technology that answers, learns, creates, immerses, protects and lasts, all of it managed end to end.

The Agent Harness is a small program installed on a Windows, Mac or Linux computer that lets an AI agent work on that machine, inside one folder the owner chooses, with every action written to an audit log. It speaks MCP over stdio, so any MCP-speaking client or agent runtime can drive it, and the model behind the client can be any frontier LLM: the harness knows tools, not vendors. Its safety shape is the product: one allowed root enforced by path resolution, a command allowlist set by the owner, and an audit log appended before any result returns.

The harness is the front door of the OVIA managed AI operations line. An agent that answers, schedules and follows up needs hands on a real machine at some point, and those hands need bounds an owner can read in one sitting. The same shape serves context engineering, where the allowed root is the working context made physical, and the audit log serves the records and proof side of the data line: every action an agent took, in order, on disk.

## Story

The harness began with a gap in the agent shelf. Runtimes and frameworks were plentiful, but the last step, an agent touching files and commands on a person's own computer, usually rested on policy text rather than construction. We built the bridge the other way around: refuse by construction outside the chosen folder, run only what the owner listed, and log everything before returning a result, so the record exists even when the answer is a refusal.

Version 0.1 is a working prototype, verified end to end with a self-test that drives a full MCP session: handshake, tool calls, sandbox escape refusal, allowlist refusal, audit log verification. The roadmap in the project documentation below carries the relay and installer steps. The full project documentation follows.

## Français

Ce dépôt est un original OVIA, conçu et construit par OVIA, et non un fork; le code et la documentation sont publiés sous la licence Apache 2.0. OVIA is a studio and a lab that designs, builds and runs technology for anyone, in any domain: technology that answers, learns, creates, immerses, protects and lasts, all of it managed end to end. Le harnais est un petit programme installé sur un ordinateur Windows, Mac ou Linux qui permet à un agent IA de travailler sur cette machine, dans un seul dossier choisi par le propriétaire, avec chaque action inscrite dans un journal d'audit. Il parle MCP sur stdio, applique une racine autorisée unique et une liste de commandes permises, et constitue la porte d'entrée de la ligne OVIA d'opérations IA gérées.

## Español

Este repositorio es un original de OVIA, diseñado y construido por OVIA, y no un fork; el código y la documentación se publican bajo la licencia Apache 2.0. OVIA is a studio and a lab that designs, builds and runs technology for anyone, in any domain: technology that answers, learns, creates, immerses, protects and lasts, all of it managed end to end. El arnés es un programa pequeño instalado en un ordenador Windows, Mac o Linux que permite a un agente de IA trabajar en esa máquina, dentro de una sola carpeta elegida por el propietario, con cada acción registrada en un diario de auditoría. Habla MCP sobre stdio, aplica una raíz permitida única y una lista de comandos autorizados, y constituye la puerta de entrada de la línea de operaciones de IA gestionadas de OVIA.

---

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
