# agent-memory-kit (`amem`)

Plain-Markdown persistent memory, task playbooks, and session handoffs shared across **Grok Build**, **OpenAI Codex**, **Claude Code**, and **Google Antigravity**.

[简体中文文档](./README.zh-CN.md)

## Why This Exists

Running multiple coding agents on one machine usually creates two problems:

1. **Fragmented preferences**: a workflow rule or prose correction given to Codex stays invisible to Grok Build or Claude Code.
2. **Context bloat**: pasting every coding, testing, and documentation rule into global `AGENTS.md` or `CLAUDE.md` spends context tokens on every turn, even when irrelevant.

`agent-memory-kit` sets up one local folder (`~/Agent-Memory`) organized around **progressive disclosure**, and links a single Agent Skill (`SKILL.md`) across all four agents:

- **Thin entry point (`INDEX.md` + `about-me.md`)**: agents read only ~30 lines at startup and load task-specific `playbooks/*.md` files on demand.
- **Domain playbooks, never vendor silos**: rules are grouped by task (`coding-and-ops.md`, `writing-and-docs.md`), stamped with `(YYYY-MM-DD)`, and updated in place.
- **Dual-layer handoffs**: `handoff` writes a detailed `HANDOFF.md` snapshot inside the active repository while updating a lightweight cross-project board (`projects.md`), so another agent can resume from any directory.
- **Built-in secret guard**: scans memory files and handoff snapshots for accidental API keys (`xai-...`, `sk-...`, `ghp_...`, AWS keys, PEM private keys).

## Architecture

```mermaid
flowchart LR
    subgraph Agents["Installed Coding Agents"]
        GRK["Grok Build<br/>~/.grok/skills & AGENTS.md"]
        CDX["OpenAI Codex<br/>~/.codex/skills & AGENTS.md"]
        CLD["Claude Code<br/>~/.claude/skills & CLAUDE.md"]
        AGY["Antigravity<br/>~/.gemini/config/skills & AGENTS.md"]
    end

    subgraph Vault["Shared Vault (~/Agent-Memory)"]
        IDX["INDEX.md (On-demand router)"]
        ABT["about-me.md"]
        PLB["playbooks/*.md"]
        PRJ["projects.md (Cross-project board)"]
        PND["pending.md (Conflict queue)"]
        SKL["skills/agent-memory/SKILL.md"]
    end

    GRK --> IDX
    CDX --> IDX
    CLD --> IDX
    AGY --> IDX
    IDX --> PLB
    SKL -->|"wrap-up / 收工"| PLB
    SKL -->|"ambiguous rules"| PND
    SKL -->|"handoff & pickup"| PRJ
```

## Quick Start

Requires Python 3.9+ with zero external runtime dependencies.

```bash
git clone https://github.com/Xhad709/agent-memory-kit.git
cd agent-memory-kit
python3 -m pip install -e .

# 1. Scaffold ~/Agent-Memory (pass --lang zh for Chinese templates)
amem init --root ~/Agent-Memory

# 2. Symlink the skill into Grok Build, Codex, Claude Code, and Antigravity
#    (--inject-rules backs up existing AGENTS.md / CLAUDE.md before appending)
amem link --root ~/Agent-Memory --agents grok,codex,claude,agy --inject-rules

# 3. Verify links, sandbox hints, and secret guard
amem doctor --root ~/Agent-Memory
```

You can also run the CLI without installing the package:

```bash
PYTHONPATH=src python3 -m agent_memory_kit status --root ~/Agent-Memory
```

## Supported Agents & Paths

| Agent | Skill Symlink Target | Global Instruction File | Discovery Check |
| :--- | :--- | :--- | :--- |
| **Grok Build (xAI)** | `~/.grok/skills/agent-memory` | `~/.grok/AGENTS.md` | Run `grok inspect` in project |
| **OpenAI Codex** | `~/.codex/skills/agent-memory` | `~/.codex/AGENTS.md` | Automatic on new session |
| **Claude Code** | `~/.claude/skills/agent-memory` | `~/.claude/CLAUDE.md` | Automatic on new session |
| **Google Antigravity** | `~/.gemini/config/skills/agent-memory` | `~/.gemini/config/AGENTS.md` | Automatic on new session |

### Sandbox Note for Cross-Directory Writes

When you trigger `wrap-up` or `handoff` inside an unrelated repository, sandboxed agents need write access to `~/Agent-Memory`:

- **OpenAI Codex**: add `~/Agent-Memory` (expanded to your absolute home path) to `[sandbox_workspace_write] writable_roots` in `~/.codex/config.toml`. `amem doctor` checks this automatically.
- **Antigravity**: add your `Agent-Memory` path under `Settings -> Permission Grants`.

## Everyday Session Commands

Once linked, talk to any of your agents using natural commands (English or Chinese):

| Command | Effect |
| :--- | :--- |
| **`wrap-up`** (or `收工`) | Extracts durable workflow rules established in the current chat, updates the matching `playbooks/*.md` file with today's date, queues ambiguous conflicts in `pending.md`, and reports what changed. |
| **`handoff`** (or `交接`) | Writes/updates `HANDOFF.md` in the current repo (decisions, dead ends, uncommitted state, next step) and updates `~/Agent-Memory/projects.md` with a ready-to-paste resume prompt. |
| **`pickup <project>`** (or `接手`) | Reads `projects.md` + the project's `HANDOFF.md` + relevant playbooks, skips ceremonial recaps, and continues directly from the recorded next step. |

## CLI Reference

```text
amem init [--root PATH] [--lang en|zh] [--force]
amem link [--root PATH] [--agents grok,codex,claude,agy] [--inject-rules] [--lang en|zh]
amem status [--root PATH]
amem doctor [--root PATH]
amem guard [PATH]
amem snippet [--root PATH] [--lang en|zh]
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

[MIT](./LICENSE)
